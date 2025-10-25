"""
购物车功能测试
"""
import requests
from conftest import assert_success_response, assert_error_response


class TestCart:
    """购物车功能测试"""
    
    def test_get_empty_cart(self, base_url, demo_headers):
        """测试获取空购物车"""
        response = requests.get(f"{base_url}/api/v1/cart/", headers=demo_headers)
        data = assert_success_response(response)
        
        cart = data["data"]
        assert "items" in cart
        assert "total_price" in cart
        print("✅ 获取购物车成功")

    def test_add_to_cart(self, base_url, demo_headers):
        """测试添加商品到购物车"""
        # 先获取一个商品ID
        products_response = requests.get(f"{base_url}/api/v1/products/")
        products_data = assert_success_response(products_response)
        
        if products_data["data"]["items"]:
            product_id = products_data["data"]["items"][0]["id"]
            
            cart_item = {
                "product_id": product_id,
                "quantity": 2
            }
            
            response = requests.post(f"{base_url}/api/v1/cart/add", json=cart_item, headers=demo_headers)
            data = assert_success_response(response, 201)
            
            assert "message" in data
            print(f"✅ 添加商品到购物车成功: 商品ID {product_id}, 数量 2")
            
            # 验证购物车中确实有商品
            cart_response = requests.get(f"{base_url}/api/v1/cart/", headers=demo_headers)
            cart_data = assert_success_response(cart_response)
            cart = cart_data["data"]
            
            assert len(cart["items"]) > 0
            print(f"✅ 购物车中现有 {len(cart['items'])} 个商品项")
        else:
            print("⚠️ 没有商品数据，跳过购物车测试")

    def test_remove_from_cart(self, base_url, demo_headers):
        """测试从购物车移除商品"""
        # 先获取购物车内容
        cart_response = requests.get(f"{base_url}/api/v1/cart/", headers=demo_headers)
        cart_data = assert_success_response(cart_response)
        
        if cart_data["data"]["items"]:
            # 找到第一个商品项
            first_item = cart_data["data"]["items"][0]
            product_id = first_item["product_id"]
            
            response = requests.delete(f"{base_url}/api/v1/cart/remove/{product_id}", headers=demo_headers)
            data = assert_success_response(response)
            
            print(f"✅ 从购物车移除商品成功: 商品ID {product_id}")
        else:
            print("⚠️ 购物车为空，跳过移除测试")

    def test_cart_unauthorized(self, base_url):
        """测试未授权访问购物车"""
        response = requests.get(f"{base_url}/api/v1/cart/")
        assert_error_response(response, 401)
        print("✅ 未授权访问购物车正确被拒绝")
