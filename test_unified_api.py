"""
统一响应格式 API 测试套件
"""
import pytest
import requests
import json
import time
from typing import Dict, Any

BASE_URL = "http://localhost:9099"

class TestUnifiedAPI:
    """统一响应格式 API 测试"""
    
    admin_user_id = None
    regular_user_id = None
    category_id = None
    product_id = None
    order_id = None
    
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
                time.sleep(1)
        else:
            raise Exception("API did not start in time")
        
        # Initialize test data
        cls.admin_user_id = None
        cls.regular_user_id = None
        cls.category_id = None
        cls.product_id = None
        cls.order_id = None

    def test_01_health_check(self):
        """测试健康检查 - 验证统一响应格式"""
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        
        # 验证统一响应格式
        assert "success" in data
        assert "code" in data
        assert "message" in data
        assert "data" in data
        assert "timestamp" in data
        assert "request_id" in data
        
        assert data["success"] is True
        assert data["code"] == 200
        assert data["data"]["status"] == "healthy"
        print("✅ 健康检查通过 - 统一响应格式正确")

    def test_02_register_admin_user(self):
        """测试管理员用户注册 - 验证统一响应格式"""
        import random
        unique_id = random.randint(1000, 9999)
        user_data = {
            "username": f"testadmin{unique_id}",
            "email": f"testadmin{unique_id}@test.com",
            "password": "admin123"
        }
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        assert response.status_code == 201
        data = response.json()
        
        # 验证统一响应格式
        assert data["success"] is True
        assert data["code"] == 201
        assert "data" in data
        assert data["data"]["username"] == f"testadmin{unique_id}"
        assert data["data"]["email"] == f"testadmin{unique_id}@test.com"
        
        TestUnifiedAPI.admin_user_id = data["data"]["id"]
        print(f"✅ 管理员注册成功 - ID: {data['data']['id']}")

    def test_03_register_regular_user(self):
        """测试普通用户注册 - 验证统一响应格式"""
        import random
        unique_id = random.randint(1000, 9999)
        user_data = {
            "username": f"testuser{unique_id}",
            "email": f"testuser{unique_id}@test.com",
            "password": "user123"
        }
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        assert response.status_code == 201
        data = response.json()
        
        # 验证统一响应格式
        assert data["success"] is True
        assert data["code"] == 201
        assert data["data"]["username"] == f"testuser{unique_id}"
        assert data["data"]["email"] == f"testuser{unique_id}@test.com"
        
        TestUnifiedAPI.regular_user_id = data["data"]["id"]
        print(f"✅ 普通用户注册成功 - ID: {data['data']['id']}")

    def test_04_get_user_info(self):
        """测试获取用户信息 - 验证统一响应格式"""
        response = requests.get(
            f"{BASE_URL}/api/v1/users/me",
            auth=("testadmin", "admin123")
        )
        assert response.status_code == 200
        data = response.json()
        
        # 验证统一响应格式
        assert data["success"] is True
        assert data["code"] == 200
        assert data["data"]["username"] == "testadmin"
        print("✅ 获取用户信息成功")

    def test_05_get_categories_empty(self):
        """测试获取分类列表(空) - 验证统一响应格式"""
        response = requests.get(f"{BASE_URL}/api/v1/categories/")
        assert response.status_code == 200
        data = response.json()
        
        # 验证统一响应格式
        assert data["success"] is True
        assert data["code"] == 200
        assert data["message"] == "获取分类列表成功"
        # 空分类时data为None或空数组
        print("✅ 获取空分类列表成功")

    def test_06_get_products_empty(self):
        """测试获取产品列表(空) - 验证分页统一响应格式"""
        response = requests.get(f"{BASE_URL}/api/v1/products/")
        assert response.status_code == 200
        data = response.json()
        
        # 验证分页统一响应格式
        assert data["success"] is True
        assert data["code"] == 200
        assert data["message"] == "获取产品列表成功"
        assert "data" in data
        assert "items" in data["data"]
        assert "total" in data["data"]
        assert "page" in data["data"]
        assert "page_size" in data["data"]
        assert data["data"]["items"] == []
        assert data["data"]["total"] == 0
        print("✅ 获取空产品列表成功 - 分页格式正确")

    def test_07_validation_error(self):
        """测试验证错误 - 验证错误响应格式"""
        invalid_user_data = {
            "username": "",  # 无效用户名
            "email": "invalid-email",  # 无效邮箱
            "password": "123"  # 密码太短
        }
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=invalid_user_data)
        assert response.status_code == 422
        data = response.json()
        
        # 验证错误响应格式
        assert data["success"] is False
        assert data["code"] == 422
        assert data["message"] == "请求参数验证失败"
        assert "details" in data
        assert isinstance(data["details"], list)
        print("✅ 验证错误响应格式正确")

    def test_08_not_found_error(self):
        """测试404错误 - 验证错误响应格式"""
        response = requests.get(f"{BASE_URL}/api/v1/products/999999")
        assert response.status_code == 404
        data = response.json()
        
        # 验证错误响应格式
        assert data["success"] is False
        assert data["code"] == 404
        assert "message" in data
        assert "path" in data
        print("✅ 404错误响应格式正确")

    def test_09_unauthorized_error(self):
        """测试401错误 - 验证错误响应格式"""
        response = requests.get(f"{BASE_URL}/api/v1/users/")
        assert response.status_code == 401
        data = response.json()
        
        # 验证错误响应格式
        assert data["success"] is False
        assert data["code"] == 401
        assert "message" in data
        print("✅ 401错误响应格式正确")

    def test_10_api_documentation(self):
        """测试API文档可访问性"""
        response = requests.get(f"{BASE_URL}/docs")
        assert response.status_code == 200
        assert "swagger" in response.text.lower() or "openapi" in response.text.lower()
        print("✅ API文档可访问")

    def test_11_openapi_schema(self):
        """测试OpenAPI schema"""
        response = requests.get(f"{BASE_URL}/api/v1/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "info" in schema
        assert "paths" in schema
        print("✅ OpenAPI schema正确")

    def test_12_response_time(self):
        """测试响应时间"""
        import time
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/health")
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # 转换为毫秒
        assert response.status_code == 200
        assert response_time < 1000  # 响应时间应小于1秒
        print(f"✅ 响应时间: {response_time:.2f}ms")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])