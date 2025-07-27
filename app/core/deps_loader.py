"""Dependency loader for lightweight mock mode"""
# Mock implementations only
from app.mock.session import get_db
from app.mock.redis_client import mock_redis_client as redis_client
from app.mock.dao.user import mock_user_dao as user_dao
from app.mock.dao.product import mock_product_dao as product_dao
from app.mock.dao.category import mock_category_dao as category_dao
from app.mock.dao.cart import mock_cart_dao as cart_dao
from app.mock.dao.order import mock_order_dao as order_dao

__all__ = [
    'get_db',
    'redis_client',
    'user_dao',
    'product_dao',
    'category_dao',
    'cart_dao',
    'order_dao'
]