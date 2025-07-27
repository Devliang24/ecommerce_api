# E-commerce API (Lightweight Edition)

一个轻量化的电商平台API，基于FastAPI构建，使用内存数据存储，无需外部依赖。

## 🚀 特性

- **用户管理**: 注册、登录、JWT认证、角色权限控制
- **商品管理**: 商品分类、商品CRUD、搜索、库存管理
- **购物车**: 添加/移除商品、数量调整
- **订单系统**: 订单创建、状态管理、订单历史
- **轻量部署**: 无需MySQL和Redis，使用内存存储
- **API文档**: 自动生成的OpenAPI文档
- **容器化部署**: 支持Docker一键部署

## 🛠 技术栈

- **Backend**: FastAPI, Python 3.11
- **Storage**: In-memory data store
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

# 安装依赖
pip install -r requirements.txt

# 复制配置文件
cp .env.example .env

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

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
│   ├── mock/                   # Mock数据层
│   │   ├── dao/               # 数据访问对象
│   │   ├── database.py        # 内存数据库
│   │   └── redis_client.py    # Mock Redis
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
# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试
python -m pytest tests/test_products.py -v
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