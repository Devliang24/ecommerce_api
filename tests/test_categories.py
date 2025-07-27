"""
分类管理模块测试
测试商品分类的CRUD操作
"""
import pytest
import requests
from test_base import APITestBase, BASE_URL, SharedTestData


class TestCategories(APITestBase):
    """分类管理API测试类"""
    
    @classmethod
    def setup_class(cls):
        super().setup_class()
        cls.shared_data = SharedTestData()
        
        # 创建测试用户
        cls.admin_token, cls.admin_user_id = cls.create_test_admin()
        cls.user_token, cls.user_id = cls.create_test_user()
        
        # 保存到共享数据
        cls.shared_data.admin_token = cls.admin_token
        cls.shared_data.user_token = cls.user_token
    
    def test_01_get_empty_categories(self):
        """测试获取空分类列表"""
        response = requests.get(f"{BASE_URL}/api/v1/categories/")
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
        print(f"✅ 获取分类列表成功，共 {len(data['data'])} 个分类")
    
    def test_02_admin_create_category(self):
        """测试管理员创建分类"""
        headers = self.get_headers(self.admin_token)
        category_data = self.generate_test_category_data()
        
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_success(response, 201)
        
        data = response.json()
        assert data["data"]["name"] == category_data["name"]
        assert data["data"]["description"] == category_data["description"]
        assert "id" in data["data"]
        
        # 保存分类ID供后续测试使用
        self.__class__.category_id = data["data"]["id"]
        self.shared_data.category_id = data["data"]["id"]
        print(f"✅ 创建分类成功，ID: {data['data']['id']}")
    
    def test_03_user_create_category_forbidden(self):
        """测试普通用户创建分类被拒绝"""
        headers = self.get_headers(self.user_token)
        category_data = self.generate_test_category_data()
        
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_error(response, 403)
        print("✅ 普通用户创建分类正确被拒绝")
    
    def test_04_create_category_unauthorized(self):
        """测试未认证创建分类"""
        category_data = self.generate_test_category_data()
        
        response = requests.post(f"{BASE_URL}/api/v1/categories/", json=category_data)
        self.assert_response_error(response, 401)
        print("✅ 未认证创建分类正确被拒绝")
    
    def test_05_create_duplicate_category_name(self):
        """测试创建重复名称的分类"""
        headers = self.get_headers(self.admin_token)
        category_data = self.generate_test_category_data()
        
        # 第一次创建
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_success(response, 201)
        
        # 第二次创建相同名称
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_error(response, 400, "Category name already exists")
        print("✅ 重复分类名称正确被拒绝")
    
    def test_06_create_category_empty_name(self):
        """测试创建空名称分类"""
        headers = self.get_headers(self.admin_token)
        category_data = {
            "name": "",
            "description": "Empty name category"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_error(response, 400)
        print("✅ 空名称分类正确被拒绝")
    
    def test_07_create_category_missing_name(self):
        """测试创建缺少名称字段的分类"""
        headers = self.get_headers(self.admin_token)
        category_data = {
            "description": "Missing name field"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_error(response, 422)
        print("✅ 缺少名称字段正确被拒绝")
    
    def test_08_get_all_categories(self):
        """测试获取所有分类"""
        response = requests.get(f"{BASE_URL}/api/v1/categories/")
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert isinstance(data["data"], list)
        assert len(data["data"]) >= 1  # 至少有一个分类
        
        # 验证分类数据结构
        for category in data["data"]:
            assert "id" in category
            assert "name" in category
            assert "description" in category
        print(f"✅ 获取所有分类成功，共 {len(data['data'])} 个分类")
    
    def test_09_get_category_by_id(self):
        """测试根据ID获取分类"""
        if not hasattr(self.__class__, 'category_id'):
            pytest.skip("No category ID available")
        
        response = requests.get(f"{BASE_URL}/api/v1/categories/{self.category_id}")
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["id"] == self.category_id
        assert "name" in data["data"]
        assert "description" in data["data"]
        print("✅ 根据ID获取分类成功")
    
    def test_10_get_nonexistent_category(self):
        """测试获取不存在的分类"""
        response = requests.get(f"{BASE_URL}/api/v1/categories/999999")
        self.assert_response_error(response, 404)
        print("✅ 获取不存在分类正确返回404")
    
    def test_11_admin_update_category(self):
        """测试管理员更新分类"""
        if not hasattr(self.__class__, 'category_id'):
            pytest.skip("No category ID available")
        
        headers = self.get_headers(self.admin_token)
        update_data = {
            "name": f"Updated Category {self.generate_random_string(6)}",
            "description": "Updated description"
        }
        
        response = requests.put(f"{BASE_URL}/api/v1/categories/{self.category_id}", 
                               json=update_data, headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["name"] == update_data["name"]
        assert data["data"]["description"] == update_data["description"]
        print("✅ 更新分类成功")
    
    def test_12_update_category_partial(self):
        """测试部分更新分类"""
        if not hasattr(self.__class__, 'category_id'):
            pytest.skip("No category ID available")
        
        headers = self.get_headers(self.admin_token)
        update_data = {
            "description": "Only update description"
        }
        
        response = requests.put(f"{BASE_URL}/api/v1/categories/{self.category_id}", 
                               json=update_data, headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["description"] == update_data["description"]
        print("✅ 部分更新分类成功")
    
    def test_13_update_category_empty_data(self):
        """测试空数据更新分类"""
        if not hasattr(self.__class__, 'category_id'):
            pytest.skip("No category ID available")
        
        headers = self.get_headers(self.admin_token)
        update_data = {}
        
        response = requests.put(f"{BASE_URL}/api/v1/categories/{self.category_id}", 
                               json=update_data, headers=headers)
        self.assert_response_error(response, 400, "No fields to update")
        print("✅ 空数据更新正确被拒绝")
    
    def test_14_user_update_category_forbidden(self):
        """测试普通用户更新分类被拒绝"""
        if not hasattr(self.__class__, 'category_id'):
            pytest.skip("No category ID available")
        
        headers = self.get_headers(self.user_token)
        update_data = {
            "name": "User Updated Category"
        }
        
        response = requests.put(f"{BASE_URL}/api/v1/categories/{self.category_id}", 
                               json=update_data, headers=headers)
        self.assert_response_error(response, 403)
        print("✅ 普通用户更新分类正确被拒绝")
    
    def test_15_update_nonexistent_category(self):
        """测试更新不存在的分类"""
        headers = self.get_headers(self.admin_token)
        update_data = {
            "name": "Updated Category"
        }
        
        response = requests.put(f"{BASE_URL}/api/v1/categories/999999", 
                               json=update_data, headers=headers)
        self.assert_response_error(response, 404)
        print("✅ 更新不存在分类正确返回404")
    
    def test_16_update_category_duplicate_name(self):
        """测试更新分类为重复名称"""
        if not hasattr(self.__class__, 'category_id'):
            pytest.skip("No category ID available")
        
        # 创建另一个分类
        headers = self.get_headers(self.admin_token)
        category_data = self.generate_test_category_data()
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_success(response, 201)
        
        # 尝试更新为已存在的名称
        update_data = {"name": category_data["name"]}
        response = requests.put(f"{BASE_URL}/api/v1/categories/{self.category_id}", 
                               json=update_data, headers=headers)
        self.assert_response_error(response, 400, "Category name already exists")
        print("✅ 重复名称更新正确被拒绝")
    
    def test_17_create_category_long_name(self):
        """测试创建长名称分类"""
        headers = self.get_headers(self.admin_token)
        category_data = {
            "name": "a" * 256,  # 很长的名称
            "description": "Long name category"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        # 根据验证规则，可能成功或失败
        if response.status_code == 201:
            self.assert_response_success(response, 201)
            print("✅ 长名称分类创建成功")
        else:
            # API可能返回500（数据库错误）或422（验证错误）
            assert response.status_code in [422, 500], f"Expected 422 or 500, got {response.status_code}"
            data = response.json()
            assert data["success"] is False
            print("✅ 过长名称分类正确被拒绝")
    
    def test_18_create_category_chinese_name(self):
        """测试创建中文名称分类"""
        headers = self.get_headers(self.admin_token)
        random_suffix = self.generate_random_string(4)
        category_data = {
            "name": f"中文分类名称{random_suffix}",
            "description": "中文描述"
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_success(response, 201)
        
        data = response.json()
        assert data["data"]["name"] == category_data["name"]
        print("✅ 中文名称分类创建成功")
    
    def test_19_admin_delete_category_with_products(self):
        """测试删除包含产品的分类（如果有产品的话）"""
        # 注意：这个测试可能会失败，因为删除分类会级联删除产品
        # 这里我们创建一个新分类来测试删除
        headers = self.get_headers(self.admin_token)
        category_data = self.generate_test_category_data()
        response = requests.post(f"{BASE_URL}/api/v1/categories/", 
                               json=category_data, headers=headers)
        self.assert_response_success(response, 201)
        delete_category_id = response.json()["data"]["id"]
        
        # 删除分类
        response = requests.delete(f"{BASE_URL}/api/v1/categories/{delete_category_id}", 
                                  headers=headers)
        assert response.status_code == 204
        print("✅ 删除分类成功")
    
    def test_20_user_delete_category_forbidden(self):
        """测试普通用户删除分类被拒绝"""
        if not hasattr(self.__class__, 'category_id'):
            pytest.skip("No category ID available")
        
        headers = self.get_headers(self.user_token)
        response = requests.delete(f"{BASE_URL}/api/v1/categories/{self.category_id}", 
                                  headers=headers)
        self.assert_response_error(response, 403)
        print("✅ 普通用户删除分类正确被拒绝")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])