"""
E-commerce API 综合测试
轻量化版本 - 只包含核心功能测试 (17个核心接口)
"""
import pytest
import requests
import time

BASE_URL = "http://localhost:9099"


class TestECommerceAPI:
    """E-commerce API 综合测试类"""
    
    @classmethod
    def setup_class(cls):
        """测试前等待API启动"""
        max_retries = 30
        for i in range(max_retries):
            try:
                response = requests.get(f"{BASE_URL}/health", timeout=5)
                if response.status_code == 200:
                    print(f"API ready after {i+1} attempts")
                    break
            except requests.exceptions.RequestException:
                if i == max_retries - 1:
                    raise Exception("API did not start in time")
                time.sleep(2)
        
        # Initialize test variables using pre-existing users
        cls.admin_auth = ("admin", "admin123")
        cls.demo_auth = ("demo", "demo123")
        cls.category_id = None
        cls.product_id = None
        cls.order_id = None

    def test_01_health_check(self):
        """测试健康检查"""
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "healthy"
        print("✅ 健康检查通过")

    def test_02_api_documentation(self):
        """测试API文档访问"""
        response = requests.get(f"{BASE_URL}/docs")
        assert response.status_code == 200
        print("✅ API文档可访问")

    def test_03_register_user(self):
        """测试用户注册"""
        user_data = {
            "username": "testuser",
            "email": "testuser@test.com", 
            "password": "user123",
            "role": "user"
        }
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        print(f"✅ 用户注册成功, ID: {data['id']}")

    def test_04_admin_auth(self):
        """测试管理员认证"""
        response = requests.get(f"{BASE_URL}/api/v1/users/me", auth=self.admin_auth)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "admin"
        print("✅ 管理员认证成功")

    def test_05_demo_user_auth(self):
        """测试Demo用户认证"""
        response = requests.get(f"{BASE_URL}/api/v1/users/me", auth=self.demo_auth)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "demo"
        print("✅ Demo用户认证成功")

    def test_06_get_categories(self):
        """测试获取分类列表"""
        response = requests.get(f"{BASE_URL}/api/v1/categories/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2  # At least Electronics and Books
        # Store first category ID for later use
        TestECommerceAPI.category_id = data[0]["id"]
        print(f"✅ 获取分类列表成功, 共 {len(data)} 个分类")

    def test_07_get_category_by_id(self):
        """测试根据ID获取分类"""
        response = requests.get(f"{BASE_URL}/api/v1/categories/{self.category_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["id"] == self.category_id
        print("✅ 根据ID获取分类成功")

    def test_08_create_category(self):
        """测试创建商品分类"""
        category_data = {
            "name": "Test Clothing",
            "description": "Clothing and fashion items for testing"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/categories/", 
            json=category_data, 
            auth=self.admin_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["name"] == "Test Clothing"
        print(f"✅ 分类创建成功, ID: {data['data']['id']}")

    def test_09_get_products(self):
        """测试获取商品列表"""
        response = requests.get(f"{BASE_URL}/api/v1/products/")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 4  # At least 4 products in mock data
        # Store first product ID for later use
        TestECommerceAPI.product_id = data["items"][0]["id"]
        print(f"✅ 获取商品列表成功, 共 {len(data['items'])} 个商品")

    def test_10_get_product_by_id(self):
        """测试根据ID获取商品"""
        response = requests.get(f"{BASE_URL}/api/v1/products/{self.product_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["id"] == self.product_id
        print("✅ 根据ID获取商品成功")

    def test_11_search_products(self):
        """测试商品搜索"""
        response = requests.get(f"{BASE_URL}/api/v1/products/search/iPhone")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        print(f"✅ 商品搜索成功, 找到 {len(data['items'])} 个结果")

    def test_12_create_product(self):
        """测试创建商品"""
        product_data = {
            "name": "Test Laptop",
            "description": "Test laptop computer",
            "price": 1299.99,
            "stock": 30,
            "category_id": self.category_id
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/products/", 
            json=product_data, 
            auth=self.admin_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["name"] == "Test Laptop"
        print(f"✅ 商品创建成功, ID: {data['data']['id']}")

    def test_13_get_cart(self):
        """测试获取购物车"""
        response = requests.get(f"{BASE_URL}/api/v1/cart/", auth=self.demo_auth)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        print(f"✅ 获取购物车成功, 共 {len(data['items'])} 个商品")

    def test_14_add_to_cart(self):
        """测试添加商品到购物车"""
        cart_data = {
            "product_id": self.product_id,
            "quantity": 2
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/cart/items", 
            json=cart_data, 
            auth=self.demo_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert "items" in data
        print("✅ 添加到购物车成功")

    def test_15_remove_from_cart(self):
        """测试从购物车移除商品"""
        response = requests.delete(
            f"{BASE_URL}/api/v1/cart/items/{self.product_id}", 
            auth=self.demo_auth
        )
        # Add item back first for the remove test
        cart_data = {"product_id": self.product_id, "quantity": 1}
        requests.post(f"{BASE_URL}/api/v1/cart/items", json=cart_data, auth=self.demo_auth)
        
        # Now remove it
        response = requests.delete(
            f"{BASE_URL}/api/v1/cart/items/{self.product_id}", 
            auth=self.demo_auth
        )
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        print("✅ 从购物车移除商品成功")

    def test_16_checkout_order(self):
        """测试订单结账"""
        # First add item to cart
        cart_data = {"product_id": self.product_id, "quantity": 1}
        requests.post(f"{BASE_URL}/api/v1/cart/items", json=cart_data, auth=self.demo_auth)
        
        # Then checkout
        order_data = {
            "shipping_address": "123 Test Street, Test City, 12345"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/orders/checkout", 
            json=order_data, 
            auth=self.demo_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert "order_id" in data["data"]
        TestECommerceAPI.order_id = data["data"]["order_id"]
        print(f"✅ 订单创建成功, ID: {data['data']['order_id']}")

    def test_17_get_user_orders(self):
        """测试获取用户订单"""
        response = requests.get(f"{BASE_URL}/api/v1/orders/", auth=self.demo_auth)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        print(f"✅ 获取用户订单成功, 共 {len(data['items'])} 个订单")

    def test_18_get_order_by_id(self):
        """测试根据ID获取订单"""
        response = requests.get(f"{BASE_URL}/api/v1/orders/{self.order_id}", auth=self.demo_auth)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["id"] == self.order_id
        print("✅ 根据ID获取订单成功")

    def test_19_admin_get_all_orders(self):
        """测试管理员获取所有订单"""
        response = requests.get(f"{BASE_URL}/api/v1/orders/all", auth=self.admin_auth)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        print(f"✅ 管理员获取所有订单成功, 共 {len(data['items'])} 个订单")

    def test_20_unauthorized_access(self):
        """测试未授权访问"""
        response = requests.get(f"{BASE_URL}/api/v1/users/me")
        assert response.status_code == 401
        print("✅ 未授权访问正确拒绝")


if __name__ == "__main__":
    print("🚀 开始 E-commerce API 轻量化版本测试 (17个核心接口)")
    print("=" * 60)
    
    pytest.main([__file__, "-v", "--tb=short"])
    
    print("=" * 60)
    print("🎉 测试完成")