"""
健康检查和基础服务测试
"""
import requests
from conftest import assert_success_response


class TestHealthAndBasic:
    """健康检查和基础服务测试"""
    
    def test_health_check(self, base_url):
        """测试健康检查接口"""
        response = requests.get(f"{base_url}/health")
        data = assert_success_response(response)
        
        assert data["data"]["status"] == "healthy"
        assert data["data"]["service"] == "E-commerce API Core Edition"
        assert data["data"]["version"] == "1.0.0"
        assert data["data"]["database"] == "sqlite"
        print("✅ 健康检查通过")

    def test_api_documentation(self, base_url):
        """测试API文档访问"""
        response = requests.get(f"{base_url}/docs")
        assert response.status_code == 200
        print("✅ API文档可访问")

    def test_openapi_spec(self, base_url):
        """测试OpenAPI规范访问"""
        response = requests.get(f"{base_url}/api/v1/openapi.json")
        assert response.status_code == 200
        spec = response.json()
        assert "openapi" in spec
        assert "info" in spec
        print("✅ OpenAPI规范可访问")
