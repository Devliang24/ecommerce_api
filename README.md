# E-commerce API

现代化的电商后端API系统，基于 FastAPI + MySQL 架构构建，支持高级搜索功能和完整的电商业务流程。

## 🚀 核心特性

- ✅ **现代化架构**: FastAPI + MySQL 5.7 + SQLAlchemy 2.0
- ✅ **高级搜索**: POST搜索端点，支持复杂过滤和长搜索词
- ✅ **安全认证**: JWT Bearer Token + RBAC权限控制
- ✅ **容器化部署**: Docker Compose 一键部署
- ✅ **完整功能**: 涵盖用户、商品、购物车、订单等核心业务
- ✅ **生产就绪**: 包含健康检查、日志记录、错误处理

## ⭐ 新增功能亮点

### 🔍 高级搜索系统

我们引入了现代化的POST搜索架构，替代了传统的GET搜索方式：

- **无URL长度限制**: 支持长搜索词和复杂过滤条件
- **更好的字符支持**: 处理特殊字符和国际文本
- **增强的安全性**: 敏感数据不在URL中暴露
- **结构化请求**: 使用JSON请求体，更清晰的参数结构

### 📊 主要搜索端点

| 端点 | 用途 | 推荐场景 |
|------|------|----------|
| `POST /api/v1/products/search` | 高级产品搜索 | 复杂过滤、长搜索词 |
| `POST /api/v1/products/quick-search` | 快速产品搜索 | 简单搜索框、自动完成 |
| `POST /api/v1/orders/search` | 订单搜索 | 用户订单管理 |
| `POST /api/v1/orders/admin/search` | 管理员订单搜索 | 业务分析、报表 |

## 🛠 技术栈

- **Web框架**: FastAPI 0.104.1
- **Python版本**: 3.10+
- **数据库**: MySQL 5.7
- **ORM**: SQLAlchemy 2.0 (异步模式)
- **认证**: JWT (JSON Web Token)
- **容器化**: Docker + Docker Compose
- **测试**: Pytest + 15个测试用例

## 📋 系统要求

- **操作系统**: Linux, macOS, Windows (支持Docker)
- **内存**: 最少 1GB RAM
- **磁盘**: 最少 2GB 可用空间
- **软件**: Docker 20.10+ / Python 3.10+

## 🚀 快速开始

### 方式一：Docker Compose 部署（推荐）

```bash
# 1. 克隆项目
git clone <repository-url>
cd ecommerce_api
git checkout feature/lightweight-mock

# 2. 环境配置
cp .env.example .env

# 3. 启动服务
docker compose up -d

# 4. 验证部署
curl http://localhost:9099/health
```

### 方式二：本地开发

```bash
# 1. 克隆项目
git clone <repository-url>
cd ecommerce_api
git checkout feature/lightweight-mock

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

## 📚 API 端点概览

### 🔐 认证模块
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `DELETE /api/v1/auth/session` - 用户登出

### 👤 用户管理
- `GET /api/v1/users/me` - 获取当前用户信息
- `PUT /api/v1/users/me` - 更新用户信息

### 📂 分类管理
- `GET /api/v1/categories/` - 获取分类列表
- `POST /api/v1/categories/` - 创建分类 (管理员)
- `GET /api/v1/categories/{id}` - 获取分类详情

### 📦 商品管理
- `POST /api/v1/products/search` - 高级产品搜索 ⭐
- `POST /api/v1/products/quick-search` - 快速产品搜索 ⭐
- `POST /api/v1/products/` - 创建产品 (管理员)
- `GET /api/v1/products/{id}` - 获取产品详情

### 🛒 购物车
- `GET /api/v1/cart/` - 获取购物车
- `POST /api/v1/cart/items` - 添加商品到购物车
- `POST /api/v1/cart/add` - 添加商品到购物车 (兼容路由)
- `PUT /api/v1/cart/items/{product_id}` - 更新商品数量
- `DELETE /api/v1/cart/items/{product_id}` - 移除商品
- `DELETE /api/v1/cart/remove/{product_id}` - 移除商品 (兼容路由)

### 📋 订单管理
- `POST /api/v1/orders/search` - 订单搜索 ⭐
- `POST /api/v1/orders/admin/search` - 管理员订单搜索 ⭐
- `POST /api/v1/orders/` - 创建订单
- `POST /api/v1/orders/checkout` - 结账购物车 (兼容路由)
- `GET /api/v1/orders/{order_id}` - 获取订单详情

### 🔧 系统端点
- `GET /health` - 健康检查端点
- `GET /` - 根端点，显示API信息
- `GET /test-error` - 测试错误端点 (仅开发环境)
- `GET /debug/info` - 调试信息端点 (仅开发环境)

## 📖 API 文档

启动服务后，访问以下地址查看API文档：

- **Swagger UI**: http://localhost:9099/docs (交互式API文档)
- **ReDoc**: http://localhost:9099/redoc (优雅的API文档)
- **健康检查**: http://localhost:9099/health

## 🔐 认证

### 预设测试账户

| 用户名 | 密码 | 角色 | 权限 |
|--------|------|------|------|
| admin | admin123 | admin | 所有权限 |
| demo | demo123 | user | 用户权限 |

### 使用方式

1. 访问 Swagger UI 并点击 **"Authorize"** 按钮
2. 输入用户名和密码
3. 点击 **"Authorize"** 开始测试API

## 🔍 搜索功能示例

### 高级产品搜索

```bash
curl -X POST http://localhost:9099/api/v1/products/search \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "search": "smartphone",
    "category_id": 1,
    "min_price": 100,
    "max_price": 2000,
    "in_stock": true,
    "sort_by": "price",
    "sort_order": "asc",
    "skip": 0,
    "limit": 20
  }'
```

### 订单搜索

```bash
curl -X POST http://localhost:9099/api/v1/orders/search \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "status": "pending",
    "sort_by": "created_at",
    "sort_order": "desc",
    "skip": 0,
    "limit": 10
  }'
```

## 🏗 项目架构

```
ecommerce_api/
├── app/
│   ├── api/v1/                 # API路由层
│   │   ├── endpoints/         # 各模块端点
│   │   └── api.py            # 路由聚合
│   ├── core/                   # 核心配置
│   │   ├── config.py          # 配置管理
│   │   ├── security.py        # 安全认证
│   │   └── utils.py          # 工具函数
│   ├── db/                     # 数据库层
│   │   ├── models/            # SQLAlchemy ORM模型
│   │   ├── session.py         # 异步会话工厂
│   │   └── init_db.py         # 数据库初始化
│   ├── repositories/          # 数据访问层
│   │   ├── user.py           # 用户仓储
│   │   ├── product.py        # 产品仓储
│   │   ├── order.py          # 订单仓储
│   │   └── category.py       # 分类仓储
│   ├── schemas/                # Pydantic模式
│   │   ├── product.py        # 产品模式
│   │   ├── order.py          # 订单模式
│   │   ├── user.py           # 用户模式
│   │   ├── category.py       # 分类模式
│   │   ├── product_search.py # 产品搜索模式 ⭐
│   │   └── order_search.py   # 订单搜索模式 ⭐
│   ├── models/                 # 数据模型
│   └── main.py                # 应用入口
├── tests/                      # 测试套件
│   ├── test_post_search.py    # POST搜索测试 ⭐
│   ├── test_auth.py          # 认证测试
│   ├── test_products.py     # 产品测试
│   └── test_orders.py        # 订单测试
├── docs/                       # 文档目录
│   ├── api/                  # API文档
│   ├── architecture/        # 架构文档
│   └── deployment.md        # 部署指南
├── docker-compose.yml          # Docker编排
├── Dockerfile                  # 容器配置
├── requirements.txt            # Python依赖
├── POST_SEARCH_MIGRATION.md   # 搜索迁移指南
├── MYSQL_MIGRATION.md        # MySQL迁移文档
└── README.md                   # 项目说明
```

## 🧪 测试

```bash
# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试组
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_post_search.py -v

# 运行带标记的测试
python -m pytest tests -m "auth" -v
python -m pytest tests -m "products" -v
```

## 📊 性能特性

- **高并发支持**: FastAPI异步架构 + SQLAlchemy 2.0
- **数据库优化**: MySQL 5.7 + 连接池管理
- **智能索引**: 针对搜索和查询优化的数据库索引
- **缓存就绪**: 预留缓存层接口

## 🔒 安全特性

- **JWT认证**: 安全的令牌认证机制
- **RBAC权限控制**: 基于角色的访问控制
- **输入验证**: Pydantic模型自动验证
- **SQL注入防护**: SQLAlchemy ORM保护
- **XSS防护**: 自动转义和验证
- **CORS配置**: 跨域资源共享配置

## 📈 部署架构

### 开发环境
```
┌─────────────────┐
│   Developer     │
│  (Local Machine)│
└─────────────────┘
         │
┌─────────────────┐
│   Docker Compose │
│  (Single Node)   │
│  ┌─────────────┐ │
│  │   API       │ │
│  │  MySQL    │ │
│  └─────────────┘ │
└─────────────────┘
```

### 生产环境
```
┌─────────────────┐    ┌─────────────────┐
│   Load Balancer │    │    Database     │
│                 │    │    Cluster     │
└─────────────────┘    └─────────────────┘
         │                        │
┌─────────────────┐    ┌─────────────────┐
│   API Instance 1│    │   MySQL Master  │
└─────────────────┘    └─────────────────┘
         │                        │
┌─────────────────┐    ┌─────────────────┐
│   API Instance 2│    │   MySQL Slave   │
└─────────────────┘    └─────────────────┘
```

## 🔧 配置说明

### 环境变量

主要配置项在 `.env` 文件中：

```bash
# 安全配置
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 数据库配置
DATABASE_URL=mysql+aiomysql://ecommerce_user:ecommerce_pass@mysql:3306/ecommerce_db

# API配置
PROJECT_NAME="E-commerce API"
VERSION="1.0.0"
ENVIRONMENT="development"
API_V1_STR="/api/v1"
```

### Docker配置

项目使用 Docker Compose 进行容器化部署，包含以下服务：

- **api**: FastAPI应用容器
- **mysql**: MySQL 5.7数据库容器
- **健康检查**: 自动健康监控
- **网络隔离**: 内部网络通信

## 📝 许可证

MIT License

---

## 📞 相关链接

- **项目仓库**: [GitHub/Gitee 仓库地址]
- **API文档**: http://localhost:9099/docs
- **架构文档**: [系统架构设计](docs/architecture/system-design.md)
- **部署指南**: [部署说明](docs/deployment.md)
- **迁移指南**: [搜索迁移指南](POST_SEARCH_MIGRATION.md)

---

**版本**: v2.0.0
**最后更新**: 2025-10-30
**状态**: 生产就绪
**维护**: 活跃维护