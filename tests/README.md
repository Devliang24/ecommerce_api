# E-commerce API 测试套件

## 📋 测试模块说明

本测试套件按功能模块组织，覆盖了轻量化电商API的17个核心接口。

### 🏗️ 测试结构

```
tests/
├── conftest.py           # 测试配置和共享工具
├── pytest.ini           # Pytest配置文件
├── README.md            # 测试说明文档
├── test_health.py       # 健康检查和基础服务
├── test_auth.py         # 认证和用户注册
├── test_categories.py   # 分类管理
├── test_products.py     # 商品管理
├── test_cart.py         # 购物车功能
├── test_orders.py       # 订单管理
└── test_users.py        # 用户资料管理
```

### 🧪 测试模块详情

#### 1. 健康检查 (`test_health.py`)
- **test_health_check**: 验证API健康状态
- **test_api_documentation**: 验证Swagger文档访问
- **test_openapi_spec**: 验证OpenAPI规范

#### 2. 认证模块 (`test_auth.py`)
- **test_admin_auth**: 管理员认证验证
- **test_demo_user_auth**: 演示用户认证验证
- **test_register_user**: 用户注册功能
- **test_unauthorized_access**: 未授权访问拒绝

#### 3. 分类管理 (`test_categories.py`)
- **test_get_categories**: 获取分类列表
- **test_get_category_by_id**: 根据ID获取分类
- **test_create_category**: 创建分类（管理员）
- **test_get_nonexistent_category**: 404错误处理
- **test_create_category_unauthorized**: 权限验证

#### 4. 商品管理 (`test_products.py`)
- **test_get_products**: 获取商品列表（分页）
- **test_get_product_by_id**: 根据ID获取商品
- **test_search_products**: 商品搜索功能
- **test_create_product**: 创建商品（管理员）
- **test_get_nonexistent_product**: 404错误处理
- **test_create_product_unauthorized**: 权限验证

#### 5. 购物车功能 (`test_cart.py`)
- **test_get_empty_cart**: 获取购物车
- **test_add_to_cart**: 添加商品到购物车
- **test_remove_from_cart**: 从购物车移除商品
- **test_cart_unauthorized**: 未授权访问拒绝

#### 6. 订单管理 (`test_orders.py`)
- **test_checkout_order**: 下单结账流程
- **test_get_user_orders**: 获取用户订单列表
- **test_get_order_by_id**: 根据ID获取订单详情
- **test_admin_get_all_orders**: 管理员获取所有订单
- **test_get_nonexistent_order**: 404错误处理
- **test_orders_unauthorized**: 未授权访问拒绝

#### 7. 用户管理 (`test_users.py`)
- **test_get_current_user_profile**: 获取当前用户资料
- **test_update_user_profile**: 更新用户资料
- **test_user_profile_unauthorized**: 未授权访问拒绝
- **test_update_profile_unauthorized**: 未授权更新拒绝

## 🚀 运行测试

### 运行所有测试
```bash
python3 -m pytest tests/ -v
```

### 按模块运行测试
```bash
# 健康检查
python3 -m pytest tests/test_health.py -v

# 认证测试
python3 -m pytest tests/test_auth.py -v

# 分类管理测试
python3 -m pytest tests/test_categories.py -v

# 商品管理测试
python3 -m pytest tests/test_products.py -v

# 购物车测试
python3 -m pytest tests/test_cart.py -v

# 订单管理测试
python3 -m pytest tests/test_orders.py -v

# 用户管理测试
python3 -m pytest tests/test_users.py -v
```

### 按标记运行测试
```bash
# 冒烟测试
python3 -m pytest -m smoke -v

# 认证相关测试
python3 -m pytest -m auth -v

# 集成测试
python3 -m pytest -m integration -v
```

## 📊 测试覆盖范围

- ✅ **17个核心API接口** 100%覆盖
- ✅ **认证和授权** 完整验证
- ✅ **错误处理** HTTP状态码验证
- ✅ **响应格式** 企业规范统一格式
- ✅ **业务流程** 端到端测试流程
- ✅ **权限控制** 管理员/用户权限验证

## 🔧 测试配置

### 预置测试账户
- **管理员**: `admin` / `admin123`
- **演示用户**: `demo` / `demo123`

### API端点
- **基础URL**: `http://localhost:9099`
- **健康检查**: `/health`
- **API文档**: `/docs`

### 响应格式验证
所有测试都会验证统一的企业规范响应格式：
```json
{
    "success": true/false,
    "code": 200,
    "message": "操作成功",
    "data": {...},
    "timestamp": "2025-07-27T...",
    "request_id": "abc123"
}
```

## 📝 注意事项

1. **API启动检查**: 测试开始前会自动等待API服务启动
2. **数据依赖**: 某些测试依赖于预置的分类和商品数据
3. **用户隔离**: 测试使用预置用户，不会影响其他数据
4. **容器部署**: 测试设计用于容器化部署的API

## 🎯 测试目标

确保轻量化电商API的：
- **功能完整性**: 所有核心业务功能正常
- **安全性**: 认证和授权机制有效
- **稳定性**: 错误处理和边界情况
- **规范性**: 响应格式符合企业标准