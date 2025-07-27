# Claude Assistant 项目说明

## 项目概述
这是一个使用 FastAPI 开发的电商 API 系统，提供用户管理、商品管理、购物车、订单、评论等功能。

## 部署方式
**重要：本项目使用 Docker 容器化部署，所有服务都运行在容器中。**

### 容器信息
- **API 容器**: `ecommerce_api` - 运行在端口 9099
- **MySQL 容器**: `ecommerce_mysql` - 运行在端口 3306
- **Redis 容器**: `ecommerce_redis` - 运行在端口 6380

### 常用容器操作
```bash
# 查看容器状态
docker ps

# 重启 API 容器（应用代码修改后需要重启）
docker restart ecommerce_api

# 查看容器日志
docker logs ecommerce_api

# 进入容器执行命令
docker exec -it ecommerce_api bash
```

## 测试要求
- 所有测试必须 100% 通过，不能有任何跳过的测试
- 测试文件位于 `/opt/demo_api/tests/` 目录
- 运行测试：`python3 -m pytest tests/ -v`

## API 认证方式
- 使用 HTTP Basic Authentication
- 不需要单独的登录接口，直接在请求头中包含 Base64 编码的用户名密码
- 格式：`Authorization: Basic <base64(username:password)>`

## 已知问题和解决方案
1. **500 错误通常表示业务代码健壮性不够**
   - 需要修复实际的 API 实现，而不是跳过测试
   - 常见原因：响应模型不匹配、序列化问题、数据库关系加载问题

2. **代码修改后需要重启容器**
   - API 代码修改后必须执行 `docker restart ecommerce_api`
   - 容器内的代码通过 volume 映射，修改会自动同步

## 开发注意事项
1. 修改代码后一定要重启 API 容器
2. 测试失败时查看具体的错误信息，不要使用 pytest.skip
3. API 响应格式已经标准化，注意处理包装的响应格式