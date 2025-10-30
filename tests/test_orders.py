"""
订单管理测试
"""
import requests
from conftest import assert_success_response, assert_error_response


class TestOrders:
    """订单管理测试"""
    
    order_id = None
    
    def test_checkout_order(self, base_url, demo_headers):
        """测试下单结账"""
        # 先确保购物车中有商品
        search_data = {"skip": 0, "limit": 10}
        products_response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        products_data = assert_success_response(products_response)
        
        if products_data["data"]["items"]:
            product_id = products_data["data"]["items"][0]["id"]
            
            # 添加商品到购物车
            cart_item = {"product_id": product_id, "quantity": 1}
            requests.post(f"{base_url}/api/v1/cart/add", json=cart_item, headers=demo_headers)
            
            # 执行结账
            order_data = {
                "shipping_address": "123 Test Street, Test City, 12345"
            }
            
            response = requests.post(f"{base_url}/api/v1/orders/checkout", json=order_data, headers=demo_headers)
            data = assert_success_response(response, 201)
            
            order = data["data"]
            TestOrders.order_id = order["id"]  # 保存订单ID
            assert order["status"] == "pending"
            assert order["shipping_address"] == order_data["shipping_address"]
            assert order["total_price"] > 0
            print(f"✅ 下单成功: 订单ID {order['id']}, 总价 ${order['total_price']}")
        else:
            print("⚠️ 没有商品数据，跳过下单测试")

    def test_get_user_orders(self, base_url, demo_headers):
        """测试获取用户订单列表"""
        search_data = {
            "skip": 0,
            "limit": 20,
            "sort_by": "created_at",
            "sort_order": "desc"
        }
        response = requests.post(f"{base_url}/api/v1/orders/search", json=search_data, headers=demo_headers)
        data = assert_success_response(response)

        # 检查分页结构
        assert "items" in data["data"]
        assert "total" in data["data"]

        orders = data["data"]["items"]
        print(f"✅ 获取用户订单成功: {len(orders)} 个订单")

    def test_get_order_by_id(self, base_url, demo_headers):
        """测试根据ID获取订单详情"""
        if TestOrders.order_id:
            response = requests.get(f"{base_url}/api/v1/orders/{TestOrders.order_id}", headers=demo_headers)
            data = assert_success_response(response)
            
            order = data["data"]
            assert order["id"] == TestOrders.order_id
            assert "items" in order
            assert "total_price" in order
            print(f"✅ 获取订单详情成功: 订单ID {order['id']}")
        else:
            print("⚠️ 没有订单ID，跳过订单详情测试")

    def test_admin_get_all_orders(self, base_url, admin_headers):
        """测试管理员获取所有订单"""
        search_data = {
            "skip": 0,
            "limit": 20,
            "sort_by": "created_at",
            "sort_order": "desc"
        }
        response = requests.post(f"{base_url}/api/v1/orders/admin/search", json=search_data, headers=admin_headers)
        data = assert_success_response(response)

        # 检查分页结构
        assert "items" in data["data"]
        assert "total" in data["data"]

        orders = data["data"]["items"]
        print(f"✅ 管理员获取所有订单成功: {len(orders)} 个订单")

    def test_get_nonexistent_order(self, base_url, demo_headers):
        """测试获取不存在的订单"""
        response = requests.get(f"{base_url}/api/v1/orders/999", headers=demo_headers)
        assert_error_response(response, 404)
        print("✅ 不存在的订单正确返回404")

    def test_orders_unauthorized(self, base_url):
        """测试未授权访问订单"""
        search_data = {"skip": 0, "limit": 10}
        response = requests.post(f"{base_url}/api/v1/orders/search", json=search_data)
        assert_error_response(response, 401)
        print("✅ 未授权访问订单正确被拒绝")
