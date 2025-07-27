# API 测试套件

这是一个完整的API测试套件，按模块分类测试所有API端点。

## 📁 文件结构

```
tests/
├── README.md                  # 说明文档
├── run_all_tests.py          # 运行所有测试的主脚本
├── test_base.py              # 测试基础配置和工具类
├── test_auth.py              # 认证模块测试
├── test_users.py             # 用户管理测试
├── test_categories.py        # 分类管理测试
├── test_products.py          # 产品管理测试
├── test_cart.py              # 购物车测试
├── test_orders.py            # 订单管理测试
├── test_reviews.py           # 评论系统测试
└── test_health.py            # 健康检查测试
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install pytest requests
```

### 2. 启动API服务

确保API服务运行在 `http://localhost:9099`

### 3. 运行所有测试

```bash
python run_all_tests.py
```

### 4. 运行单个模块测试

```bash
# 运行认证测试
python test_auth.py

# 或使用pytest
pytest test_auth.py -v
```

## 📋 测试模块说明

### test_base.py - 测试基础配置
- `APITestBase`: 测试基类，提供共享功能
- `SharedTestData`: 共享测试数据管理
- 工具方法：生成测试数据、断言响应、创建测试用户等

### test_health.py - 健康检查测试 (15个测试)
- 基本健康检查
- 响应时间测试
- 并发请求测试
- API文档可访问性测试

### test_auth.py - 认证模块测试 (12个测试)
- 用户注册（成功/失败场景）
- 输入验证（邮箱格式、密码长度等）
- 重复注册检测
- 特殊字符和中文支持

### test_users.py - 用户管理测试 (20个测试)
- 获取/更新当前用户信息
- 管理员用户管理功能
- 用户角色管理
- 用户激活/停用
- 权限控制测试

### test_categories.py - 分类管理测试 (20个测试)
- 分类CRUD操作
- 权限控制（管理员/普通用户）
- 输入验证
- 重复名称检测
- 中文名称支持

### test_products.py - 产品管理测试 (24个测试)
- 产品CRUD操作
- 产品搜索和过滤
- 库存管理
- 分类关联
- 低库存报警
- 价格和库存验证

### test_cart.py - 购物车测试 (20个测试)
- 添加/移除/更新购物车商品
- 购物车验证
- 库存检查
- 用户隔离
- 购物车统计

### test_orders.py - 订单管理测试 (24个测试)
- 订单创建（结账流程）
- 订单状态管理
- 订单查询和过滤
- 订单取消
- 统计信息
- 权限控制

### test_reviews.py - 评论系统测试 (27个测试)
- 评论CRUD操作
- 评分验证
- 重复评论检测
- 评论统计
- 权限控制
- 评论搜索

## 🔧 配置说明

### API 基础URL
默认: `http://localhost:9099`

如需修改，请编辑 `test_base.py` 中的 `BASE_URL` 变量。

### 认证方式
测试使用HTTP Basic Auth，自动创建测试用户。

## 📊 测试报告

### 生成HTML报告
```bash
pip install pytest-html
pytest --html=report.html
```

### 生成覆盖率报告
```bash
pip install pytest-cov
pytest --cov=app --cov-report=html
```

## 🐛 常见问题

### 1. API服务未启动
```
ConnectionError: Connection refused
```
**解决**: 确保API服务运行在正确端口

### 2. 认证失败
```
401 Unauthorized
```
**解决**: 检查认证方式和用户创建逻辑

### 3. 测试数据冲突
```
400 Bad Request: 用户名已存在
```
**解决**: 测试使用随机生成的数据，一般不会冲突

### 4. 数据库连接问题
**解决**: 确保数据库服务正常运行

## 📈 测试最佳实践

1. **独立性**: 每个测试都是独立的，可以单独运行
2. **数据隔离**: 使用随机生成的测试数据避免冲突
3. **清理**: 某些测试会创建临时数据，通常在测试结束后清理
4. **幂等性**: 测试可以重复运行而不影响结果

## 🔄 CI/CD 集成

在CI/CD管道中运行测试：

```yaml
# GitHub Actions 示例
- name: Run API Tests
  run: |
    cd tests
    python run_all_tests.py
```

## 📝 扩展测试

### 添加新的测试模块
1. 创建 `test_<module>.py` 文件
2. 继承 `APITestBase` 类
3. 在 `run_all_tests.py` 中添加模块配置

### 添加新的测试用例
1. 方法名以 `test_` 开头
2. 使用序号确保执行顺序 (`test_01_`, `test_02_`, ...)
3. 添加详细的文档字符串

## 🎯 测试覆盖范围

- ✅ 所有API端点
- ✅ 成功和失败场景
- ✅ 输入验证
- ✅ 权限控制
- ✅ 错误处理
- ✅ 边界条件
- ✅ 并发场景

总计: **182个测试用例**，覆盖所有主要功能。