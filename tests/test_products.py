"""
商品管理测试
"""
import requests
from conftest import assert_success_response, assert_error_response


class TestProducts:
    """商品管理测试"""
    
    product_id = None
    
    def test_get_products(self, base_url):
        """测试获取商品列表（使用POST搜索）"""
        search_data = {
            "skip": 0,
            "limit": 20
        }
        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data = assert_success_response(response)

        # 检查分页结构
        assert "items" in data["data"]
        assert "total" in data["data"]
        assert "page" in data["data"]
        assert "page_size" in data["data"]

        products = data["data"]["items"]
        assert isinstance(products, list)
        print(f"✅ 获取到 {len(products)} 个商品")

    def test_get_product_by_id(self, base_url):
        """测试根据ID获取商品"""
        # 先获取商品列表找到一个有效ID
        search_data = {"skip": 0, "limit": 10}
        products_response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        products_data = assert_success_response(products_response)

        if products_data["data"]["items"]:
            product_id = products_data["data"]["items"][0]["id"]

            response = requests.get(f"{base_url}/api/v1/products/{product_id}")
            data = assert_success_response(response)

            product = data["data"]
            assert product["id"] == product_id
            assert "name" in product
            assert "price" in product
            print(f"✅ 获取商品详情成功: {product['name']}")
        else:
            print("⚠️ 没有预置商品数据，跳过商品详情测试")

    def test_search_products(self, base_url):
        """测试商品搜索"""
        search_data = {
            "search": "phone",
            "skip": 0,
            "limit": 20
        }
        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data = assert_success_response(response)

        # 检查搜索结果结构
        assert "items" in data["data"]
        assert "total" in data["data"]
        print(f"✅ 商品搜索功能正常，找到 {data['data']['total']} 个结果")

    def test_create_product(self, base_url, admin_headers):
        """测试创建商品（需要管理员权限）"""
        # 先获取一个分类ID
        categories_response = requests.get(f"{base_url}/api/v1/categories/")
        categories_data = assert_success_response(categories_response)
        category_id = categories_data["data"][0]["id"]
        
        product_data = {
            "name": f"Test Product {int(requests.get(f'{base_url}/health').elapsed.total_seconds() * 1000)}",
            "description": "Test product description",
            "price": 99.99,
            "stock": 100,
            "category_id": category_id
        }
        
        response = requests.post(f"{base_url}/api/v1/products/", json=product_data, headers=admin_headers)
        data = assert_success_response(response, 201)
        
        product = data["data"]
        TestProducts.product_id = product["id"]  # 保存ID供其他测试使用
        assert product["name"] == product_data["name"]
        assert product["price"] == product_data["price"]
        assert product["stock"] == product_data["stock"]
        print(f"✅ 创建商品成功: {product['name']} (ID: {product['id']})")

    def test_create_product_unauthorized(self, base_url, demo_headers):
        """测试非管理员创建商品"""
        product_data = {
            "name": "Unauthorized Product",
            "description": "Should not be created",
            "price": 50.0,
            "stock": 10,
            "category_id": 1
        }
        
        response = requests.post(f"{base_url}/api/v1/products/", json=product_data, headers=demo_headers)
        assert_error_response(response, 403)
        print("✅ 非管理员创建商品正确被拒绝")

    def test_get_nonexistent_product(self, base_url):
        """测试获取不存在的商品"""
        response = requests.get(f"{base_url}/api/v1/products/999")
        assert_error_response(response, 404)
        print("✅ 不存在的商品正确返回404")
