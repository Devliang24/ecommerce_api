"""
测试基础配置和共享工具类
"""
import pytest
import requests
import time
import random
import string
from typing import Dict, Any, Optional

BASE_URL = "http://localhost:9099"


class APITestBase:
    """API测试基类，提供共享功能"""
    
    # 共享的测试数据
    admin_token: Optional[str] = None
    user_token: Optional[str] = None
    admin_user_id: Optional[int] = None
    user_id: Optional[int] = None
    category_id: Optional[int] = None
    product_id: Optional[int] = None
    order_id: Optional[int] = None
    review_id: Optional[int] = None
    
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
    
    @staticmethod
    def generate_random_string(length: int = 8) -> str:
        """生成随机字符串"""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
    
    @staticmethod
    def generate_test_user_data(role: str = "user") -> Dict[str, Any]:
        """生成测试用户数据"""
        random_suffix = APITestBase.generate_random_string(6)
        user_data = {
            "username": f"test{role}{random_suffix}",
            "email": f"test{role}{random_suffix}@test.com",
            "password": f"{role}123456",
            "full_name": f"Test {role.capitalize()} {random_suffix}",
            "shipping_address": f"123 Test Street, Test City {random_suffix}"
        }
        if role == "admin":
            user_data["role"] = "admin"
        return user_data
    
    @staticmethod
    def generate_test_category_data() -> Dict[str, Any]:
        """生成测试分类数据"""
        random_suffix = APITestBase.generate_random_string(6)
        return {
            "name": f"Test Category {random_suffix}",
            "description": f"Test category description {random_suffix}"
        }
    
    @staticmethod
    def generate_test_product_data(category_id: int) -> Dict[str, Any]:
        """生成测试产品数据"""
        random_suffix = APITestBase.generate_random_string(6)
        price = round(random.uniform(10.0, 1000.0), 2)
        stock = random.randint(10, 100)
        return {
            "name": f"Test Product {random_suffix}",
            "description": f"Test product description {random_suffix}",
            "price": price,
            "stock": stock,
            "category_id": category_id
        }
    
    @staticmethod
    def get_headers(token: str) -> Dict[str, str]:
        """获取认证头"""
        import base64
        # token格式为 "username:password"
        encoded_token = base64.b64encode(token.encode()).decode()
        return {"Authorization": f"Basic {encoded_token}"}
    
    @staticmethod
    def assert_response_success(response, expected_status: int = 200):
        """断言响应成功"""
        assert response.status_code == expected_status, f"Expected status {expected_status}, got {response.status_code}. Response: {response.text}"
        if response.status_code != 204:  # No Content
            data = response.json()
            if "success" in data:
                assert data["success"] is True, f"Response indicates failure: {data}"
    
    @staticmethod
    def assert_response_error(response, expected_status: int, expected_message: str = None):
        """断言响应错误"""
        assert response.status_code == expected_status, f"Expected status {expected_status}, got {response.status_code}"
        data = response.json()
        assert data["success"] is False
        if expected_message:
            assert expected_message in data.get("message", ""), f"Expected message '{expected_message}' not found in response"
    
    @staticmethod
    def assert_pagination_response(data: Dict[str, Any]):
        """断言分页响应格式"""
        assert "success" in data
        assert "data" in data
        assert "items" in data["data"]
        assert "total" in data["data"]
        assert "page" in data["data"]
        assert "page_size" in data["data"]
        assert isinstance(data["data"]["items"], list)
    
    @staticmethod
    def wait_for_condition(condition_func, timeout: int = 10, interval: float = 0.5):
        """等待条件满足"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            if condition_func():
                return True
            time.sleep(interval)
        return False
    
    @classmethod
    def create_test_admin(cls) -> tuple[str, int]:
        """创建测试管理员并返回token和user_id"""
        user_data = cls.generate_test_user_data("admin")
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        cls.assert_response_success(response, 201)
        user_id = response.json()["data"]["id"]
        
        # 使用HTTP Basic Auth模拟登录
        # 注意：这里假设API使用Basic Auth，如果使用JWT需要调用登录接口
        token = f"{user_data['username']}:{user_data['password']}"
        
        return token, user_id
    
    @classmethod
    def create_test_user(cls) -> tuple[str, int]:
        """创建测试普通用户并返回token和user_id"""
        user_data = cls.generate_test_user_data("user")
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        cls.assert_response_success(response, 201)
        user_id = response.json()["data"]["id"]
        
        # 使用HTTP Basic Auth模拟登录
        token = f"{user_data['username']}:{user_data['password']}"
        
        return token, user_id
    
    @classmethod
    def create_test_category(cls, admin_token: str) -> int:
        """创建测试分类并返回ID"""
        category_data = cls.generate_test_category_data()
        headers = cls.get_headers(admin_token)
        response = requests.post(f"{BASE_URL}/api/v1/categories/", json=category_data, headers=headers)
        cls.assert_response_success(response, 201)
        return response.json()["data"]["id"]
    
    @classmethod
    def create_test_product(cls, admin_token: str, category_id: int) -> int:
        """创建测试产品并返回ID"""
        product_data = cls.generate_test_product_data(category_id)
        headers = cls.get_headers(admin_token)
        response = requests.post(f"{BASE_URL}/api/v1/products/", json=product_data, headers=headers)
        cls.assert_response_success(response, 201)
        return response.json()["data"]["id"]


class SharedTestData:
    """共享测试数据的单例类"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.admin_token = None
            cls._instance.user_token = None
            cls._instance.admin_user_id = None
            cls._instance.user_id = None
            cls._instance.category_id = None
            cls._instance.product_id = None
            cls._instance.order_id = None
            cls._instance.review_id = None
        return cls._instance
    
    def reset(self):
        """重置所有共享数据"""
        self.admin_token = None
        self.user_token = None
        self.admin_user_id = None
        self.user_id = None
        self.category_id = None
        self.product_id = None
        self.order_id = None
        self.review_id = None