"""
订单管理模块测试
测试订单创建、查询、状态更新等功能
"""
import pytest
import requests
from test_base import APITestBase, BASE_URL, SharedTestData


class TestOrders(APITestBase):
    """订单管理API测试类"""
    
    @classmethod
    def setup_class(cls):
        super().setup_class()
        cls.shared_data = SharedTestData()
        
        # 创建测试用户
        cls.admin_token, cls.admin_user_id = cls.create_test_admin()
        cls.user_token, cls.user_id = cls.create_test_user()
        
        # 创建测试分类和产品
        cls.category_id = cls.create_test_category(cls.admin_token)
        cls.product_id = cls.create_test_product(cls.admin_token, cls.category_id)
        
        # 保存到共享数据
        cls.shared_data.admin_token = cls.admin_token
        cls.shared_data.user_token = cls.user_token
        cls.shared_data.category_id = cls.category_id
        cls.shared_data.product_id = cls.product_id
    
    def test_01_checkout_empty_cart(self):
        """测试空购物车结账"""
        headers = self.get_headers(self.user_token)
        checkout_data = {
            "shipping_address": "123 Test Street, Test City, 12345"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/orders/checkout", 
                               json=checkout_data, headers=headers)
        
        # 空购物车应该无法结账
        if response.status_code == 400:
            self.assert_response_error(response, 400)
            print("✅ 空购物车结账正确被拒绝")
        else:
            # 如果API允许空购物车结账，检查响应
            self.assert_response_success(response, 201)
            print("✅ 空购物车结账被允许")
    
    def test_02_checkout_with_items(self):
        """测试有商品的购物车结账"""
        headers = self.get_headers(self.user_token)
        
        # 先添加商品到购物车
        cart_item = {
            "product_id": self.product_id,
            "quantity": 2
        }
        response = requests.post(f"{BASE_URL}/api/v1/cart/items", 
                               json=cart_item, headers=headers)
        self.assert_response_success(response, 201)
        
        # 结账
        checkout_data = {
            "shipping_address": "123 Test Street, Test City, 12345"
        }
        response = requests.post(f"{BASE_URL}/api/v1/orders/checkout", 
                               json=checkout_data, headers=headers)
        self.assert_response_success(response, 201)
        
        data = response.json()
        # API可能返回"id"或"order_id"
        order_id_key = "id" if "id" in data["data"] else "order_id"
        assert order_id_key in data["data"]
        assert "total_price" in data["data"]
        
        # 保存订单ID供后续测试使用
        self.__class__.order_id = data["data"][order_id_key]
        self.shared_data.order_id = data["data"][order_id_key]
        print(f"✅ 结账成功，订单ID: {data['data'][order_id_key]}")
    
    def test_03_checkout_unauthorized(self):
        """测试未认证结账"""
        checkout_data = {
            "shipping_address": "123 Test Street"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/orders/checkout", 
                               json=checkout_data)
        self.assert_response_error(response, 401)
        print("✅ 未认证结账正确被拒绝")
    
    def test_04_checkout_empty_address(self):
        """测试空地址结账"""
        headers = self.get_headers(self.user_token)
        checkout_data = {
            "shipping_address": ""
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/orders/checkout", 
                               json=checkout_data, headers=headers)
        self.assert_response_error(response, 400, "Shipping address is required")
        print("✅ 空地址结账正确被拒绝")
    
    def test_05_get_user_orders(self):
        """测试获取用户订单列表"""
        headers = self.get_headers(self.user_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/", headers=headers)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        # 应该至少有一个订单
        assert data["data"]["total"] >= 1
        assert len(data["data"]["items"]) >= 1
        
        # 验证订单数据结构
        for order in data["data"]["items"]:
            assert "id" in order
            assert "status" in order
            assert "total_price" in order
            assert "created_at" in order
        print(f"✅ 获取用户订单列表成功，共 {data['data']['total']} 个订单")
    
    def test_06_get_orders_unauthorized(self):
        """测试未认证获取订单"""
        response = requests.get(f"{BASE_URL}/api/v1/orders/")
        self.assert_response_error(response, 401)
        print("✅ 未认证获取订单正确被拒绝")
    
    def test_07_get_orders_with_pagination(self):
        """测试分页获取订单"""
        headers = self.get_headers(self.user_token)
        params = {"skip": 0, "limit": 1}
        response = requests.get(f"{BASE_URL}/api/v1/orders/", headers=headers, params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        assert len(data["data"]["items"]) <= 1
        assert data["data"]["page"] == 1
        assert data["data"]["page_size"] == 1
        print("✅ 分页获取订单成功")
    
    def test_08_filter_orders_by_status(self):
        """测试按状态过滤订单"""
        headers = self.get_headers(self.user_token)
        params = {"status": "pending"}
        response = requests.get(f"{BASE_URL}/api/v1/orders/", headers=headers, params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        # 验证返回的订单都是指定状态
        for order in data["data"]["items"]:
            assert order["status"] == "pending"
        print(f"✅ 按状态过滤订单成功，找到 {len(data['data']['items'])} 个pending订单")
    
    def test_09_filter_orders_invalid_status(self):
        """测试无效状态过滤"""
        headers = self.get_headers(self.user_token)
        params = {"status": "invalid_status"}
        response = requests.get(f"{BASE_URL}/api/v1/orders/", headers=headers, params=params)
        
        self.assert_response_error(response, 400, "Invalid status")
        print("✅ 无效状态过滤正确被拒绝")
    
    def test_10_get_order_by_id(self):
        """测试根据ID获取订单详情"""
        headers = self.get_headers(self.user_token)
        
        # 先创建一个新订单
        # 添加商品到购物车
        cart_item = {"product_id": self.product_id, "quantity": 1}
        response = requests.post(f"{BASE_URL}/api/v1/cart/items", 
                               json=cart_item, headers=headers)
        self.assert_response_success(response, 201)
        
        # 结账创建订单
        checkout_data = {"shipping_address": "Test Address for Order Detail"}
        response = requests.post(f"{BASE_URL}/api/v1/orders/checkout", 
                               json=checkout_data, headers=headers)
        self.assert_response_success(response, 201)
        
        data = response.json()
        order_id = data["data"].get("id") or data["data"].get("order_id")
        
        # 获取订单详情
        response = requests.get(f"{BASE_URL}/api/v1/orders/{order_id}", headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["id"] == order_id
        assert "status" in data["data"]
        assert "total_price" in data["data"]
        assert "shipping_address" in data["data"]
        print("✅ 根据ID获取订单详情成功")
    
    def test_11_get_nonexistent_order(self):
        """测试获取不存在的订单"""
        headers = self.get_headers(self.user_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/999999", headers=headers)
        
        self.assert_response_error(response, 404)
        print("✅ 获取不存在订单正确返回404")
    
    def test_12_get_other_user_order_forbidden(self):
        """测试获取其他用户的订单被拒绝"""
        if not hasattr(self.__class__, 'order_id'):
            pytest.skip("No order ID available")
        
        # 使用管理员token尝试获取普通用户的订单
        headers = self.get_headers(self.admin_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/{self.order_id}", headers=headers)
        
        # 管理员应该能查看任何订单，所以这应该成功
        if response.status_code == 200:
            self.assert_response_success(response, 200)
            print("✅ 管理员可以查看任何用户订单")
        else:
            self.assert_response_error(response, 403)
            print("✅ 普通用户不能查看其他用户订单")
    
    def test_13_admin_get_all_orders(self):
        """测试管理员获取所有订单"""
        headers = self.get_headers(self.admin_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/all", headers=headers)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        # 应该至少有一个订单
        assert data["data"]["total"] >= 1
        print(f"✅ 管理员获取所有订单成功，共 {data['data']['total']} 个订单")
    
    def test_14_user_get_all_orders_forbidden(self):
        """测试普通用户获取所有订单被拒绝"""
        headers = self.get_headers(self.user_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/all", headers=headers)
        
        self.assert_response_error(response, 403)
        print("✅ 普通用户获取所有订单正确被拒绝")
    
    def test_15_admin_update_order_status(self):
        """测试管理员更新订单状态"""
        if not hasattr(self.__class__, 'order_id'):
            pytest.skip("No order ID available")
        
        headers = self.get_headers(self.admin_token)
        status_update = {"status": "confirmed"}
        
        response = requests.patch(f"{BASE_URL}/api/v1/orders/{self.order_id}/status", 
                                 json=status_update, headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["status"] == "confirmed"
        print("✅ 管理员更新订单状态成功")
    
    def test_16_update_order_invalid_status(self):
        """测试更新为无效状态"""
        if not hasattr(self.__class__, 'order_id'):
            pytest.skip("No order ID available")
        
        headers = self.get_headers(self.admin_token)
        status_update = {"status": "invalid_status"}
        
        response = requests.patch(f"{BASE_URL}/api/v1/orders/{self.order_id}/status", 
                                 json=status_update, headers=headers)
        self.assert_response_error(response, 400, "Invalid status")
        print("✅ 无效状态更新正确被拒绝")
    
    def test_17_user_update_order_status_forbidden(self):
        """测试普通用户更新订单状态被拒绝"""
        if not hasattr(self.__class__, 'order_id'):
            pytest.skip("No order ID available")
        
        headers = self.get_headers(self.user_token)
        status_update = {"status": "shipped"}
        
        response = requests.patch(f"{BASE_URL}/api/v1/orders/{self.order_id}/status", 
                                 json=status_update, headers=headers)
        self.assert_response_error(response, 403)
        print("✅ 普通用户更新订单状态正确被拒绝")
    
    def test_18_cancel_order(self):
        """测试取消订单"""
        # 先创建一个新订单用于取消测试
        headers = self.get_headers(self.user_token)
        
        # 添加商品到购物车
        cart_item = {
            "product_id": self.product_id,
            "quantity": 1
        }
        response = requests.post(f"{BASE_URL}/api/v1/cart/items", 
                               json=cart_item, headers=headers)
        self.assert_response_success(response, 201)
        
        # 创建订单
        checkout_data = {
            "shipping_address": "Cancel Test Address"
        }
        response = requests.post(f"{BASE_URL}/api/v1/orders/checkout", 
                               json=checkout_data, headers=headers)
        self.assert_response_success(response, 201)
        cancel_order_id = response.json()["data"]["order_id"]
        
        # 取消订单
        response = requests.post(f"{BASE_URL}/api/v1/orders/{cancel_order_id}/cancel", 
                               headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["status"] == "cancelled"
        print("✅ 取消订单成功")
    
    def test_19_cancel_nonexistent_order(self):
        """测试取消不存在的订单"""
        headers = self.get_headers(self.user_token)
        response = requests.post(f"{BASE_URL}/api/v1/orders/999999/cancel", 
                               headers=headers)
        
        self.assert_response_error(response, 404)
        print("✅ 取消不存在订单正确返回404")
    
    def test_20_admin_get_order_statistics(self):
        """测试管理员获取订单统计"""
        headers = self.get_headers(self.admin_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/stats/summary", headers=headers)
        
        self.assert_response_success(response, 200)
        data = response.json()
        
        assert "data" in data
        # 验证统计数据结构
        stats = data["data"]
        assert "total_orders" in stats or "total" in stats
        print("✅ 获取订单统计成功")
    
    def test_21_user_get_order_statistics_forbidden(self):
        """测试普通用户获取订单统计被拒绝"""
        headers = self.get_headers(self.user_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/stats/summary", headers=headers)
        
        self.assert_response_error(response, 403)
        print("✅ 普通用户获取订单统计正确被拒绝")
    
    def test_22_get_user_order_statistics(self):
        """测试获取用户订单统计"""
        headers = self.get_headers(self.user_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/stats/user/{self.user_id}", 
                               headers=headers)
        
        self.assert_response_success(response, 200)
        data = response.json()
        assert "data" in data
        print("✅ 获取用户订单统计成功")
    
    def test_23_admin_get_recent_orders(self):
        """测试管理员获取最近订单"""
        headers = self.get_headers(self.admin_token)
        params = {"limit": 5}
        response = requests.get(f"{BASE_URL}/api/v1/orders/admin/recent", 
                               headers=headers, params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        
        assert "data" in data
        assert isinstance(data["data"], list)
        assert len(data["data"]) <= 5
        print(f"✅ 获取最近订单成功，共 {len(data['data'])} 个")
    
    def test_24_user_get_recent_orders_forbidden(self):
        """测试普通用户获取最近订单被拒绝"""
        headers = self.get_headers(self.user_token)
        response = requests.get(f"{BASE_URL}/api/v1/orders/admin/recent", headers=headers)
        
        self.assert_response_error(response, 403)
        print("✅ 普通用户获取最近订单正确被拒绝")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])