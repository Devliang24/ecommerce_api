# E-commerce API

一个完整的电商平台API，基于FastAPI构建，支持两种部署模式：
- **生产模式**：使用MySQL数据库和Redis缓存
- **轻量模式**：使用内存Mock数据，无需外部依赖

支持用户认证、商品管理、购物车、订单处理等功能。

## 🚀 特性

- **用户管理**: 注册、登录、JWT认证、角色权限控制
- **商品管理**: 商品分类、商品CRUD、搜索、库存管理
- **购物车**: 添加/移除商品、数量调整、购物车持久化
- **订单系统**: 订单创建、状态管理、订单历史
- **缓存优化**: Redis缓存提升性能（生产模式）
- **轻量部署**: Mock模式无需MySQL和Redis即可运行
- **API文档**: 自动生成的OpenAPI文档
- **容器化部署**: Docker + Docker Compose

## 🛠 技术栈

- **Backend**: FastAPI, Python 3.11
- **Database**: MySQL 5.7
- **Cache**: Redis 7.0
- **ORM**: SQLAlchemy (异步)
- **Authentication**: JWT
- **Testing**: Pytest
- **Containerization**: Docker, Docker Compose

## 📋 系统要求

- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+ (开发环境)

## 🚦 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd demo_api
```

### 2. 部署方式选择

#### 方式一：轻量化部署（Mock模式） - 推荐用于演示和测试

无需MySQL和Redis，使用内存数据存储：

**选项A: 本地运行**
```bash
# 切换到轻量化分支
git checkout feature/lightweight-mock

# 使用Mock配置
cp .env.mock .env

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

**选项B: Docker容器运行（推荐）**
```bash
# 切换到轻量化分支
git checkout feature/lightweight-mock

# 使用Docker Compose启动
docker compose -f docker-compose.mock.yml up -d

# 查看日志
docker compose -f docker-compose.mock.yml logs -f

# 停止服务
docker compose -f docker-compose.mock.yml down
```

#### 方式二：使用Docker部署（生产模式）

```bash
# 生产环境部署（不初始化演示数据）
docker compose up --build -d

# 开发环境部署（自动初始化演示数据）
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build -d

# 查看服务状态
docker compose ps

# 查看日志
docker compose logs -f api
```

### 3. 验证部署

API将在端口9099启动，支持公网访问

- **API文档**: http://110.40.159.145:9099/docs
- **ReDoc文档**: http://110.40.159.145:9099/redoc
- **健康检查**: http://110.40.159.145:9099/health

### 4. 初始化数据（可选）

```bash
# 手动初始化演示数据
docker exec ecommerce_api python3 scripts/init_products.py
```

### 5. 运行测试

```bash
# 运行完整测试套件
python3 -m pytest tests/test_comprehensive.py -v

# 或使用内置测试脚本
python3 tests/test_comprehensive.py
```

## 📚 API文档

启动服务后，访问以下地址查看API文档：

- **Swagger UI**: http://110.40.159.145:9099/docs
- **ReDoc**: http://110.40.159.145:9099/redoc
- **OpenAPI Schema**: http://110.40.159.145:9099/api/v1/openapi.json

## 🏗 项目结构

```
demo_api/
├── app/
│   ├── api/                    # API路由
│   │   ├── deps.py            # 依赖注入
│   │   └── v1/
│   │       ├── api.py         # API路由汇总
│   │       └── endpoints/      # 各模块端点
│   ├── core/                   # 核心配置
│   │   ├── config.py          # 应用配置
│   │   ├── security.py        # 安全相关
│   │   └── redis_client.py    # Redis客户端
│   ├── dao/                    # 数据访问层
│   ├── db/                     # 数据库配置
│   ├── models/                 # SQLAlchemy模型
│   ├── schemas/                # Pydantic模式
│   └── main.py                # 应用入口
├── alembic/                    # 数据库迁移
├── docs/                       # 项目文档
│   └── deployment.md          # 部署文档
├── scripts/                    # 脚本文件
│   ├── entrypoint.sh          # 容器启动脚本
│   └── init_products.py       # 数据初始化脚本
├── tests/                      # 测试文件
│   ├── test_comprehensive.py  # 综合测试
│   └── test_unified_api.py    # 统一API测试
├── docker-compose.yml          # Docker编排配置
├── docker-compose.dev.yml      # 开发环境配置
├── Dockerfile                  # API容器配置
├── requirements.txt            # Python依赖
└── README.md                   # 项目说明
```

## 🔧 配置

### Mock模式配置（轻量化部署）

在 `.env.mock` 或 `.env` 文件中设置：

```bash
# 启用Mock模式
USE_MOCK_DB=True

# JWT配置
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 其他配置
ENVIRONMENT=development
DEBUG=True
```

### 生产模式配置

主要配置项在 `docker-compose.yml` 中设置：

```yaml
environment:
  DATABASE_URL: "mysql+aiomysql://ecommerce:password123@mysql:3306/ecommerce"
  REDIS_URL: "redis://redis:6379/0"
  SECRET_KEY: "your-secret-key-for-jwt-signing-12345"
  ALGORITHM: "HS256"
  ACCESS_TOKEN_EXPIRE_MINUTES: "30"
  INIT_DEMO_DATA: "false"  # 是否初始化演示数据
```

### 数据库

项目使用MySQL 5.7（生产模式）或内存存储（Mock模式），包含以下数据表：

- `users` - 用户信息
- `categories` - 商品分类
- `products` - 商品信息
- `orders` - 订单信息
- `order_items` - 订单项

## 🧪 测试

### 测试覆盖

测试套件包含20个综合测试，覆盖：

1. ✅ 健康检查
2. ✅ 用户注册（管理员/普通用户）
3. ✅ 用户登录
4. ✅ 商品分类管理
5. ✅ 商品管理
6. ✅ 商品搜索
7. ✅ 购物车操作
8. ✅ 订单创建和查询
9. ✅ 管理员功能
10. ✅ API文档
11. ✅ Mock模式功能验证

### 运行特定测试

```bash
# 运行单个测试
python3 -m pytest tests/test_comprehensive.py::TestECommerceAPI::test_15_get_user_orders -v

# 运行特定模块测试
python3 -m pytest tests/test_comprehensive.py -k "order" -v
```

## 🔐 认证与授权

### 🎯 快速鉴权指南

#### **预设测试账号**

为了方便测试，系统已预设以下账号：

**管理员账号:**
- 用户名: `admin`
- 密码: `admin123`
- 角色: 管理员（可访问所有功能）

**普通用户账号:**
- 用户名: `demo`
- 密码: `demo123`
- 角色: 普通用户

#### **最简单的鉴权方式 - Swagger UI**

1. 访问 http://110.40.159.145:9099/docs
2. 点击右上角的 **"Authorize"** 🔒 按钮
3. 直接输入用户名和密码：

**认证信息:**
- 用户名: `admin`
- 密码: `admin123`

4. 点击 **"Authorize"**
5. 现在可以测试所有API了！

**注意:** 系统现在使用HTTP Basic Authentication（用户名密码认证），更简单直观，无需获取和管理Token。

#### **使用命令行访问API**

```bash
# 方式一：在Swagger UI中 (推荐)
# 直接在 http://110.40.159.145:9099/docs 中输入用户名密码

# 方式二：curl命令 (HTTP Basic Auth)
curl -u admin:admin123 -X GET "http://110.40.159.145:9099/api/v1/users/me"

# 方式三：Postman/Insomnia
# Auth Type: Basic Auth
# Username: admin, Password: admin123
```

### 角色权限

- **admin**: 管理员权限，可访问所有资源
- **user**: 普通用户权限，只能访问自己的资源

### 认证说明

- 使用HTTP Basic Authentication（用户名密码认证）
- 在Swagger UI中直接输入用户名和密码即可
- 每次请求都需要提供用户名和密码
- 比JWT Token方式更简单，无需管理过期时间
- 适合开发和测试环境，方便快速验证API功能

## 📊 性能优化

### 缓存策略

- **Redis缓存**: 用户信息、商品数据、购物车数据
- **数据库优化**: 索引优化、异步ORM
- **连接池**: 数据库连接复用

### 监控

- **健康检查**: `/health` 端点
- **日志记录**: 结构化日志输出
- **错误处理**: 统一异常处理

## 🐛 故障排除

### 常见问题

1. **容器启动失败**
   ```bash
   # 查看详细日志
   docker compose logs api
   
   # 重新构建
   docker compose down
   docker compose up --build
   ```

2. **数据库连接失败**
   ```bash
   # 检查MySQL容器状态
   docker compose ps mysql
   
   # 查看MySQL日志
   docker compose logs mysql
   ```

3. **测试失败**
   ```bash
   # 确保API服务可访问
   curl http://110.40.159.145:9099/health
   
   # 重新运行失败的测试
   python3 -m pytest test_comprehensive.py::test_name -v -s
   ```

### 开发模式

开发时可以直接运行API：

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 9099
```

## 🚀 部署

### 生产环境

1. **配置优化**:
   - 使用环境变量管理敏感信息
   - 配置SSL/TLS
   - 设置适当的资源限制

2. **安全加固**:
   - 更改默认密码
   - 配置防火墙
   - 启用访问日志

3. **监控告警**:
   - 配置监控指标
   - 设置健康检查
   - 配置日志聚合

## 🤝 贡献

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📝 许可证

该项目基于 MIT 许可证开源 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 支持

如有问题或建议，请：

1. 查看文档和常见问题
2. 搜索现有的 Issues
3. 创建新的 Issue 描述问题

---

**版本**: 1.0.0  
**最后更新**: 2025-07-26  
**测试状态**: ✅ 20/20 通过