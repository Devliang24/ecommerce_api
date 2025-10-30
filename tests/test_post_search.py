"""
测试新的POST搜索端点
"""
import pytest
import requests
from conftest import assert_success_response, assert_error_response, BASE_URL


class TestProductPostSearch:
    """测试商品POST搜索端点"""

    def test_post_product_search_basic(self, base_url):
        """测试基本商品POST搜索"""
        search_data = {
            "search": "phone",
            "skip": 0,
            "limit": 10
        }

        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data = assert_success_response(response)

        # 验证响应结构
        assert "items" in data["data"]
        assert "total" in data["data"]
        assert "page" in data["data"]
        assert "page_size" in data["data"]

        products = data["data"]["items"]
        assert isinstance(products, list)
        print(f"✅ POST搜索商品成功，找到 {len(products)} 个商品")

    def test_post_product_search_with_filters(self, base_url):
        """测试带过滤器的商品POST搜索"""
        search_data = {
            "category_id": 1,
            "min_price": 100,
            "max_price": 1000,
            "in_stock": True,
            "sort_by": "price",
            "sort_order": "asc",
            "skip": 0,
            "limit": 20
        }

        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data = assert_success_response(response)

        products = data["data"]["items"]
        assert isinstance(products, list)

        # 验证价格排序（升序）
        if len(products) > 1:
            for i in range(len(products) - 1):
                assert products[i]["price"] <= products[i + 1]["price"]

        print(f"✅ 带过滤器的POST搜索成功，找到 {len(products)} 个商品")

    def test_post_product_search_price_validation(self, base_url):
        """测试价格范围验证"""
        search_data = {
            "min_price": 1000,
            "max_price": 100,  # 错误：最小价格大于最大价格
            "skip": 0,
            "limit": 10
        }

        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        assert_error_response(response, 400)
        assert "min_price cannot be greater than max_price" in response.json()["message"]
        print("✅ 价格范围验证正常工作")

    def test_post_product_search_pagination(self, base_url):
        """测试分页功能"""
        # 第一页
        search_data = {
            "skip": 0,
            "limit": 5
        }
        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data1 = assert_success_response(response)

        # 第二页
        search_data["skip"] = 5
        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data2 = assert_success_response(response)

        # 验证分页信息
        assert data1["data"]["page"] == 1
        assert data2["data"]["page"] == 2
        print("✅ 分页功能正常工作")

    def test_post_quick_search(self, base_url):
        """测试快速搜索端点"""
        search_data = {
            "q": "phone",
            "skip": 0,
            "limit": 10
        }

        response = requests.post(f"{base_url}/api/v1/products/quick-search", json=search_data)
        data = assert_success_response(response)

        products = data["data"]["items"]
        assert isinstance(products, list)
        print(f"✅ 快速搜索成功，找到 {len(products)} 个商品")

    def test_post_quick_search_validation(self, base_url):
        """测试快速搜索验证"""
        # 空搜索词
        search_data = {
            "q": "",
            "skip": 0,
            "limit": 10
        }

        response = requests.post(f"{base_url}/api/v1/products/quick-search", json=search_data)
        assert_error_response(response, 422)  # 验证错误

        # 超长搜索词
        search_data["q"] = "a" * 501  # 超过500字符限制
        response = requests.post(f"{base_url}/api/v1/products/quick-search", json=search_data)
        assert_error_response(response, 422)  # 验证错误

        print("✅ 快速搜索验证正常工作")


class TestOrderPostSearch:
    """测试订单POST搜索端点"""

    def test_post_order_search_user(self, demo_headers, base_url):
        """测试用户订单POST搜索"""
        search_data = {
            "skip": 0,
            "limit": 10,
            "sort_by": "created_at",
            "sort_order": "desc"
        }

        response = requests.post(
            f"{base_url}/api/v1/orders/search",
            json=search_data,
            headers=demo_headers
        )
        data = assert_success_response(response)

        # 验证响应结构
        assert "items" in data["data"]
        assert "total" in data["data"]
        assert "page" in data["data"]
        assert "page_size" in data["data"]

        orders = data["data"]["items"]
        assert isinstance(orders, list)
        print(f"✅ 用户订单POST搜索成功，找到 {len(orders)} 个订单")

    def test_post_order_search_with_status_filter(self, demo_headers, base_url):
        """测试带状态过滤的订单搜索"""
        search_data = {
            "status": "pending",
            "skip": 0,
            "limit": 10
        }

        response = requests.post(
            f"{base_url}/api/v1/orders/search",
            json=search_data,
            headers=demo_headers
        )
        data = assert_success_response(response)

        orders = data["data"]["items"]
        assert isinstance(orders, list)

        # 验证所有订单都是pending状态
        for order in orders:
            assert order["status"] == "pending"

        print(f"✅ 状态过滤搜索成功，找到 {len(orders)} 个pending订单")

    def test_post_order_search_admin(self, admin_headers, base_url):
        """测试管理员订单POST搜索"""
        search_data = {
            "skip": 0,
            "limit": 20,
            "sort_by": "total_price",
            "sort_order": "desc"
        }

        response = requests.post(
            f"{base_url}/api/v1/orders/search",
            json=search_data,
            headers=admin_headers
        )
        data = assert_success_response(response)

        orders = data["data"]["items"]
        assert isinstance(orders, list)

        # 验证管理员能看到更多订单
        print(f"✅ 管理员订单搜索成功，找到 {len(orders)} 个订单")

    def test_post_admin_order_search_advanced(self, admin_headers, base_url):
        """测试高级管理员订单搜索"""
        search_data = {
            "status": "pending",
            "user_id": 1,
            "sort_by": "created_at",
            "sort_order": "asc",
            "skip": 0,
            "limit": 10
        }

        response = requests.post(
            f"{base_url}/api/v1/orders/admin/search",
            json=search_data,
            headers=admin_headers
        )
        data = assert_success_response(response)

        orders = data["data"]["items"]
        assert isinstance(orders, list)

        # 验证过滤条件
        for order in orders:
            assert order["status"] == "pending"
            if search_data["user_id"]:
                assert order["owner_id"] == search_data["user_id"]

        print(f"✅ 高级管理员搜索成功，找到 {len(orders)} 个符合条件的订单")

    def test_post_admin_order_search_unauthorized(self, demo_headers, base_url):
        """测试非管理员用户访问高级搜索"""
        search_data = {
            "skip": 0,
            "limit": 10
        }

        response = requests.post(
            f"{base_url}/api/v1/orders/admin/search",
            json=search_data,
            headers=demo_headers
        )
        assert_error_response(response, 403)  # 权限不足
        print("✅ 权限验证正常工作")

    def test_post_order_search_unauthorized(self, base_url):
        """测试未认证用户访问订单搜索"""
        search_data = {
            "skip": 0,
            "limit": 10
        }

        response = requests.post(f"{base_url}/api/v1/orders/search", json=search_data)
        assert_error_response(response, 401)  # 未认证
        print("✅ 认证验证正常工作")


class TestPostSearchAdvanced:
    """POST搜索端点高级功能测试"""

    def test_product_search_complex_filters(self, base_url):
        """测试产品搜索的复杂过滤器组合"""
        search_data = {
            "search": "phone",
            "category_id": 1,
            "min_price": 50,
            "max_price": 2000,
            "in_stock": True,
            "sort_by": "price",
            "sort_order": "asc",
            "skip": 0,
            "limit": 10
        }

        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data = assert_success_response(response)

        products = data["data"]["items"]

        # 验证价格排序
        if len(products) > 1:
            for i in range(len(products) - 1):
                assert products[i]["price"] <= products[i + 1]["price"]

        # 验证库存过滤
        for product in products:
            assert product["stock"] > 0
            assert product["is_active"] is True

        print(f"✅ 复杂过滤器测试通过，找到 {len(products)} 个商品")

    def test_order_search_with_multiple_filters(self, admin_headers, base_url):
        """测试订单搜索的多重过滤器"""
        # 先创建一些测试数据或使用现有数据
        search_data = {
            "status": "pending",
            "sort_by": "total_price",
            "sort_order": "desc",
            "skip": 0,
            "limit": 5
        }

        response = requests.post(
            f"{base_url}/api/v1/orders/admin/search",
            json=search_data,
            headers=admin_headers
        )
        data = assert_success_response(response)

        orders = data["data"]["items"]

        # 验证状态过滤
        for order in orders:
            assert order["status"] == "pending"

        # 验证价格排序（降序）
        if len(orders) > 1:
            for i in range(len(orders) - 1):
                assert orders[i]["total_price"] >= orders[i + 1]["total_price"]

        print(f"✅ 多重过滤器测试通过，找到 {len(orders)} 个pending订单")

    def test_post_search_pagination_edge_cases(self, base_url):
        """测试分页边界情况"""
        search_data = {
            "skip": 0,
            "limit": 1  # 最小限制
        }

        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data = assert_success_response(response)

        assert data["data"]["page"] == 1
        assert data["data"]["page_size"] == 1
        assert len(data["data"]["items"]) <= 1

        # 测试大页面大小
        search_data["limit"] = 100
        response = requests.post(f"{base_url}/api/v1/products/search", json=search_data)
        data = assert_success_response(response)

        assert data["data"]["page_size"] == 100
        assert len(data["data"]["items"]) <= 100

        print("✅ 分页边界测试通过")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])