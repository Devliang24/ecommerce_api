# 测试说明

## 概述

本项目包含一个综合测试文件 `test_api.py`，涵盖了E-commerce API的所有主要功能。

## 测试内容

- ✅ 健康检查
- ✅ API文档访问
- ✅ 用户注册和登录
- ✅ 管理员权限验证
- ✅ 商品分类管理
- ✅ 商品管理
- ✅ 商品搜索
- ✅ 购物车操作
- ✅ 订单创建和查询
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

所有测试通过表示API功能正常，可以进行部署和使用。

## 注意事项

- 测试使用内置的测试数据
- 每次重启API服务时数据会重置
- 测试会自动创建测试用户和数据