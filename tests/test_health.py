"""
健康检查模块测试
测试API健康检查和系统状态
"""
import pytest
import requests
import time
from test_base import APITestBase, BASE_URL


class TestHealth(APITestBase):
    """健康检查API测试类"""
    
    def test_01_health_check_basic(self):
        """测试基本健康检查"""
        response = requests.get(f"{BASE_URL}/health")
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert "success" in data
        assert "code" in data
        assert "message" in data
        assert "data" in data
        assert "timestamp" in data
        assert "request_id" in data
        
        assert data["success"] is True
        assert data["code"] == 200
        assert data["data"]["status"] == "healthy"
        print("✅ 基本健康检查通过")
    
    def test_02_health_check_response_structure(self):
        """测试健康检查响应结构"""
        response = requests.get(f"{BASE_URL}/health")
        self.assert_response_success(response, 200)
        
        data = response.json()
        health_data = data["data"]
        
        # 验证必要字段
        assert "status" in health_data
        assert health_data["status"] == "healthy"
        
        # 可能包含的其他字段
        expected_fields = ["redis", "database", "version", "uptime", "memory", "cpu"]
        found_fields = []
        for field in expected_fields:
            if field in health_data:
                found_fields.append(field)
        
        print(f"✅ 健康检查包含字段: {found_fields}")
    
    def test_03_health_check_response_time(self):
        """测试健康检查响应时间"""
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/health")
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # 转换为毫秒
        
        self.assert_response_success(response, 200)
        assert response_time < 1000  # 响应时间应小于1秒
        print(f"✅ 健康检查响应时间: {response_time:.2f}ms")
    
    def test_04_health_check_multiple_requests(self):
        """测试多次健康检查请求"""
        for i in range(5):
            response = requests.get(f"{BASE_URL}/health")
            self.assert_response_success(response, 200)
            
            data = response.json()
            assert data["success"] is True
            assert data["data"]["status"] == "healthy"
        
        print("✅ 多次健康检查请求都成功")
    
    def test_05_health_check_concurrent_requests(self):
        """测试并发健康检查请求"""
        import threading
        import queue
        
        results = queue.Queue()
        
        def make_request():
            try:
                response = requests.get(f"{BASE_URL}/health", timeout=5)
                results.put(("success", response.status_code, response.json()))
            except Exception as e:
                results.put(("error", str(e), None))
        
        # 创建5个并发请求
        threads = []
        for i in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        # 检查结果
        success_count = 0
        while not results.empty():
            result_type, status_or_error, data = results.get()
            if result_type == "success":
                assert status_or_error == 200
                assert data["success"] is True
                success_count += 1
            else:
                print(f"请求失败: {status_or_error}")
        
        assert success_count >= 4  # 至少4个请求成功
        print(f"✅ 并发请求成功: {success_count}/5")
    
    def test_06_health_check_headers(self):
        """测试健康检查响应头"""
        response = requests.get(f"{BASE_URL}/health")
        self.assert_response_success(response, 200)
        
        # 检查重要的响应头
        headers = response.headers
        assert "Content-Type" in headers
        assert "application/json" in headers["Content-Type"]
        
        # 可能存在的其他头
        optional_headers = ["X-Request-ID", "X-Response-Time", "Server", "Date"]
        found_headers = []
        for header in optional_headers:
            if header in headers:
                found_headers.append(header)
        
        print(f"✅ 健康检查响应头检查通过，包含: {found_headers}")
    
    def test_07_health_check_with_different_methods(self):
        """测试不同HTTP方法的健康检查"""
        # GET 方法（正常）
        response = requests.get(f"{BASE_URL}/health")
        self.assert_response_success(response, 200)
        
        # POST 方法（可能不支持）
        response = requests.post(f"{BASE_URL}/health")
        if response.status_code == 405:
            print("✅ POST方法正确返回405 Method Not Allowed")
        elif response.status_code == 200:
            print("✅ POST方法也支持健康检查")
        else:
            print(f"ℹ️ POST方法返回状态码: {response.status_code}")
        
        # HEAD 方法（可能支持）
        response = requests.head(f"{BASE_URL}/health")
        if response.status_code in [200, 405]:
            print(f"✅ HEAD方法返回状态码: {response.status_code}")
    
    def test_08_health_check_with_query_parameters(self):
        """测试带查询参数的健康检查"""
        # 健康检查端点通常忽略查询参数
        params = {"test": "value", "timestamp": int(time.time())}
        response = requests.get(f"{BASE_URL}/health", params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "healthy"
        print("✅ 带查询参数的健康检查正常")
    
    def test_09_health_check_json_format(self):
        """测试健康检查JSON格式"""
        response = requests.get(f"{BASE_URL}/health")
        self.assert_response_success(response, 200)
        
        # 确保返回的是有效的JSON
        try:
            data = response.json()
            assert isinstance(data, dict)
        except Exception as e:
            pytest.fail(f"健康检查返回的不是有效JSON: {e}")
        
        # 检查JSON结构的一致性
        required_keys = ["success", "code", "message", "data"]
        for key in required_keys:
            assert key in data, f"缺少必需的键: {key}"
        
        print("✅ 健康检查JSON格式正确")
    
    def test_10_health_check_stress_test(self):
        """测试健康检查压力测试"""
        success_count = 0
        total_requests = 20
        max_response_time = 0
        
        for i in range(total_requests):
            start_time = time.time()
            try:
                response = requests.get(f"{BASE_URL}/health", timeout=2)
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                max_response_time = max(max_response_time, response_time)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success") is True:
                        success_count += 1
            except Exception as e:
                print(f"请求 {i+1} 失败: {e}")
        
        success_rate = (success_count / total_requests) * 100
        assert success_rate >= 90, f"成功率过低: {success_rate}%"
        assert max_response_time < 2000, f"最大响应时间过长: {max_response_time}ms"
        
        print(f"✅ 压力测试通过: {success_count}/{total_requests} ({success_rate:.1f}%), 最大响应时间: {max_response_time:.2f}ms")
    
    def test_11_api_documentation_accessible(self):
        """测试API文档可访问性"""
        response = requests.get(f"{BASE_URL}/docs")
        assert response.status_code == 200
        
        content = response.text.lower()
        assert "swagger" in content or "openapi" in content or "api" in content
        print("✅ API文档可访问")
    
    def test_12_openapi_schema_accessible(self):
        """测试OpenAPI规范可访问性"""
        response = requests.get(f"{BASE_URL}/api/v1/openapi.json")
        
        if response.status_code == 200:
            try:
                schema = response.json()
                assert "openapi" in schema or "swagger" in schema
                assert "info" in schema
                assert "paths" in schema
                print("✅ OpenAPI规范可访问")
            except Exception as e:
                print(f"⚠️ OpenAPI规范格式错误: {e}")
        else:
            # 尝试其他可能的路径
            alternative_paths = ["/openapi.json", "/api/openapi.json", "/swagger.json"]
            found = False
            for path in alternative_paths:
                alt_response = requests.get(f"{BASE_URL}{path}")
                if alt_response.status_code == 200:
                    print(f"✅ OpenAPI规范在 {path} 可访问")
                    found = True
                    break
            
            if not found:
                print("ℹ️ 未找到OpenAPI规范端点")
    
    def test_13_root_endpoint(self):
        """测试根端点"""
        response = requests.get(f"{BASE_URL}/")
        
        # 根端点可能返回不同的状态码
        if response.status_code == 200:
            print("✅ 根端点可访问")
        elif response.status_code == 404:
            print("ℹ️ 根端点返回404（正常）")
        elif response.status_code == 307 or response.status_code == 308:
            print("ℹ️ 根端点重定向（正常）")
        else:
            print(f"ℹ️ 根端点返回状态码: {response.status_code}")
    
    def test_14_cors_headers(self):
        """测试CORS头（如果适用）"""
        response = requests.get(f"{BASE_URL}/health")
        headers = response.headers
        
        cors_headers = []
        if "Access-Control-Allow-Origin" in headers:
            cors_headers.append("Access-Control-Allow-Origin")
        if "Access-Control-Allow-Methods" in headers:
            cors_headers.append("Access-Control-Allow-Methods")
        if "Access-Control-Allow-Headers" in headers:
            cors_headers.append("Access-Control-Allow-Headers")
        
        if cors_headers:
            print(f"✅ 发现CORS头: {cors_headers}")
        else:
            print("ℹ️ 未发现CORS头")
    
    def test_15_health_check_consistency(self):
        """测试健康检查一致性"""
        responses = []
        for i in range(3):
            response = requests.get(f"{BASE_URL}/health")
            self.assert_response_success(response, 200)
            responses.append(response.json())
            time.sleep(0.1)  # 短暂间隔
        
        # 检查响应结构一致性
        first_keys = set(responses[0].keys())
        for response in responses[1:]:
            assert set(response.keys()) == first_keys, "响应结构不一致"
        
        # 检查关键字段一致性
        for response in responses:
            assert response["success"] is True
            assert response["code"] == 200
            assert response["data"]["status"] == "healthy"
        
        print("✅ 健康检查响应一致性验证通过")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])