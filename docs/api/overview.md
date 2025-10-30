# API 概览

## 项目简介

E-commerce API 是一个现代化的电商后端API系统，基于 FastAPI 框架构建，使用 MySQL 数据库存储，提供完整的电商功能。

## 核心特性

- ✅ **现代化架构**: FastAPI + MySQL + SQLAlchemy 2.0
- ✅ **安全认证**: JWT Bearer Token 认证机制
- ✅ **高级搜索**: 支持复杂过滤和POST搜索
- ✅ **容器化部署**: Docker Compose 一键部署
- ✅ **完整功能**: 涵盖用户、商品、购物车、订单等核心业务
- ✅ **权限控制**: 基于角色的访问控制 (RBAC)

## API 版本信息

- **当前版本**: v1.0.0
- **API 基础路径**: `/api/v1`
- **服务端口**: 9099
- **文档地址**: `http://localhost:9099/docs`
- **健康检查**: `http://localhost:9099/health`

## 认证机制

API 使用 JWT (JSON Web Token) 进行认证。所有需要认证的请求都需要在请求头中包含有效的 Bearer Token：

```
Authorization: Bearer <your_jwt_token>
```

### 预置账户

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| admin | admin123 | admin | 管理员账户 |
| demo | demo123 | user | 普通用户账户 |

## 统一响应格式

所有API端点都遵循统一的JSON响应格式：

### 成功响应

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": {
    // 实际返回的数据
  },
  "timestamp": "2025-10-30T10:30:00.000000",
  "request_id": "abc12345"
}
```

### 错误响应

```json
{
  "success": false,
  "code": 400,
  "message": "操作失败",
  "timestamp": "2025-10-30T10:30:00.000000",
  "request_id": "abc12345"
}
```

### 分页响应

```json
{
  "success": true,
  "code": 200,
  "message": "获取列表成功",
  "data": {
    "items": [...],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5,
    "has_next": true,
    "has_prev": false
  },
  "timestamp": "2025-10-30T10:30:00.000000"
}
```

## API 端点概览

### 🔐 认证接口 (`/api/v1/auth`)
- `POST /register` - 用户注册
- `POST /login` - 用户登录
- `DELETE /session` - 用户登出 (需要认证)

### 👤 用户管理 (`/api/v1/users`)
- `GET /me` - 获取当前用户信息
- `PUT /me` - 更新用户信息

### 📂 分类管理 (`/api/v1/categories`)
- `GET /` - 获取分类列表
- `POST /` - 创建分类 (管理员权限)
- `GET /{id}` - 获取分类详情

### 📦 商品管理 (`/api/v1/products`)
- `POST /search` - 高级产品搜索 ⭐ **新增**
- `POST /quick-search` - 快速产品搜索 ⭐ **新增**
- `POST /` - 创建产品 (管理员权限)
- `GET /{id}` - 获取产品详情

### 🛒 购物车 (`/api/v1/cart`)
- `GET /` - 获取购物车
- `POST /items` - 添加商品到购物车
- `POST /add` - 添加商品到购物车 (兼容路由)
- `PUT /items/{product_id}` - 更新购物车商品数量
- `DELETE /items/{product_id}` - 从购物车移除商品
- `DELETE /remove/{product_id}` - 从购物车移除商品 (兼容路由)

### 📋 订单管理 (`/api/v1/orders`)
- `POST /search` - 订单搜索 ⭐ **新增**
- `POST /admin/search` - 管理员高级订单搜索 ⭐ **新增**
- `POST /` - 创建订单
- `POST /checkout` - 结账购物车 (兼容路由)
- `GET /{order_id}` - 获取订单详情

### 🔧 系统端点 (非 API v1)
- `GET /health` - 健康检查端点
- `GET /` - 根端点，显示API信息
- `GET /test-error` - 测试错误端点 (仅开发环境)
- `GET /debug/info` - 调试信息端点 (仅开发环境)

## ⭐ 新增 POST搜索端点

为了提供更好的搜索体验和安全性，我们新增了POST搜索端点，替代了原有的GET搜索端点。

### 优势

- ✅ **无URL长度限制**: 支持长搜索词和复杂过滤
- ✅ **更好的字符支持**: 处理特殊字符和国际文本
- ✅ **增强的安全性**: 敏感数据不在URL中暴露
- ✅ **结构化请求**: 使用JSON请求体，更清晰的参数结构

### 主要搜索端点

| 端点 | 用途 | 推荐场景 |
|------|------|----------|
| `POST /api/v1/products/search` | 高级产品搜索 | 复杂过滤、长搜索词 |
| `POST /api/v1/products/quick-search` | 快速产品搜索 | 简单搜索框、自动完成 |
| `POST /api/v1/orders/search` | 订单搜索 | 用户订单管理 |
| `POST /api/v1/orders/admin/search` | 管理员订单搜索 | 业务分析、报表 |

## 状态码说明

| 状态码 | 说明 | 常见场景 |
|--------|------|----------|
| 200 | OK | 请求成功 |
| 201 | Created | 资源创建成功 |
| 400 | Bad Request | 请求参数错误 |
| 401 | Unauthorized | 未认证或Token无效 |
| 403 | Forbidden | 权限不足 |
| 404 | Not Found | 资源不存在 |
| 422 | Unprocessable Entity | 请求参数验证失败 |
| 500 | Internal Server Error | 服务器内部错误 |

## 错误处理最佳实践

1. **检查响应格式**: 总先检查 `success` 字段
2. **处理认证错误**: 401状态码时重新登录
3. **权限检查**: 403状态码时确认用户角色
4. **参数验证**: 422状态码时检查请求体格式
5. **资源检查**: 404状态码时确认资源是否存在

## 开发建议

### 请求示例

```javascript
// 高级产品搜索
const productSearch = {
  search: "smartphone",
  category_id: 1,
  min_price: 100,
  max_price: 2000,
  in_stock: true,
  sort_by: "price",
  sort_order: "asc",
  skip: 0,
  limit: 20
};

fetch('/api/v1/products/search', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify(productSearch)
});
```

### 错误处理示例

```javascript
const handleResponse = async (response) => {
  const data = await response.json();

  if (!data.success) {
    switch (data.code) {
      case 401:
        // 重新登录
        redirectToLogin();
        break;
      case 403:
        // 显示权限不足错误
        showPermissionError();
        break;
      case 404:
        // 显示资源不存在错误
        showNotFoundError();
        break;
      default:
        // 显示通用错误
        showGenericError(data.message);
    }
  }

  return data.data;
};
```

## 更多资源

- **Swagger UI**: `http://localhost:9099/docs` - 交互式API文档
- **ReDoc**: `http://localhost:9099/redoc` - 优雅的API文档
- **部署指南**: 参考 `docs/deployment.md`
- **架构设计**: 参考 `docs/architecture/system-design.md`

---

**文档版本**: v2.0.0
**最后更新**: 2025-10-30
**文档状态**: 最新版本