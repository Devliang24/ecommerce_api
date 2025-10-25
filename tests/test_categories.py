"""
分类管理测试
"""
import requests
from conftest import assert_success_response, assert_error_response


class TestCategories:
    """分类管理测试"""
    
    category_id = None
    
    def test_get_categories(self, base_url):
        """测试获取分类列表"""
        response = requests.get(f"{base_url}/api/v1/categories/")
        data = assert_success_response(response)
        
        categories = data["data"]
        assert isinstance(categories, list)
        assert len(categories) >= 2  # 至少有预置的Electronics和Books
        
        # 验证分类结构
        for category in categories:
            assert "id" in category
            assert "name" in category
            assert "description" in category
            assert "created_at" in category
            assert "updated_at" in category
        
        print(f"✅ 获取到 {len(categories)} 个分类")

    def test_get_category_by_id(self, base_url):
        """测试根据ID获取分类"""
        # 先获取一个有效的分类ID
        categories_response = requests.get(f"{base_url}/api/v1/categories/")
        categories_data = assert_success_response(categories_response)
        category_id = categories_data["data"][0]["id"]
        
        response = requests.get(f"{base_url}/api/v1/categories/{category_id}")
        data = assert_success_response(response)
        
        category = data["data"]
        assert category["id"] == category_id
        assert "name" in category
        print(f"✅ 获取分类详情成功: {category['name']}")

    def test_get_nonexistent_category(self, base_url):
        """测试获取不存在的分类"""
        response = requests.get(f"{base_url}/api/v1/categories/999")
        assert_error_response(response, 404)
        print("✅ 不存在的分类正确返回404")

    def test_create_category(self, base_url, admin_headers):
        """测试创建分类（需要管理员权限）"""
        category_data = {
            "name": f"Test Category {int(requests.get(f'{base_url}/health').elapsed.total_seconds() * 1000)}",
            "description": "Test category description"
        }
        
        response = requests.post(f"{base_url}/api/v1/categories/", json=category_data, headers=admin_headers)
        data = assert_success_response(response, 201)
        
        category = data["data"]
        TestCategories.category_id = category["id"]  # 保存ID供其他测试使用
        assert category["name"] == category_data["name"]
        assert category["description"] == category_data["description"]
        print(f"✅ 创建分类成功: {category['name']} (ID: {category['id']})")

    def test_create_category_unauthorized(self, base_url, demo_headers):
        """测试非管理员创建分类"""
        category_data = {
            "name": "Unauthorized Category",
            "description": "Should not be created"
        }
        
        response = requests.post(f"{base_url}/api/v1/categories/", json=category_data, headers=demo_headers)
        assert_error_response(response, 403)
        print("✅ 非管理员创建分类正确被拒绝")
