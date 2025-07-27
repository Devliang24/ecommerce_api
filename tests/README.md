# 测试说明

## 概述

本项目包含一个综合测试文件 `test_api.py`，涵盖了E-commerce API的17个核心接口功能。

## 测试内容

- ✅ 健康检查
- ✅ API文档访问
- ✅ 用户注册
- ✅ 用户认证验证
- ✅ 商品分类管理 (创建、获取列表、根据ID获取)
- ✅ 商品管理 (创建、获取列表、根据ID获取、搜索)
- ✅ 购物车操作 (获取、添加商品、移除商品)
- ✅ 订单管理 (结账、获取用户订单、根据ID获取、管理员获取所有订单)
- ✅ 权限控制验证

## 运行测试

### 前提条件

确保API服务正在运行：

```bash
# Docker方式
docker compose up -d

# 或本地方式
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

### 运行测试

```bash
# 运行所有测试
python -m pytest tests/test_api.py -v

# 运行特定测试
python -m pytest tests/test_api.py::TestECommerceAPI::test_01_health_check -v

# 直接运行测试文件
python tests/test_api.py
```

## 测试结果

所有20个测试用例通过表示17个核心API接口功能正常，可以进行部署和使用。

## 注意事项

- 测试使用内置的预设用户数据 (admin/demo)
- 每次重启API服务时数据会重置
- 测试会动态创建测试数据验证核心功能
- 测试涵盖了用户、分类、商品、购物车、订单的完整流程