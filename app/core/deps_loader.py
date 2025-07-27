"""Conditional dependency loader based on mock mode"""
from app.core.config import settings

# Conditional imports based on mock mode
if settings.USE_MOCK_DB:
    # Mock implementations
    from app.mock.session import get_db
    from app.mock.redis_client import mock_redis_client as redis_client
    from app.mock.dao.user import mock_user_dao as user_dao
    from app.mock.dao.product import mock_product_dao as product_dao
    from app.mock.dao.category import mock_category_dao as category_dao
    from app.mock.dao.cart import mock_cart_dao as cart_dao
    from app.mock.dao.order import mock_order_dao as order_dao
else:
    # Real implementations
    from app.db.session import get_db
    from app.core.redis_client import redis_client
    from app.dao.user import user_dao
    from app.dao.product import product_dao
    from app.dao.category import category_dao
    from app.dao.cart import cart_dao
    from app.dao.order import order_dao

__all__ = [
    'get_db',
    'redis_client',
    'user_dao',
    'product_dao',
    'category_dao',
    'cart_dao',
    'order_dao'
]