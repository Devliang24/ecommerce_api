"""
认证和用户管理测试
"""
import requests
from conftest import assert_success_response, assert_error_response


class TestAuth:
    """认证相关测试"""
    
    def test_admin_auth(self, base_url, admin_headers):
        """测试管理员认证"""
        response = requests.get(f"{base_url}/api/v1/users/me", headers=admin_headers)
        data = assert_success_response(response)
        
        user = data["data"]
        assert user["username"] == "admin"
        assert user["role"] == "admin"
        assert user["is_active"] is True
        print("✅ 管理员认证成功")

    def test_demo_user_auth(self, base_url, demo_headers):
        """测试演示用户认证"""
        response = requests.get(f"{base_url}/api/v1/users/me", headers=demo_headers)
        data = assert_success_response(response)
        
        user = data["data"]
        assert user["username"] == "demo"
        assert user["role"] == "user"
        assert user["is_active"] is True
        print("✅ 演示用户认证成功")

    def test_register_user(self, base_url):
        """测试用户注册"""
        user_data = {
            "username": f"testuser_{int(requests.get(f'{base_url}/health').elapsed.total_seconds() * 1000000)}",
            "email": f"test_{int(requests.get(f'{base_url}/health').elapsed.total_seconds() * 1000000)}@example.com",
            "password": "testpass123",
            "full_name": "Test User"
        }
        
        response = requests.post(f"{base_url}/api/v1/auth/register", json=user_data)
        data = assert_success_response(response, 201)
        
        user = data["data"]
        assert user["username"] == user_data["username"]
        assert user["email"] == user_data["email"]
        assert user["role"] == "user"
        assert "password" not in user  # 确保密码不返回
        print("✅ 用户注册成功")

    def test_unauthorized_access(self, base_url):
        """测试未授权访问"""
        # 测试需要管理员权限的接口
        response = requests.post(f"{base_url}/api/v1/categories/", json={"name": "Test"})
        assert_error_response(response, 401)
        
        # 测试错误的认证信息
        headers = {"Authorization": "Bearer invalid"}
        response = requests.get(f"{base_url}/api/v1/users/me", headers=headers)
        assert_error_response(response, 401)
        print("✅ 未授权访问正确拒绝")
