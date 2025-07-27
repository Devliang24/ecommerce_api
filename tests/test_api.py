"""
E-commerce API 综合测试
轻量化版本 - 包含所有主要功能测试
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
        
        # Initialize test variables
        cls.admin_auth = ("admin", "admin123")
        cls.user_auth = ("testuser", "user123")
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

    def test_04_user_auth(self):
        """测试用户认证"""
        response = requests.get(f"{BASE_URL}/api/v1/users/me", auth=self.user_auth)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        print("✅ 用户认证成功")

    def test_05_admin_access(self):
        """测试管理员权限"""
        response = requests.get(f"{BASE_URL}/api/v1/users/me", auth=self.admin_auth)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "admin"
        print("✅ 管理员权限验证成功")

    def test_06_create_category(self):
        """测试创建商品分类"""
        category_data = {
            "name": "Test Electronics",
            "description": "Electronic devices for testing"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/categories/", 
            json=category_data, 
            auth=self.admin_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Electronics"
        TestECommerceAPI.category_id = data["id"]
        print(f"✅ 分类创建成功, ID: {data['id']}")

    def test_07_get_categories(self):
        """测试获取分类列表"""
        response = requests.get(f"{BASE_URL}/api/v1/categories/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✅ 获取分类列表成功, 共 {len(data)} 个分类")

    def test_08_create_product(self):
        """测试创建商品"""
        product_data = {
            "name": "Test iPhone",
            "description": "Test smartphone",
            "price": 999.99,
            "stock": 50,
            "category_id": self.category_id
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/products/", 
            json=product_data, 
            auth=self.admin_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test iPhone"
        TestECommerceAPI.product_id = data["id"]
        print(f"✅ 商品创建成功, ID: {data['id']}")

    def test_09_get_products(self):
        """测试获取商品列表"""
        response = requests.get(f"{BASE_URL}/api/v1/products/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✅ 获取商品列表成功, 共 {len(data)} 个商品")

    def test_10_add_to_cart(self):
        """测试添加商品到购物车"""
        cart_data = {
            "product_id": self.product_id,
            "quantity": 2
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/cart/items", 
            json=cart_data, 
            auth=self.user_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert "items" in data
        print("✅ 添加到购物车成功")

    def test_11_get_cart(self):
        """测试获取购物车"""
        response = requests.get(f"{BASE_URL}/api/v1/cart/", auth=self.user_auth)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        print(f"✅ 获取购物车成功, 共 {len(data['items'])} 个商品")

    def test_12_create_order(self):
        """测试创建订单"""
        order_data = {
            "shipping_address": "123 Test Street, Test City, 12345"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/orders/checkout", 
            json=order_data, 
            auth=self.user_auth
        )
        assert response.status_code == 201
        data = response.json()
        assert "order_id" in data
        TestECommerceAPI.order_id = data["order_id"]
        print(f"✅ 订单创建成功, ID: {data['order_id']}")

    def test_13_get_orders(self):
        """测试获取订单"""
        response = requests.get(f"{BASE_URL}/api/v1/orders/", auth=self.user_auth)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✅ 获取订单成功, 共 {len(data)} 个订单")

    def test_14_unauthorized_access(self):
        """测试未授权访问"""
        response = requests.get(f"{BASE_URL}/api/v1/users/")
        assert response.status_code == 401
        print("✅ 未授权访问正确拒绝")


if __name__ == "__main__":
    print("🚀 开始 E-commerce API 轻量化版本测试")
    print("=" * 50)
    
    pytest.main([__file__, "-v", "--tb=short"])
    
    print("=" * 50)
    print("🎉 测试完成")