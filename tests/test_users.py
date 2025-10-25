"""
用户管理测试
"""
import requests
from conftest import assert_success_response, assert_error_response


class TestUsers:
    """用户管理测试"""
    
    def test_get_current_user_profile(self, base_url, demo_headers):
        """测试获取当前用户资料"""
        response = requests.get(f"{base_url}/api/v1/users/me", headers=demo_headers)
        data = assert_success_response(response)
        
        user = data["data"]
        assert user["username"] == "demo"
        assert user["role"] == "user"
        assert "password" not in user  # 确保密码不返回
        assert "created_at" in user
        assert "updated_at" in user
        print(f"✅ 获取用户资料成功: {user['username']} ({user['email']})")

    def test_update_user_profile(self, base_url, demo_headers):
        """测试更新用户资料"""
        update_data = {
            "full_name": "Updated Demo User",
            "shipping_address": "456 Updated Street, New City, 54321"
        }
        
        response = requests.put(f"{base_url}/api/v1/users/me", json=update_data, headers=demo_headers)
        data = assert_success_response(response)
        
        user = data["data"]
        assert user["full_name"] == update_data["full_name"]
        assert user["shipping_address"] == update_data["shipping_address"]
        print(f"✅ 更新用户资料成功: {user['full_name']}")

    def test_user_profile_unauthorized(self, base_url):
        """测试未授权访问用户资料"""
        response = requests.get(f"{base_url}/api/v1/users/me")
        assert_error_response(response, 401)
        print("✅ 未授权访问用户资料正确被拒绝")

    def test_update_profile_unauthorized(self, base_url):
        """测试未授权更新用户资料"""
        update_data = {"full_name": "Hacker"}
        
        response = requests.put(f"{base_url}/api/v1/users/me", json=update_data)
        assert_error_response(response, 401)
        print("✅ 未授权更新用户资料正确被拒绝")
