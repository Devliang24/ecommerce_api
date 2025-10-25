# E-commerce API (Lightweight Core Edition)

一个精简的电商平台核心API，基于FastAPI构建，使用SQLite持久化存储，无需额外的数据库或缓存服务。包含17个核心接口，专注于核心电商功能。

## 🚀 核心特性

- **用户管理**: 用户注册、用户认证、个人信息管理
- **商品管理**: 商品分类、商品展示、搜索、创建
- **购物车**: 添加/移除商品、购物车查看
- **订单系统**: 订单创建、订单查询、订单历史
- **轻量部署**: 无需MySQL和Redis，内置SQLite数据库即可运行
- **API文档**: 自动生成的OpenAPI文档
- **容器化部署**: 支持Docker一键部署

## 🛠 技术栈

- **Backend**: FastAPI, Python 3.11
- **Storage**: SQLite (via SQLAlchemy async)
- **Authentication**: JWT
- **Testing**: Pytest
- **Containerization**: Docker

## 📋 系统要求

- Python 3.11+ (本地运行)
- Docker 20.10+ (容器运行)

## 🚦 快速开始

### 方式一：Docker容器运行（推荐）

```bash
# 克隆项目
git clone https://gitee.com/Disss44/ecommerce_api.git
cd ecommerce_api
git checkout feature/lightweight-mock

# 一键部署
./deploy.sh

# 或手动运行
docker compose up -d
```

### 方式二：本地运行

```bash
# 克隆项目
git clone https://gitee.com/Disss44/ecommerce_api.git
cd ecommerce_api
git checkout feature/lightweight-mock

# 安装依赖（推荐使用清华源，速度更快）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用默认源
# pip install -r requirements.txt

# 复制配置文件
cp .env.example .env

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

## 📚 API接口

本API包含17个核心接口，涵盖电商平台的基础功能：

### 🔐 认证模块 (1个接口)
- `POST /api/v1/auth/register` - 用户注册

### 👤 用户模块 (2个接口)
- `GET /api/v1/users/me` - 获取当前用户信息
- `PUT /api/v1/users/me` - 更新当前用户信息

### 📂 分类模块 (3个接口)
- `POST /api/v1/categories/` - 创建分类 (管理员)
- `GET /api/v1/categories/` - 获取分类列表
- `GET /api/v1/categories/{id}` - 根据ID获取分类

### 📦 商品模块 (4个接口)
- `POST /api/v1/products/` - 创建商品 (管理员)
- `GET /api/v1/products/` - 获取商品列表 (支持筛选)
- `GET /api/v1/products/{id}` - 根据ID获取商品
- `GET /api/v1/products/search?q=term` - 搜索商品

### 🛒 购物车模块 (3个接口 + 兼容路由)
- `GET /api/v1/cart/` - 获取购物车
- `POST /api/v1/cart/items` - 添加商品到购物车
- `DELETE /api/v1/cart/items/{product_id}` - 从购物车移除商品
- 兼容路由：`POST /api/v1/cart/add`，`DELETE /api/v1/cart/remove/{product_id}`

### 📋 订单模块 (4个接口)
- `POST /api/v1/orders/checkout` - 结账创建订单
- `GET /api/v1/orders/` - 获取用户订单列表
- `GET /api/v1/orders/{id}` - 根据ID获取订单详情
- `GET /api/v1/orders/admin/all` - 获取所有订单 (管理员)

## 📚 API文档

启动服务后，访问以下地址查看API文档：

- **Swagger UI**: http://localhost:9099/docs
- **ReDoc**: http://localhost:9099/redoc
- **Health Check**: http://localhost:9099/health

## 🔐 认证

### 预设测试账号

**管理员账号:**
- 用户名: `admin`
- 密码: `admin123`

**普通用户账号:**
- 用户名: `demo`
- 密码: `demo123`

### 使用方式

1. 在Swagger UI中点击 **"Authorize"** 按钮
2. 输入用户名和密码
3. 点击 **"Authorize"** 开始测试API

## 🏗 项目结构

```
ecommerce_api/
├── app/
│   ├── api/                    # API路由
│   ├── core/                   # 核心配置
│   ├── db/                     # 数据库配置与模型
│   │   ├── models/            # SQLAlchemy ORM 模型
│   │   ├── session.py         # AsyncSession 工厂
│   │   └── init_db.py         # 初始化与种子数据
│   ├── repositories/          # 数据访问仓储层
│   ├── models/                 # 数据模型
│   ├── schemas/                # Pydantic模式
│   └── main.py                # 应用入口
├── tests/                      # 测试文件
├── docker-compose.yml          # Docker编排
├── Dockerfile                  # 容器配置
├── requirements.txt            # Python依赖
└── README.md                   # 项目说明
```

## 🧪 测试

```bash
# 运行综合测试
python -m pytest tests -v

# 或直接运行测试文件
python -m pytest tests/test_auth.py
python -m pytest tests/test_products.py
```

## 💡 特点

- ✅ **零外部依赖**: 无需安装和配置MySQL/Redis
- ✅ **快速启动**: 秒级启动，适合开发和演示
- ✅ **内置数据**: 预置测试数据，开箱即用
- ✅ **完整功能**: 包含完整的电商API功能
- ⚠️ **非持久化**: 重启后数据重置（适合测试）

## 🚀 部署

### Docker部署

```bash
# 构建镜像
docker build -t ecommerce-api .

# 运行容器
docker run -d -p 9099:9099 --name ecommerce-api ecommerce-api

# 查看日志
docker logs -f ecommerce-api
```

### 环境变量

主要配置项在 `.env` 文件中：

```bash
# JWT配置
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 应用配置
ENVIRONMENT=development
DEBUG=True
```

## 📝 许可证

MIT License

---

**版本**: 1.0.0  
**最后更新**: 2025-07-27
