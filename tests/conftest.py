"""
测试配置文件 - 共享的测试设置和工具
"""
import pytest
import requests
import time

BASE_URL = "http://localhost:9099"


@pytest.fixture(scope="session", autouse=True)
def setup_api():
    """测试会话级别的API启动检查"""
    max_retries = 30
    for i in range(max_retries):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            if response.status_code == 200:
                print(f"✅ API ready after {i+1} attempts")
                break
        except requests.exceptions.RequestException:
            if i == max_retries - 1:
                raise Exception("❌ API did not start in time")
            time.sleep(2)


@pytest.fixture(scope="session")
def admin_auth():
    """管理员认证信息"""
    return ("admin", "admin123")


@pytest.fixture(scope="session")
def demo_auth():
    """演示用户认证信息"""
    return ("demo", "demo123")


@pytest.fixture(scope="session")
def base_url():
    """API基础URL"""
    return BASE_URL


def assert_success_response(response, expected_code=200):
    """验证成功响应格式的工具函数"""
    assert response.status_code == expected_code
    data = response.json()
    assert data["success"] is True
    assert data["code"] == expected_code
    assert "message" in data
    assert "timestamp" in data
    assert "request_id" in data
    return data


def assert_error_response(response, expected_code=400):
    """验证错误响应格式的工具函数"""
    assert response.status_code == expected_code
    data = response.json()
    assert data["success"] is False
    assert data["code"] == expected_code
    assert "message" in data
    assert "timestamp" in data
    assert "request_id" in data
    return data