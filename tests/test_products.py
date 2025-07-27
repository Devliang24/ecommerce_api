"""
产品管理模块测试
测试产品的CRUD操作、搜索、库存管理等功能
"""
import pytest
import requests
from test_base import APITestBase, BASE_URL, SharedTestData


class TestProducts(APITestBase):
    """产品管理API测试类"""
    
    @classmethod
    def setup_class(cls):
        super().setup_class()
        cls.shared_data = SharedTestData()
        
        # 创建测试用户
        cls.admin_token, cls.admin_user_id = cls.create_test_admin()
        cls.user_token, cls.user_id = cls.create_test_user()
        
        # 创建测试分类
        cls.category_id = cls.create_test_category(cls.admin_token)
        
        # 保存到共享数据
        cls.shared_data.admin_token = cls.admin_token
        cls.shared_data.user_token = cls.user_token
        cls.shared_data.category_id = cls.category_id
    
    def test_01_get_empty_products(self):
        """测试获取产品列表"""
        response = requests.get(f"{BASE_URL}/api/v1/products/")
        self.assert_response_success(response, 200)
        
        data = response.json()
        self.assert_pagination_response(data)
        # 不再假设产品列表为空，因为可能有预置数据
        assert "total" in data["data"]
        assert "items" in data["data"]
        assert isinstance(data["data"]["items"], list)
        print(f"✅ 获取产品列表成功，共 {data['data']['total']} 个产品")
    
    def test_02_admin_create_product(self):
        """测试管理员创建产品"""
        headers = self.get_headers(self.admin_token)
        product_data = self.generate_test_product_data(self.category_id)
        
        response = requests.post(f"{BASE_URL}/api/v1/products/", 
                               json=product_data, headers=headers)
        self.assert_response_success(response, 201)
        
        data = response.json()
        assert data["data"]["name"] == product_data["name"]
        assert data["data"]["price"] == product_data["price"]
        assert data["data"]["stock"] == product_data["stock"]
        assert data["data"]["category_id"] == product_data["category_id"]
        assert "id" in data["data"]
        
        # 保存产品ID供后续测试使用
        self.__class__.product_id = data["data"]["id"]
        self.shared_data.product_id = data["data"]["id"]
        print(f"✅ 创建产品成功，ID: {data['data']['id']}")
    
    def test_03_user_create_product_forbidden(self):
        """测试普通用户创建产品被拒绝"""
        headers = self.get_headers(self.user_token)
        product_data = self.generate_test_product_data(self.category_id)
        
        response = requests.post(f"{BASE_URL}/api/v1/products/", 
                               json=product_data, headers=headers)
        self.assert_response_error(response, 403)
        print("✅ 普通用户创建产品正确被拒绝")
    
    def test_04_create_product_invalid_price(self):
        """测试创建负价格产品"""
        headers = self.get_headers(self.admin_token)
        product_data = self.generate_test_product_data(self.category_id)
        product_data["price"] = -10.0
        
        response = requests.post(f"{BASE_URL}/api/v1/products/", 
                               json=product_data, headers=headers)
        self.assert_response_error(response, 400, "Price must be positive")
        print("✅ 负价格产品正确被拒绝")
    
    def test_05_create_product_negative_stock(self):
        """测试创建负库存产品"""
        headers = self.get_headers(self.admin_token)
        product_data = self.generate_test_product_data(self.category_id)
        product_data["stock"] = -5
        
        response = requests.post(f"{BASE_URL}/api/v1/products/", 
                               json=product_data, headers=headers)
        self.assert_response_error(response, 400, "Stock cannot be negative")
        print("✅ 负库存产品正确被拒绝")
    
    def test_06_create_product_invalid_category(self):
        """测试使用不存在的分类创建产品"""
        headers = self.get_headers(self.admin_token)
        product_data = self.generate_test_product_data(999999)  # 不存在的分类ID
        
        response = requests.post(f"{BASE_URL}/api/v1/products/", 
                               json=product_data, headers=headers)
        self.assert_response_error(response, 400, "Category not found")
        print("✅ 无效分类ID正确被拒绝")
    
    def test_07_get_all_products(self):
        """测试获取所有产品"""
        response = requests.get(f"{BASE_URL}/api/v1/products/")
        self.assert_response_success(response, 200)
        
        data = response.json()
        self.assert_pagination_response(data)
        assert data["data"]["total"] >= 1  # 至少有一个产品
        
        # 验证产品数据结构
        for product in data["data"]["items"]:
            assert "id" in product
            assert "name" in product
            assert "price" in product
            assert "stock" in product
        print(f"✅ 获取产品列表成功，共 {data['data']['total']} 个产品")
    
    def test_08_get_products_with_pagination(self):
        """测试分页获取产品"""
        params = {"skip": 0, "limit": 1}
        response = requests.get(f"{BASE_URL}/api/v1/products/", params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        assert len(data["data"]["items"]) <= 1
        assert data["data"]["page"] == 1
        assert data["data"]["page_size"] == 1
        print("✅ 分页获取产品成功")
    
    def test_09_get_product_by_id(self):
        """测试根据ID获取产品"""
        if not hasattr(self.__class__, 'product_id'):
            pytest.skip("No product ID available")
        
        response = requests.get(f"{BASE_URL}/api/v1/products/{self.product_id}")
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["id"] == self.product_id
        assert "name" in data["data"]
        assert "price" in data["data"]
        assert "category" in data["data"]  # 应该包含分类信息
        print("✅ 根据ID获取产品成功")
    
    def test_10_get_nonexistent_product(self):
        """测试获取不存在的产品"""
        response = requests.get(f"{BASE_URL}/api/v1/products/999999")
        self.assert_response_error(response, 404)
        print("✅ 获取不存在产品正确返回404")
    
    def test_11_filter_products_by_category(self):
        """测试按分类过滤产品"""
        params = {"category_id": self.category_id}
        response = requests.get(f"{BASE_URL}/api/v1/products/", params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        # 验证返回的产品都属于指定分类
        for product in data["data"]["items"]:
            assert product["category_id"] == self.category_id
        print(f"✅ 按分类过滤产品成功，找到 {len(data['data']['items'])} 个产品")
    
    def test_12_filter_products_by_price_range(self):
        """测试按价格范围过滤产品"""
        params = {"min_price": 0, "max_price": 1000}
        response = requests.get(f"{BASE_URL}/api/v1/products/", params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        # 验证返回的产品价格在范围内
        for product in data["data"]["items"]:
            assert 0 <= product["price"] <= 1000
        print("✅ 按价格范围过滤产品成功")
    
    def test_13_filter_products_invalid_price_range(self):
        """测试无效价格范围"""
        params = {"min_price": 1000, "max_price": 100}  # min > max
        response = requests.get(f"{BASE_URL}/api/v1/products/", params=params)
        
        self.assert_response_error(response, 400, "min_price cannot be greater than max_price")
        print("✅ 无效价格范围正确被拒绝")
    
    def test_14_filter_products_in_stock(self):
        """测试过滤有库存的产品"""
        params = {"in_stock": True}
        response = requests.get(f"{BASE_URL}/api/v1/products/", params=params)
        
        self.assert_response_success(response, 200)
        data = response.json()
        self.assert_pagination_response(data)
        
        # 验证返回的产品都有库存
        for product in data["data"]["items"]:
            assert product["stock"] > 0
        print("✅ 过滤有库存产品成功")
    
    def test_15_search_products(self):
        """测试搜索产品"""
        if not hasattr(self.__class__, 'product_id'):
            pytest.skip("No product ID available")
        
        # 获取产品名称的一部分作为搜索词
        response = requests.get(f"{BASE_URL}/api/v1/products/{self.product_id}")
        self.assert_response_success(response, 200)
        product_name = response.json()["data"]["name"]
        search_term = product_name[:5]  # 取前5个字符
        
        response = requests.get(f"{BASE_URL}/api/v1/products/search/{search_term}")
        self.assert_response_success(response, 200)
        
        data = response.json()
        self.assert_pagination_response(data)
        print(f"✅ 搜索产品成功，找到 {len(data['data']['items'])} 个结果")
    
    def test_16_search_products_short_term(self):
        """测试搜索词过短"""
        response = requests.get(f"{BASE_URL}/api/v1/products/search/a")
        self.assert_response_error(response, 400, "Search term must be at least 2 characters")
        print("✅ 搜索词过短正确被拒绝")
    
    def test_17_admin_update_product(self):
        """测试管理员更新产品"""
        if not hasattr(self.__class__, 'product_id'):
            pytest.skip("No product ID available")
        
        headers = self.get_headers(self.admin_token)
        update_data = {
            "name": f"Updated Product {self.generate_random_string(6)}",
            "description": "Updated description",
            "price": 199.99
        }
        
        response = requests.put(f"{BASE_URL}/api/v1/products/{self.product_id}", 
                               json=update_data, headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["name"] == update_data["name"]
        assert data["data"]["price"] == update_data["price"]
        print("✅ 更新产品成功")
    
    def test_18_update_product_invalid_price(self):
        """测试更新产品为无效价格"""
        if not hasattr(self.__class__, 'product_id'):
            pytest.skip("No product ID available")
        
        headers = self.get_headers(self.admin_token)
        update_data = {"price": -50.0}
        
        response = requests.put(f"{BASE_URL}/api/v1/products/{self.product_id}", 
                               json=update_data, headers=headers)
        self.assert_response_error(response, 400, "Price must be positive")
        print("✅ 无效价格更新正确被拒绝")
    
    def test_19_user_update_product_forbidden(self):
        """测试普通用户更新产品被拒绝"""
        if not hasattr(self.__class__, 'product_id'):
            pytest.skip("No product ID available")
        
        headers = self.get_headers(self.user_token)
        update_data = {"name": "User Updated Product"}
        
        response = requests.put(f"{BASE_URL}/api/v1/products/{self.product_id}", 
                               json=update_data, headers=headers)
        self.assert_response_error(response, 403)
        print("✅ 普通用户更新产品正确被拒绝")
    
    def test_20_admin_update_product_stock(self):
        """测试管理员更新产品库存"""
        if not hasattr(self.__class__, 'product_id'):
            pytest.skip("No product ID available")
        
        headers = self.get_headers(self.admin_token)
        new_stock = 100
        params = {"new_stock": new_stock}
        
        response = requests.patch(f"{BASE_URL}/api/v1/products/{self.product_id}/stock", 
                                 params=params, headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert data["data"]["stock"] == new_stock
        print(f"✅ 更新产品库存成功，新库存: {new_stock}")
    
    def test_21_admin_get_low_stock_products(self):
        """测试管理员获取低库存产品"""
        headers = self.get_headers(self.admin_token)
        params = {"threshold": 50}
        
        response = requests.get(f"{BASE_URL}/api/v1/products/admin/low-stock", 
                               params=params, headers=headers)
        self.assert_response_success(response, 200)
        
        data = response.json()
        assert "data" in data
        print(f"✅ 获取低库存产品成功，共 {len(data['data'])} 个")
    
    def test_22_user_get_low_stock_forbidden(self):
        """测试普通用户获取低库存产品被拒绝"""
        headers = self.get_headers(self.user_token)
        
        response = requests.get(f"{BASE_URL}/api/v1/products/admin/low-stock", 
                               headers=headers)
        self.assert_response_error(response, 403)
        print("✅ 普通用户获取低库存产品正确被拒绝")
    
    def test_23_get_products_by_category_endpoint(self):
        """测试通过分类端点获取产品"""
        response = requests.get(f"{BASE_URL}/api/v1/products/category/{self.category_id}")
        self.assert_response_success(response, 200)
        
        data = response.json()
        self.assert_pagination_response(data)
        
        # 验证返回的产品都属于指定分类
        for product in data["data"]["items"]:
            assert product["category_id"] == self.category_id
        print(f"✅ 通过分类端点获取产品成功")
    
    def test_24_get_products_by_nonexistent_category(self):
        """测试获取不存在分类的产品"""
        response = requests.get(f"{BASE_URL}/api/v1/products/category/999999")
        self.assert_response_error(response, 404, "Category not found")
        print("✅ 不存在分类正确返回404")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])