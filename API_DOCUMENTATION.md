# E-commerce API 接口文档

## 目录
- [项目概述](#项目概述)
- [认证机制](#认证机制)
- [统一响应格式](#统一响应格式)
- [认证接口](#认证接口)
- [用户接口](#用户接口)
- [分类接口](#分类接口)
- [产品接口](#产品接口)
- [购物车接口](#购物车接口)
- [订单接口](#订单接口)
- [数据模型](#数据模型)
- [错误码说明](#错误码说明)
- [完整测试示例](#完整测试示例)

---

## 项目概述

### 简介
这是一个轻量级电商 API 系统，基于 FastAPI 构建，使用 SQLite + SQLAlchemy 实现快速部署和测试，无需依赖外部数据库（如 MySQL 或 Redis）。

### 核心特性
- ✅ **17 个核心电商 API 端点** - 涵盖用户、产品、购物车、订单等完整电商流程
- ✅ **JWT 认证机制** - 基于 JWT Token 的安全认证系统
- ✅ **HTTP Basic Auth** - OpenAPI 文档支持用户名密码认证
- ✅ **内置SQLite存储** - 使用 SQLite 持久化数据，无需外部依赖
- ✅ **预加载测试数据** - 内置管理员和演示账户，开箱即用
- ✅ **Docker 容器化** - 支持一键部署
- ✅ **统一响应格式** - 所有接口遵循统一的 JSON 响应规范

### 技术栈
- **Web 框架**: FastAPI 0.115.5
- **Python 版本**: 3.9+
- **认证方式**: JWT Token
- **数据存储**: SQLite（通过 SQLAlchemy 异步引擎）
- **容器化**: Docker + Docker Compose

### 基础信息
- **Base URL**: `http://localhost:9099`
- **API Version**: `v1`
- **API Prefix**: `/api/v1`
- **Swagger 文档**: `http://localhost:9099/docs`
- **ReDoc 文档**: `http://localhost:9099/redoc`
- **Health Check**: `http://localhost:9099/health`

### 快速开始

#### 本地开发
```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 复制环境配置
cp .env.example .env

# 3. 启动开发服务器
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

#### Docker 部署
```bash
# 快速部署（推荐）
./deploy.sh

# 手动部署
docker compose build
docker compose up -d
docker compose logs -f
```

#### 访问 API 文档
启动服务后，访问 `http://localhost:9099/docs` 即可查看交互式 API 文档。

---

## 认证机制

### JWT Token 认证

本系统使用 JWT (JSON Web Token) 进行用户认证。认证流程如下：

#### 认证流程
1. **登录获取 Token**: 调用 `POST /api/v1/auth/login` 接口，使用用户名和密码登录
2. **获取 Access Token**: 登录成功后会返回 `access_token`
3. **使用 Token**: 在后续需要认证的请求中，在请求头中添加 Token

#### Token 使用方式

**HTTP Header 格式**:
```
Authorization: Bearer {your_access_token}
```

**示例**:
```bash
curl -X GET "http://localhost:9099/api/v1/users/me" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

#### Token 有效期
- **默认有效期**: 720 分钟（12 小时）
- **配置项**: `ACCESS_TOKEN_EXPIRE_MINUTES` in `.env`

#### 预置测试账户

系统预置了以下测试账户，可直接使用：

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| admin | admin123 | admin | 管理员账户，拥有所有权限 |
| demo | demo123 | user | 普通用户账户，用于测试 |

#### OpenAPI 文档认证

在 Swagger UI (`/docs`) 中使用 HTTP Basic Auth 认证：
1. 点击右上角的 **Authorize** 按钮
2. 输入用户名和密码（例如 `admin` / `admin123`）
3. 点击 **Authorize** 完成认证

---

## 统一响应格式

所有 API 端点遵循统一的 JSON 响应格式，确保客户端可以统一处理响应数据。

### 成功响应

**格式**:
```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": {
    // 实际返回的数据
  },
  "timestamp": "2025-10-16T10:30:00.000000",
  "request_id": "abc12345"
}
```

**字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| success | boolean | 操作是否成功，成功为 true |
| code | integer | HTTP 状态码 |
| message | string | 操作结果的描述信息 |
| data | object/array | 实际返回的数据内容 |
| timestamp | string | 响应时间戳（ISO 8601 格式）|
| request_id | string | 请求唯一标识符 |

### 失败响应

**格式**:
```json
{
  "success": false,
  "code": 400,
  "message": "请求参数错误",
  "timestamp": "2025-10-16T10:30:00.000000",
  "request_id": "abc12345",
  "path": "/api/v1/cart/items",
  "details": [
    {
      "field": "quantity",
      "message": "数量必须为正数"
    }
  ]
}
```

**字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| success | boolean | 固定为 false |
| code | integer | HTTP 错误状态码 |
| message | string | 错误描述信息 |
| timestamp | string | 响应时间戳 |
| request_id | string | 请求唯一标识符 |
| path | string | 请求路径（可选）|
| details | array | 详细错误信息（可选）|

### 分页响应

**格式**:
```json
{
  "success": true,
  "code": 200,
  "message": "获取列表成功",
  "data": {
    "items": [
      // 数据项数组
    ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**分页参数说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| items | array | 当前页的数据项 |
| total | integer | 总记录数 |
| page | integer | 当前页码（从 1 开始）|
| page_size | integer | 每页记录数 |
| total_pages | integer | 总页数 |

---

## 认证接口

### 1.1 用户注册

**端点**: `POST /api/v1/auth/register`
**权限**: 公开（无需认证）
**描述**: 注册新用户账户

#### 请求体

```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123",
  "full_name": "New User",
  "shipping_address": "123 Main St, City, State 12345"
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ✅ | 唯一用户名，3-50 字符 |
| email | string | ✅ | 唯一邮箱地址，必须符合邮箱格式 |
| password | string | ✅ | 密码，6-100 字符 |
| full_name | string | ❌ | 用户全名 |
| shipping_address | string | ❌ | 配送地址 |
| role | string | ❌ | 用户角色（默认为 "user"）|

#### 成功响应 (201)

```json
{
  "success": true,
  "code": 201,
  "message": "用户注册成功",
  "data": {
    "id": 3,
    "username": "newuser",
    "email": "newuser@example.com",
    "full_name": "New User",
    "shipping_address": "123 Main St, City, State 12345",
    "role": "user",
    "is_active": true,
    "created_at": "2025-10-16T10:30:00.000000",
    "updated_at": "2025-10-16T10:30:00.000000"
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**用户名已存在 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "用户名已存在",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**邮箱已被注册 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "邮箱已被注册",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
curl -X POST "http://localhost:9099/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "password": "password123",
    "full_name": "New User"
  }'
```

---

### 1.2 用户登录

**端点**: `POST /api/v1/auth/login`
**权限**: 公开（无需认证）
**描述**: 使用用户名和密码登录，获取 JWT Access Token

#### 请求体

```json
{
  "username": "admin",
  "password": "admin123"
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ✅ | 用户名 |
| password | string | ✅ | 密码 |

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwidXNlcm5hbWUiOiJhZG1pbiIsInJvbGUiOiJhZG1pbiIsImV4cCI6MTc1OTQwNTA4MX0.Jhg474jiKHecAKkk4GglMioUxi2Qf52K4wRKhSTJTXQ",
    "token_type": "bearer",
    "expires_in": 43200,
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "full_name": "Administrator",
      "role": "admin",
      "is_active": true,
      "created_at": "2025-10-16T10:00:00.000000"
    }
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**用户名或密码错误 (401)**:
```json
{
  "success": false,
  "code": 401,
  "message": "用户名或密码错误",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**账户已被禁用 (401)**:
```json
{
  "success": false,
  "code": 401,
  "message": "账户已被禁用",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
curl -X POST "http://localhost:9099/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

#### Python 示例

```python
import requests

url = "http://localhost:9099/api/v1/auth/login"
data = {
    "username": "admin",
    "password": "admin123"
}

response = requests.post(url, json=data)
result = response.json()

if result["success"]:
    token = result["data"]["access_token"]
    print(f"登录成功! Token: {token}")
else:
    print(f"登录失败: {result['message']}")
```

---

### 1.3 用户登出

**端点**: `DELETE /api/v1/auth/session`
**权限**: 公开（无需认证）
**描述**: 用户登出（JWT Token 无需服务端状态，客户端清除保存的 Token 即可）

#### 请求参数
无

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "登出成功",
  "data": {
    "instruction": "客户端请清除保存的JWT Token"
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
curl -X DELETE "http://localhost:9099/api/v1/auth/session"
```

#### 注意事项
- JWT Token 是无状态的，服务端不存储 Token 信息
- 客户端应该在收到登出响应后，立即清除本地存储的 Token
- 如需实现 Token 黑名单机制，可以将 Token 加入 Redis 黑名单（当前版本未实现）

---

## 用户接口

### 2.1 获取当前用户信息

**端点**: `GET /api/v1/users/me`
**权限**: 需要认证（用户/管理员）
**描述**: 获取当前登录用户的详细信息

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 请求参数
无

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取用户信息成功",
  "data": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "full_name": "Administrator",
    "shipping_address": null,
    "role": "admin",
    "is_active": true,
    "created_at": "2025-10-16T10:00:00.000000",
    "updated_at": "2025-10-16T10:00:00.000000"
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**未提供 Token (401)**:
```json
{
  "success": false,
  "code": 401,
  "message": "Not authenticated",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**Token 无效或过期 (401)**:
```json
{
  "success": false,
  "code": 401,
  "message": "Could not validate credentials",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X GET "http://localhost:9099/api/v1/users/me" \
  -H "Authorization: Bearer $TOKEN"
```

---

### 2.2 更新当前用户信息

**端点**: `PUT /api/v1/users/me`
**权限**: 需要认证（用户/管理员）
**描述**: 更新当前登录用户的信息

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 请求体

```json
{
  "username": "newusername",
  "email": "newemail@example.com",
  "full_name": "Updated Name",
  "shipping_address": "456 New St, City, State 67890"
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | ❌ | 新用户名（必须唯一）|
| email | string | ❌ | 新邮箱（必须唯一）|
| full_name | string | ❌ | 新全名 |
| shipping_address | string | ❌ | 新配送地址 |

**注意**: 所有字段都是可选的，只需提供需要更新的字段即可。

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "用户信息更新成功",
  "data": {
    "id": 2,
    "username": "newusername",
    "email": "newemail@example.com",
    "full_name": "Updated Name",
    "shipping_address": "456 New St, City, State 67890",
    "role": "user",
    "is_active": true,
    "created_at": "2025-10-16T10:00:00.000000",
    "updated_at": "2025-10-16T10:35:00.000000"
  },
  "timestamp": "2025-10-16T10:35:00.000000"
}
```

#### 错误响应

**没有可更新的字段 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "没有可更新的字段",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**用户名已存在 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "用户名已存在",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**邮箱已被注册 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "邮箱已被注册",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X PUT "http://localhost:9099/api/v1/users/me" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Updated Name",
    "shipping_address": "456 New St"
  }'
```

---

## 分类接口

### 3.1 创建分类

**端点**: `POST /api/v1/categories/`
**权限**: 需要认证（仅管理员）
**描述**: 创建新的产品分类

#### 请求头

```
Authorization: Bearer {admin_jwt_token}
```

#### 请求体

```json
{
  "name": "Books",
  "description": "Books and publications"
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | ✅ | 分类名称（必须唯一）|
| description | string | ❌ | 分类描述 |

#### 成功响应 (201)

```json
{
  "success": true,
  "code": 201,
  "message": "分类创建成功",
  "data": {
    "id": 4,
    "name": "Books",
    "description": "Books and publications",
    "created_at": "2025-10-16T10:30:00.000000",
    "updated_at": "2025-10-16T10:30:00.000000"
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**权限不足 (403)**:
```json
{
  "success": false,
  "code": 403,
  "message": "Not enough permissions",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**分类名已存在 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "Category name already exists",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="admin_jwt_token_here"

curl -X POST "http://localhost:9099/api/v1/categories/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Books",
    "description": "Books and publications"
  }'
```

---

### 3.2 获取所有分类

**端点**: `GET /api/v1/categories/`
**权限**: 公开（无需认证）
**描述**: 获取所有产品分类列表

#### 请求参数
无

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取分类列表成功",
  "data": [
    {
      "id": 1,
      "name": "Electronics",
      "description": "Electronic devices and accessories",
      "created_at": "2025-10-16T10:00:00.000000",
      "updated_at": "2025-10-16T10:00:00.000000"
    },
    {
      "id": 2,
      "name": "Clothing",
      "description": "Apparel and fashion items",
      "created_at": "2025-10-16T10:00:00.000000",
      "updated_at": "2025-10-16T10:00:00.000000"
    },
    {
      "id": 3,
      "name": "Home & Garden",
      "description": "Home improvement and gardening products",
      "created_at": "2025-10-16T10:00:00.000000",
      "updated_at": "2025-10-16T10:00:00.000000"
    }
  ],
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
curl -X GET "http://localhost:9099/api/v1/categories/"
```

---

### 3.3 获取分类详情

**端点**: `GET /api/v1/categories/{category_id}`
**权限**: 公开（无需认证）
**描述**: 根据 ID 获取指定分类的详细信息

#### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category_id | integer | ✅ | 分类 ID |

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取分类详情成功",
  "data": {
    "id": 1,
    "name": "Electronics",
    "description": "Electronic devices and accessories",
    "created_at": "2025-10-16T10:00:00.000000",
    "updated_at": "2025-10-16T10:00:00.000000"
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**分类不存在 (404)**:
```json
{
  "success": false,
  "code": 404,
  "message": "Category not found",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
curl -X GET "http://localhost:9099/api/v1/categories/1"
```

---

## 产品接口

### 4.1 创建产品

**端点**: `POST /api/v1/products/`
**权限**: 需要认证（仅管理员）
**描述**: 创建新产品

#### 请求头

```
Authorization: Bearer {admin_jwt_token}
```

#### 请求体

```json
{
  "name": "iPhone 15 Pro",
  "description": "Latest Apple smartphone with A17 Pro chip",
  "price": 999.99,
  "stock": 100,
  "category_id": 1
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | ✅ | 产品名称 |
| description | string | ❌ | 产品描述 |
| price | float | ✅ | 产品价格（必须大于 0）|
| stock | integer | ✅ | 库存数量（不能为负数）|
| category_id | integer | ✅ | 所属分类 ID |

#### 成功响应 (201)

```json
{
  "success": true,
  "code": 201,
  "message": "产品创建成功",
  "data": {
    "id": 11,
    "name": "iPhone 15 Pro",
    "description": "Latest Apple smartphone with A17 Pro chip",
    "price": 999.99,
    "stock": 100,
    "category_id": 1,
    "is_active": true,
    "created_at": "2025-10-16T10:30:00.000000",
    "updated_at": "2025-10-16T10:30:00.000000",
    "category": {
      "id": 1,
      "name": "Electronics",
      "description": "Electronic devices and accessories",
      "created_at": "2025-10-16T10:00:00.000000",
      "updated_at": "2025-10-16T10:00:00.000000"
    }
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**权限不足 (403)**:
```json
{
  "success": false,
  "code": 403,
  "message": "Not enough permissions",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**价格无效 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "Price must be positive",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**分类不存在 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "Category not found",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="admin_jwt_token_here"

curl -X POST "http://localhost:9099/api/v1/products/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "iPhone 15 Pro",
    "description": "Latest Apple smartphone",
    "price": 999.99,
    "stock": 100,
    "category_id": 1
  }'
```

---

### 4.2 获取产品列表

**端点**: `GET /api/v1/products/`
**权限**: 公开（无需认证）
**描述**: 获取产品列表，支持高级过滤、搜索、排序和分页

#### 查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| skip | integer | 0 | 跳过的记录数（用于分页）|
| limit | integer | 20 | 每页记录数（最大 100）|
| category_id | integer | - | 按分类 ID 过滤 |
| min_price | float | - | 最低价格过滤 |
| max_price | float | - | 最高价格过滤 |
| in_stock | boolean | - | 是否只显示有库存商品 |
| search | string | - | 搜索关键词（在名称和描述中搜索）|
| sort_by | string | created_at | 排序字段（name, price, created_at, stock）|
| sort_order | string | desc | 排序方向（asc 或 desc）|

#### 请求示例

```
GET /api/v1/products/?skip=0&limit=10&category_id=1&min_price=100&max_price=2000&in_stock=true&search=laptop&sort_by=price&sort_order=asc
```

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取产品列表成功",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "Laptop",
        "description": "High performance laptop for professionals",
        "price": 999.99,
        "stock": 50,
        "category_id": 1,
        "is_active": true,
        "created_at": "2025-10-16T10:00:00.000000",
        "updated_at": "2025-10-16T10:00:00.000000",
        "category": {
          "id": 1,
          "name": "Electronics",
          "description": "Electronic devices and accessories"
        }
      },
      {
        "id": 2,
        "name": "Gaming Laptop",
        "description": "High-end gaming laptop with RTX 4090",
        "price": 1899.99,
        "stock": 25,
        "category_id": 1,
        "is_active": true,
        "created_at": "2025-10-16T10:00:00.000000",
        "updated_at": "2025-10-16T10:00:00.000000",
        "category": {
          "id": 1,
          "name": "Electronics",
          "description": "Electronic devices and accessories"
        }
      }
    ],
    "total": 2,
    "page": 1,
    "page_size": 10,
    "total_pages": 1
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**价格范围无效 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "min_price cannot be greater than max_price",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
# 基本查询
curl -X GET "http://localhost:9099/api/v1/products/"

# 高级过滤
curl -X GET "http://localhost:9099/api/v1/products/?category_id=1&min_price=100&max_price=2000&in_stock=true&sort_by=price&sort_order=asc"

# 搜索产品
curl -X GET "http://localhost:9099/api/v1/products/?search=laptop&limit=10"
```

---

### 4.3 获取产品详情

**端点**: `GET /api/v1/products/{product_id}`
**权限**: 公开（无需认证）
**描述**: 根据 ID 获取指定产品的详细信息（包含分类信息）

#### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | integer | ✅ | 产品 ID |

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取产品详情成功",
  "data": {
    "id": 1,
    "name": "Laptop",
    "description": "High performance laptop for professionals",
    "price": 999.99,
    "stock": 50,
    "category_id": 1,
    "is_active": true,
    "created_at": "2025-10-16T10:00:00.000000",
    "updated_at": "2025-10-16T10:00:00.000000",
    "category": {
      "id": 1,
      "name": "Electronics",
      "description": "Electronic devices and accessories",
      "created_at": "2025-10-16T10:00:00.000000",
      "updated_at": "2025-10-16T10:00:00.000000"
    }
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**产品不存在 (404)**:
```json
{
  "success": false,
  "code": 404,
  "message": "Product not found",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**产品已下架 (404)**:
```json
{
  "success": false,
  "code": 404,
  "message": "Product not available",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
curl -X GET "http://localhost:9099/api/v1/products/1"
```

---

### 4.4 搜索产品

**端点**: `GET /api/v1/products/search`
**权限**: 公开（无需认证）
**描述**: 在产品名称和描述中搜索关键词

#### 查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| q | string | "" | 搜索关键词 |
| skip | integer | 0 | 跳过的记录数 |
| limit | integer | 20 | 每页记录数（最大 100）|

#### 请求示例

```
GET /api/v1/products/search?q=laptop&skip=0&limit=10
```

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "搜索产品成功",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "Laptop",
        "description": "High performance laptop for professionals",
        "price": 999.99,
        "stock": 50,
        "category_id": 1,
        "is_active": true,
        "category": {
          "id": 1,
          "name": "Electronics"
        }
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 10,
    "total_pages": 1
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
curl -X GET "http://localhost:9099/api/v1/products/search?q=laptop"
```

---

## 购物车接口

### 5.1 获取购物车

**端点**: `GET /api/v1/cart/`
**权限**: 需要认证（用户/管理员）
**描述**: 获取当前用户的购物车，包含所有商品及计算后的总价

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 请求参数
无

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取购物车成功",
  "data": {
    "owner_id": 2,
    "items": [
      {
        "product_id": 1,
        "quantity": 2,
        "subtotal": 1999.98,
        "product": {
          "id": 1,
          "name": "Laptop",
          "description": "High performance laptop",
          "price": 999.99,
          "stock": 50,
          "category_id": 1,
          "is_active": true,
          "category": {
            "id": 1,
            "name": "Electronics"
          }
        }
      },
      {
        "product_id": 3,
        "quantity": 1,
        "subtotal": 149.99,
        "product": {
          "id": 3,
          "name": "Wireless Mouse",
          "description": "Ergonomic wireless mouse",
          "price": 149.99,
          "stock": 200,
          "category_id": 1,
          "is_active": true
        }
      }
    ],
    "total_price": 2149.97,
    "total_items": 3
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 空购物车响应

```json
{
  "success": true,
  "code": 200,
  "message": "获取购物车成功",
  "data": {
    "owner_id": 2,
    "items": [],
    "total_price": 0.0,
    "total_items": 0
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X GET "http://localhost:9099/api/v1/cart/" \
  -H "Authorization: Bearer $TOKEN"
```

---

### 5.2 添加商品到购物车

**端点**: `POST /api/v1/cart/items`
**权限**: 需要认证（用户/管理员）
**描述**: 添加商品到购物车，如果商品已存在则增加数量

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 请求体

```json
{
  "product_id": 1,
  "quantity": 2
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | integer | ✅ | 产品 ID |
| quantity | integer | ✅ | 添加数量（必须大于 0）|

#### 成功响应 (201)

```json
{
  "success": true,
  "code": 201,
  "message": "添加商品到购物车成功",
  "data": {
    "owner_id": 2,
    "items": [
      {
        "product_id": 1,
        "quantity": 2,
        "subtotal": 1999.98,
        "product": {
          "id": 1,
          "name": "Laptop",
          "price": 999.99,
          "stock": 50
        }
      }
    ],
    "total_price": 1999.98,
    "total_items": 2
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**商品不存在 (404)**:
```json
{
  "success": false,
  "code": 404,
  "message": "商品不存在",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**商品已下架 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "商品已下架",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**库存不足 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "只能再添加 5 件商品",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**数量无效 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "数量必须为正数",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X POST "http://localhost:9099/api/v1/cart/items" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

---

### 5.3 添加商品到购物车（兼容路由）

**端点**: `POST /api/v1/cart/add`
**权限**: 需要认证（用户/管理员）
**描述**: 添加商品到购物车（兼容旧版 API）

此端点与 `POST /api/v1/cart/items` 功能完全相同，为向后兼容性保留。

#### 请求体和响应格式
与 `POST /api/v1/cart/items` 完全相同

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X POST "http://localhost:9099/api/v1/cart/add" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

---

### 5.4 更新购物车商品数量

**端点**: `PUT /api/v1/cart/items/{product_id}`
**权限**: 需要认证（用户/管理员）
**描述**: 更新购物车中指定商品的数量（设置为 0 则移除商品）

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | integer | ✅ | 产品 ID |

#### 请求体

```json
{
  "quantity": 3
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| quantity | integer | ✅ | 新数量（0 表示移除商品，不能为负数）|

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "更新购物车成功",
  "data": {
    "owner_id": 2,
    "items": [
      {
        "product_id": 1,
        "quantity": 3,
        "subtotal": 2999.97,
        "product": {
          "id": 1,
          "name": "Laptop",
          "price": 999.99,
          "stock": 50
        }
      }
    ],
    "total_price": 2999.97,
    "total_items": 3
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**购物车中没有该商品 (404)**:
```json
{
  "success": false,
  "code": 404,
  "message": "购物车中没有该商品",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**库存不足 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "库存仅剩 10 件",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**数量无效 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "数量不能为负数",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

# 更新数量
curl -X PUT "http://localhost:9099/api/v1/cart/items/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"quantity": 3}'

# 移除商品（设置数量为 0）
curl -X PUT "http://localhost:9099/api/v1/cart/items/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"quantity": 0}'
```

---

### 5.5 从购物车移除商品

**端点**: `DELETE /api/v1/cart/items/{product_id}`
**权限**: 需要认证（用户/管理员）
**描述**: 从购物车中完全移除指定商品

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | integer | ✅ | 产品 ID |

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "从购物车移除商品成功",
  "data": {
    "owner_id": 2,
    "items": [],
    "total_price": 0.0,
    "total_items": 0
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**购物车中没有该商品 (404)**:
```json
{
  "success": false,
  "code": 404,
  "message": "购物车中没有该商品",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X DELETE "http://localhost:9099/api/v1/cart/items/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

### 5.6 从购物车移除商品（兼容路由）

**端点**: `DELETE /api/v1/cart/remove/{product_id}`
**权限**: 需要认证（用户/管理员）
**描述**: 从购物车中移除商品（兼容旧版 API）

此端点与 `DELETE /api/v1/cart/items/{product_id}` 功能完全相同，为向后兼容性保留。

#### 请求和响应格式
与 `DELETE /api/v1/cart/items/{product_id}` 完全相同

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X DELETE "http://localhost:9099/api/v1/cart/remove/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 订单接口

### 6.1 创建订单（结账）

**端点**: `POST /api/v1/orders/`
**权限**: 需要认证（用户/管理员）
**描述**: 从购物车创建订单，完成结账流程

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 请求体

```json
{
  "shipping_address": "123 Main St, City, State 12345"
}
```

#### 参数说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| shipping_address | string | ✅ | 配送地址（不能为空）|

#### 业务流程
1. 验证购物车不为空
2. 检查所有商品的库存可用性
3. 创建订单和订单项
4. 扣减产品库存
5. 清空购物车

#### 成功响应 (201)

```json
{
  "success": true,
  "code": 201,
  "message": "订单创建成功",
  "data": {
    "order_id": 1,
    "total_price": 2149.97,
    "warnings": []
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**购物车为空 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "购物车为空，无法创建订单",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**库存不足 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "部分商品库存不足",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**配送地址为空 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "Shipping address is required",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X POST "http://localhost:9099/api/v1/orders/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "123 Main St, City, State 12345"
  }'
```

---

### 6.2 创建订单（兼容路由）

**端点**: `POST /api/v1/orders/checkout`
**权限**: 需要认证（用户/管理员）
**描述**: 从购物车创建订单并返回完整订单详情（兼容旧版 API）

#### 请求头和请求体
与 `POST /api/v1/orders/` 相同

#### 成功响应 (201)

```json
{
  "success": true,
  "code": 201,
  "message": "订单创建成功",
  "data": {
    "id": 1,
    "owner_id": 2,
    "total_price": 2149.97,
    "status": "pending",
    "shipping_address": "123 Main St, City, State 12345",
    "created_at": "2025-10-16T10:30:00.000000",
    "updated_at": "2025-10-16T10:30:00.000000",
    "items": [
      {
        "id": 1,
        "order_id": 1,
        "product_id": 1,
        "quantity": 2,
        "price_at_purchase": 999.99,
        "created_at": "2025-10-16T10:30:00.000000"
      }
    ]
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X POST "http://localhost:9099/api/v1/orders/checkout" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "123 Main St, City, State 12345"
  }'
```

---

### 6.3 获取订单列表

**端点**: `GET /api/v1/orders/`
**权限**: 需要认证（用户：自己的订单，管理员：可查看所有订单）
**描述**: 获取订单列表，支持过滤、排序和分页

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| skip | integer | 0 | 跳过的记录数 |
| limit | integer | 20 | 每页记录数（最大 100）|
| status | string | - | 按状态过滤（pending, confirmed, shipped, delivered, cancelled）|
| sort_by | string | created_at | 排序字段（created_at, total_price, status）|
| sort_order | string | desc | 排序方向（asc 或 desc）|
| scope | string | user | 查询范围：user（自己的订单）或 all（所有订单，仅管理员）|

#### 订单状态说明

| 状态 | 说明 |
|------|------|
| pending | 待处理 |
| confirmed | 已确认 |
| shipped | 已发货 |
| delivered | 已送达 |
| cancelled | 已取消 |

#### 请求示例

```
# 普通用户获取自己的订单
GET /api/v1/orders/?skip=0&limit=10&status=pending

# 管理员获取所有订单
GET /api/v1/orders/?scope=all&skip=0&limit=20&sort_by=created_at&sort_order=desc
```

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取订单列表成功",
  "data": {
    "items": [
      {
        "id": 1,
        "owner_id": 2,
        "total_price": 2149.97,
        "status": "pending",
        "shipping_address": "123 Main St, City, State 12345",
        "created_at": "2025-10-16T10:30:00.000000",
        "updated_at": "2025-10-16T10:30:00.000000"
      },
      {
        "id": 2,
        "owner_id": 2,
        "total_price": 599.99,
        "status": "shipped",
        "shipping_address": "456 Oak Ave, City, State 67890",
        "created_at": "2025-10-15T14:20:00.000000",
        "updated_at": "2025-10-16T09:00:00.000000"
      }
    ],
    "total": 2,
    "page": 1,
    "page_size": 10,
    "total_pages": 1
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**权限不足 (403)**:
```json
{
  "success": false,
  "code": 403,
  "message": "Only admin users can access all orders",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**状态参数无效 (400)**:
```json
{
  "success": false,
  "code": 400,
  "message": "Invalid status. Must be one of: pending, confirmed, shipped, delivered, cancelled",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

# 获取自己的订单
curl -X GET "http://localhost:9099/api/v1/orders/?skip=0&limit=10" \
  -H "Authorization: Bearer $TOKEN"

# 管理员获取所有订单
curl -X GET "http://localhost:9099/api/v1/orders/?scope=all&status=pending" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

---

### 6.4 管理员获取所有订单（兼容路由）

**端点**: `GET /api/v1/orders/admin/all`
**权限**: 需要认证（仅管理员）
**描述**: 管理员获取所有订单（兼容旧版 API）

#### 请求头

```
Authorization: Bearer {admin_jwt_token}
```

#### 查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| skip | integer | 0 | 跳过的记录数 |
| limit | integer | 20 | 每页记录数（最大 100）|
| status | string | - | 按状态过滤 |
| sort_by | string | created_at | 排序字段 |
| sort_order | string | desc | 排序方向（asc 或 desc）|

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取全部订单列表成功",
  "data": {
    "items": [
      {
        "id": 1,
        "owner_id": 2,
        "total_price": 2149.97,
        "status": "pending",
        "shipping_address": "123 Main St",
        "created_at": "2025-10-16T10:30:00.000000",
        "updated_at": "2025-10-16T10:30:00.000000"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20,
    "total_pages": 1
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**权限不足 (403)**:
```json
{
  "success": false,
  "code": 403,
  "message": "Not enough permissions",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
ADMIN_TOKEN="admin_jwt_token_here"

curl -X GET "http://localhost:9099/api/v1/orders/admin/all?skip=0&limit=20" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

---

### 6.5 获取订单详情

**端点**: `GET /api/v1/orders/{order_id}`
**权限**: 需要认证（用户：自己的订单，管理员：任意订单）
**描述**: 根据 ID 获取指定订单的完整详情（包含订单项）

#### 请求头

```
Authorization: Bearer {your_jwt_token}
```

#### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| order_id | integer | ✅ | 订单 ID |

#### 成功响应 (200)

```json
{
  "success": true,
  "code": 200,
  "message": "获取订单详情成功",
  "data": {
    "id": 1,
    "owner_id": 2,
    "total_price": 2149.97,
    "status": "pending",
    "shipping_address": "123 Main St, City, State 12345",
    "created_at": "2025-10-16T10:30:00.000000",
    "updated_at": "2025-10-16T10:30:00.000000",
    "items": [
      {
        "id": 1,
        "order_id": 1,
        "product_id": 1,
        "quantity": 2,
        "price_at_purchase": 999.99,
        "created_at": "2025-10-16T10:30:00.000000",
        "product": {
          "id": 1,
          "name": "Laptop",
          "description": "High performance laptop",
          "price": 999.99,
          "stock": 48,
          "is_active": true,
          "category": {
            "id": 1,
            "name": "Electronics"
          }
        }
      },
      {
        "id": 2,
        "order_id": 1,
        "product_id": 3,
        "quantity": 1,
        "price_at_purchase": 149.99,
        "created_at": "2025-10-16T10:30:00.000000",
        "product": {
          "id": 3,
          "name": "Wireless Mouse",
          "price": 149.99,
          "stock": 199
        }
      }
    ]
  },
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### 错误响应

**订单不存在 (404)**:
```json
{
  "success": false,
  "code": 404,
  "message": "Order not found",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

**无权查看该订单 (403)**:
```json
{
  "success": false,
  "code": 403,
  "message": "Not authorized to view this order",
  "timestamp": "2025-10-16T10:30:00.000000"
}
```

#### cURL 示例

```bash
TOKEN="your_jwt_token_here"

curl -X GET "http://localhost:9099/api/v1/orders/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 数据模型

### User（用户）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | integer | 用户 ID（主键）|
| username | string | 用户名（唯一）|
| email | string | 邮箱地址（唯一）|
| hashed_password | string | 加密后的密码 |
| full_name | string | 用户全名（可选）|
| shipping_address | string | 配送地址（可选）|
| role | string | 用户角色（admin/user）|
| is_active | boolean | 账户是否激活 |
| created_at | datetime | 创建时间 |
| updated_at | datetime | 更新时间 |

### Category（分类）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | integer | 分类 ID（主键）|
| name | string | 分类名称（唯一）|
| description | string | 分类描述（可选）|
| created_at | datetime | 创建时间 |
| updated_at | datetime | 更新时间 |

### Product（产品）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | integer | 产品 ID（主键）|
| name | string | 产品名称 |
| description | string | 产品描述（可选）|
| price | float | 产品价格 |
| stock | integer | 库存数量 |
| category_id | integer | 所属分类 ID（外键）|
| is_active | boolean | 是否上架 |
| created_at | datetime | 创建时间 |
| updated_at | datetime | 更新时间 |
| category | Category | 关联的分类对象 |

### Cart（购物车）

| 字段 | 类型 | 说明 |
|------|------|------|
| owner_id | integer | 用户 ID |
| items | array | 购物车项列表 |
| total_price | float | 购物车总价 |
| total_items | integer | 商品总件数 |

### CartItem（购物车项）

| 字段 | 类型 | 说明 |
|------|------|------|
| product_id | integer | 产品 ID |
| quantity | integer | 商品数量 |
| subtotal | float | 小计金额 |
| product | Product | 关联的产品对象 |

### Order（订单）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | integer | 订单 ID（主键）|
| owner_id | integer | 用户 ID（外键）|
| total_price | float | 订单总价 |
| status | string | 订单状态 |
| shipping_address | string | 配送地址 |
| created_at | datetime | 创建时间 |
| updated_at | datetime | 更新时间 |
| items | array | 订单项列表 |

### OrderItem（订单项）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | integer | 订单项 ID（主键）|
| order_id | integer | 订单 ID（外键）|
| product_id | integer | 产品 ID（外键）|
| quantity | integer | 购买数量 |
| price_at_purchase | float | 购买时的价格 |
| created_at | datetime | 创建时间 |
| product | Product | 关联的产品对象（可选）|

---

## 错误码说明

### HTTP 状态码

| 状态码 | 说明 | 常见场景 |
|--------|------|----------|
| 200 | OK | 请求成功 |
| 201 | Created | 资源创建成功 |
| 400 | Bad Request | 请求参数错误、业务逻辑错误 |
| 401 | Unauthorized | 未认证或 Token 无效 |
| 403 | Forbidden | 权限不足 |
| 404 | Not Found | 资源不存在 |
| 422 | Unprocessable Entity | 请求参数验证失败 |
| 500 | Internal Server Error | 服务器内部错误 |
| 503 | Service Unavailable | 服务不可用 |

### 常见错误处理

#### 认证错误 (401)
**原因**:
- 未提供 Authorization 头
- Token 格式错误
- Token 已过期
- Token 签名无效

**解决方案**:
1. 确认已调用登录接口获取 Token
2. 检查 Authorization 头格式：`Bearer {token}`
3. Token 过期后重新登录获取新 Token

#### 权限错误 (403)
**原因**:
- 普通用户尝试访问管理员接口
- 用户尝试访问其他用户的订单

**解决方案**:
1. 使用具有相应权限的账户
2. 管理员接口需要使用 admin 角色的账户

#### 资源不存在 (404)
**原因**:
- 请求的产品/订单/分类不存在
- 产品已被下架
- 购物车中没有指定商品

**解决方案**:
1. 检查资源 ID 是否正确
2. 确认资源未被删除或下架

#### 参数验证错误 (422)
**原因**:
- 必填字段缺失
- 字段类型错误
- 字段格式不符合要求（如邮箱格式）

**解决方案**:
1. 检查请求体中的所有必填字段
2. 确认字段类型和格式正确
3. 查看响应中的 `details` 字段了解具体错误

#### 业务逻辑错误 (400)
**常见情况**:
- 用户名或邮箱已存在
- 库存不足
- 购物车为空
- 价格或数量无效

**解决方案**:
根据错误信息 `message` 字段进行相应处理

---

## 完整测试示例

### 电商完整流程测试

以下是一个完整的电商购物流程示例，展示了从注册到下单的全过程。

#### 1. 用户注册

```bash
curl -X POST "http://localhost:9099/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "testuser@example.com",
    "password": "test123456",
    "full_name": "Test User",
    "shipping_address": "123 Test St, Test City"
  }'
```

#### 2. 用户登录

```bash
curl -X POST "http://localhost:9099/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123456"
  }'
```

**保存返回的 Token**:
```bash
# 从响应中提取 token
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

#### 3. 浏览产品分类

```bash
curl -X GET "http://localhost:9099/api/v1/categories/"
```

#### 4. 浏览产品列表

```bash
# 获取电子产品分类的商品
curl -X GET "http://localhost:9099/api/v1/products/?category_id=1&in_stock=true&limit=10"
```

#### 5. 查看产品详情

```bash
curl -X GET "http://localhost:9099/api/v1/products/1"
```

#### 6. 添加商品到购物车

```bash
# 添加笔记本电脑
curl -X POST "http://localhost:9099/api/v1/cart/items" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 1
  }'

# 添加鼠标
curl -X POST "http://localhost:9099/api/v1/cart/items" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 3,
    "quantity": 2
  }'
```

#### 7. 查看购物车

```bash
curl -X GET "http://localhost:9099/api/v1/cart/" \
  -H "Authorization: Bearer $TOKEN"
```

#### 8. 更新商品数量

```bash
# 将笔记本数量改为 2
curl -X PUT "http://localhost:9099/api/v1/cart/items/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"quantity": 2}'
```

#### 9. 创建订单（结账）

```bash
curl -X POST "http://localhost:9099/api/v1/orders/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "123 Test St, Test City, State 12345"
  }'
```

#### 10. 查看订单列表

```bash
curl -X GET "http://localhost:9099/api/v1/orders/" \
  -H "Authorization: Bearer $TOKEN"
```

#### 11. 查看订单详情

```bash
# 假设订单 ID 为 1
curl -X GET "http://localhost:9099/api/v1/orders/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

### Python 完整流程示例

```python
import requests

BASE_URL = "http://localhost:9099/api/v1"

class EcommerceClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.token = None

    def register(self, username, email, password, full_name=None):
        """用户注册"""
        url = f"{self.base_url}/auth/register"
        data = {
            "username": username,
            "email": email,
            "password": password,
            "full_name": full_name
        }
        response = requests.post(url, json=data)
        return response.json()

    def login(self, username, password):
        """用户登录"""
        url = f"{self.base_url}/auth/login"
        data = {"username": username, "password": password}
        response = requests.post(url, json=data)
        result = response.json()

        if result["success"]:
            self.token = result["data"]["access_token"]
            print(f"登录成功！Token: {self.token[:50]}...")
        return result

    def get_headers(self):
        """获取认证头"""
        if not self.token:
            raise Exception("未登录，请先调用 login()")
        return {"Authorization": f"Bearer {self.token}"}

    def get_categories(self):
        """获取分类列表"""
        url = f"{self.base_url}/categories/"
        response = requests.get(url)
        return response.json()

    def get_products(self, category_id=None, search=None, limit=20):
        """获取产品列表"""
        url = f"{self.base_url}/products/"
        params = {"limit": limit}
        if category_id:
            params["category_id"] = category_id
        if search:
            params["search"] = search

        response = requests.get(url, params=params)
        return response.json()

    def get_product(self, product_id):
        """获取产品详情"""
        url = f"{self.base_url}/products/{product_id}"
        response = requests.get(url)
        return response.json()

    def add_to_cart(self, product_id, quantity):
        """添加商品到购物车"""
        url = f"{self.base_url}/cart/items"
        data = {"product_id": product_id, "quantity": quantity}
        response = requests.post(url, json=data, headers=self.get_headers())
        return response.json()

    def get_cart(self):
        """获取购物车"""
        url = f"{self.base_url}/cart/"
        response = requests.get(url, headers=self.get_headers())
        return response.json()

    def update_cart_item(self, product_id, quantity):
        """更新购物车商品数量"""
        url = f"{self.base_url}/cart/items/{product_id}"
        data = {"quantity": quantity}
        response = requests.put(url, json=data, headers=self.get_headers())
        return response.json()

    def remove_from_cart(self, product_id):
        """从购物车移除商品"""
        url = f"{self.base_url}/cart/items/{product_id}"
        response = requests.delete(url, headers=self.get_headers())
        return response.json()

    def checkout(self, shipping_address):
        """创建订单（结账）"""
        url = f"{self.base_url}/orders/"
        data = {"shipping_address": shipping_address}
        response = requests.post(url, json=data, headers=self.get_headers())
        return response.json()

    def get_orders(self, status=None):
        """获取订单列表"""
        url = f"{self.base_url}/orders/"
        params = {}
        if status:
            params["status"] = status

        response = requests.get(url, params=params, headers=self.get_headers())
        return response.json()

    def get_order(self, order_id):
        """获取订单详情"""
        url = f"{self.base_url}/orders/{order_id}"
        response = requests.get(url, headers=self.get_headers())
        return response.json()


# 使用示例
if __name__ == "__main__":
    client = EcommerceClient(BASE_URL)

    # 1. 用户登录（使用预置账户）
    print("=== 1. 用户登录 ===")
    result = client.login("demo", "demo123")
    print(f"登录结果: {result['message']}")
    print()

    # 2. 浏览分类
    print("=== 2. 浏览分类 ===")
    categories = client.get_categories()
    for cat in categories['data'][:3]:
        print(f"- {cat['name']}: {cat['description']}")
    print()

    # 3. 浏览产品
    print("=== 3. 浏览产品（Electronics 分类）===")
    products = client.get_products(category_id=1, limit=5)
    for prod in products['data']['items']:
        print(f"- [{prod['id']}] {prod['name']}: ${prod['price']} (库存: {prod['stock']})")
    print()

    # 4. 添加商品到购物车
    print("=== 4. 添加商品到购物车 ===")
    result = client.add_to_cart(product_id=1, quantity=1)
    print(f"添加结果: {result['message']}")

    result = client.add_to_cart(product_id=3, quantity=2)
    print(f"添加结果: {result['message']}")
    print()

    # 5. 查看购物车
    print("=== 5. 查看购物车 ===")
    cart = client.get_cart()
    print(f"购物车商品数: {cart['data']['total_items']}")
    print(f"购物车总价: ${cart['data']['total_price']}")
    for item in cart['data']['items']:
        prod = item['product']
        print(f"  - {prod['name']} x {item['quantity']} = ${item['subtotal']}")
    print()

    # 6. 创建订单
    print("=== 6. 创建订单 ===")
    result = client.checkout("123 Python St, Test City, State 12345")
    if result['success']:
        order_id = result['data']['order_id']
        total_price = result['data']['total_price']
        print(f"订单创建成功！订单号: {order_id}, 总金额: ${total_price}")
    else:
        print(f"订单创建失败: {result['message']}")
    print()

    # 7. 查看订单列表
    print("=== 7. 查看订单列表 ===")
    orders = client.get_orders()
    for order in orders['data']['items']:
        print(f"订单 #{order['id']}: ${order['total_price']} - {order['status']}")
    print()

    # 8. 查看订单详情
    if result['success']:
        print(f"=== 8. 查看订单详情（订单 #{order_id}）===")
        order_detail = client.get_order(order_id)
        order = order_detail['data']
        print(f"订单状态: {order['status']}")
        print(f"配送地址: {order['shipping_address']}")
        print(f"订单商品:")
        for item in order.get('items', []):
            print(f"  - 商品ID {item['product_id']}: 数量 {item['quantity']}, 单价 ${item['price_at_purchase']}")
```

**运行示例**:
```bash
python ecommerce_test.py
```

---

### 管理员操作示例

```bash
# 1. 管理员登录
curl -X POST "http://localhost:9099/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'

# 保存管理员 Token
ADMIN_TOKEN="admin_token_here"

# 2. 创建新分类
curl -X POST "http://localhost:9099/api/v1/categories/" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Sports",
    "description": "Sports equipment and accessories"
  }'

# 3. 创建新产品
curl -X POST "http://localhost:9099/api/v1/products/" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Basketball",
    "description": "Professional basketball",
    "price": 29.99,
    "stock": 100,
    "category_id": 4
  }'

# 4. 查看所有订单
curl -X GET "http://localhost:9099/api/v1/orders/admin/all?skip=0&limit=50" \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# 或使用 scope 参数
curl -X GET "http://localhost:9099/api/v1/orders/?scope=all&limit=50" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

---

## 附录

### A. 环境变量配置

创建 `.env` 文件（从 `.env.example` 复制）:

```bash
# Application Settings
PROJECT_NAME="E-commerce API"
VERSION="1.0.0"
ENVIRONMENT="development"
DEBUG=true

# Security
SECRET_KEY="your-secret-key-here-change-in-production"
ACCESS_TOKEN_EXPIRE_MINUTES=720

# API Configuration
API_V1_STR="/api/v1"

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]

# Pagination
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
```

### B. 部署说明

#### Docker 部署

```bash
# 1. 构建镜像
docker compose build

# 2. 启动服务
docker compose up -d

# 3. 查看日志
docker compose logs -f

# 4. 停止服务
docker compose down

# 5. 重新部署
./deploy.sh
```

#### 本地开发

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload

# 3. 访问文档
open http://localhost:9099/docs
```

### C. 常见问题

#### Q1: Token 过期怎么办？
A: 重新调用登录接口获取新的 Token。默认有效期为 12 小时。

#### Q2: 如何修改 Token 有效期？
A: 在 `.env` 文件中修改 `ACCESS_TOKEN_EXPIRE_MINUTES` 参数。

#### Q3: 数据会持久化吗？
A: 会。当前版本使用 SQLite 持久化存储，数据文件位于 `ecommerce.db`。

#### Q4: 如何重置数据？
A: 重启服务即可恢复到初始的预加载数据状态。

#### Q5: 支持图片上传吗？
A: 当前版本不支持。产品只能设置文本描述，不支持图片字段。

#### Q6: 如何添加更多预置数据？
A: 修改 `app/db/init_db.py` 文件中的 `seed_database` 函数。

#### Q7: 如何修改端口？
A: 在启动命令中指定 `--port` 参数，或修改 `docker-compose.yml` 中的端口映射。

---

## 版本历史

### v1.0.0 (2025-10-16)
- ✅ 初始版本发布
- ✅ 17 个核心 API 端点
- ✅ JWT 认证机制
- ✅ SQLite 数据存储实现
- ✅ Docker 容器化支持
- ✅ 完整的 API 文档

---

## 联系方式

- **项目仓库**: GitHub (请替换为实际地址)
- **问题反馈**: Issues (请替换为实际地址)
- **技术支持**: Email (请替换为实际邮箱)

---

**文档版本**: v1.0.0
**最后更新**: 2025-10-16
**文档状态**: 完整版

---

© 2025 E-commerce API. All rights reserved.
