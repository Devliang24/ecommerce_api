# 部署说明

## 现代化电商API部署指南

本项目是一个现代化的电商后端API系统，基于 FastAPI + MySQL 架构构建，支持高级搜索功能和完整的电商业务流程。

### 🚀 核心特性

- ✅ **现代化架构**: FastAPI + MySQL 5.7 + SQLAlchemy 2.0
- ✅ **高级搜索**: POST搜索端点，支持复杂过滤和长搜索词
- ✅ **安全认证**: JWT Bearer Token + RBAC权限控制
- ✅ **容器化部署**: Docker Compose 一键部署
- ✅ **完整功能**: 涵盖用户、商品、购物车、订单等核心业务
- ✅ **生产就绪**: 包含健康检查、日志记录、错误处理

## 📋 部署前置要求

### 系统要求

- **操作系统**: Linux, macOS, Windows (支持Docker)
- **内存**: 最少 1GB RAM
- **磁盘**: 最少 2GB 可用空间
- **网络**: 稳定的互联网连接

### 软件要求

- **Docker**: 20.10+
- **Docker Compose**: 2.0+

**或**

- **Python**: 3.10+
- **MySQL**: 5.7+ (如果不使用Docker)

## 🐳 Docker Compose 部署 (推荐)

### 1. 获取代码

```bash
git clone <repository-url>
cd ecommerce_api
git checkout feature/lightweight-mock
```

### 2. 环境配置

```bash
# 复制环境配置文件
cp .env.example .env

# 编辑配置文件 (可选)
nano .env
```

**关键配置项:**
```bash
# JWT密钥 - 生产环境请更改
SECRET_KEY="your-secret-key-here-change-in-production"

# 数据库配置
DATABASE_URL="mysql+aiomysql://ecommerce_user:ecommerce_pass@mysql:3306/ecommerce_db"

# API设置
PROJECT_NAME="E-commerce API"
VERSION="1.0.0"
ENVIRONMENT="development"
API_V1_STR="/api/v1"
```

### 3. 启动服务

```bash
# 构建并启动所有服务
docker compose up -d

# 查看服务状态
docker compose ps

# 查看日志
docker compose logs -f
```

### 4. 验证部署

```bash
# 检查服务健康状态
curl http://localhost:9099/health

# 预期响应:
# {
#   "success": true,
#   "code": 200,
#   "message": "服务健康状态正常",
#   "data": {
#     "status": "healthy",
#     "service": "E-commerce API (MySQL)",
#     "version": "1.0.0",
#     "environment": "development",
#     "database": "mysql",
#     "timestamp": "2025-10-30T04:40:00.000000"
#   }
# }
```

### 5. 访问服务

- **API 服务**: http://localhost:9099
- **Swagger 文档**: http://localhost:9099/docs
- **ReDoc 文档**: http://localhost:9099/redoc
- **MySQL 数据库**: localhost:8020 (用户: ecommerce_user)

## 🛠️ 本地开发部署

### 1. 环境准备

```bash
# 安装Python依赖
pip install -r requirements.txt

# 安装MySQL (Ubuntu/Debian)
sudo apt update
sudo apt install mysql-server

# 或使用Docker运行MySQL
docker run -d \
  --name mysql-dev \
  -e MYSQL_ROOT_PASSWORD=rootpass \
  -e MYSQL_DATABASE=ecommerce_db \
  -e MYSQL_USER=ecommerce_user \
  -e MYSQL_PASSWORD=ecommerce_pass \
  -p 3306:3306 \
  mysql:5.7
```

### 2. 配置数据库

```bash
# 登录MySQL
mysql -u root -p

# 创建数据库和用户
CREATE DATABASE ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ecommerce_user'@'localhost' IDENTIFIED BY 'ecommerce_pass';
GRANT ALL PRIVILEGES ON ecommerce_db.* TO 'ecommerce_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. 配置环境

```bash
# 更新.env文件中的数据库连接
DATABASE_URL="mysql+aiomysql://ecommerce_user:ecommerce_pass@localhost:3306/ecommerce_db"
```

### 4. 启动服务

```bash
# 启动开发服务器
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

## 🔧 高级部署配置

### 生产环境配置

**生产环境.env示例:**
```bash
# 安全设置
SECRET_KEY="very-strong-secret-key-change-me-in-production"
ENVIRONMENT="production"
DEBUG="false"

# 数据库配置
DATABASE_URL="mysql+aiomysql://user:password@db-host:3306/ecommerce_db"

# CORS设置
BACKEND_CORS_ORIGINS=["https://yourdomain.com","https://app.yourdomain.com"]

# API配置
API_V1_STR="/api/v1"
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
```

### Docker Compose 生产配置

**docker-compose.prod.yml:**
```yaml
version: '3.8'

services:
  api:
    build: .
    restart: unless-stopped
    ports:
      - "9099:9099"
    environment:
      - ENVIRONMENT=production
      - DATABASE_URL=mysql+aiomysql://user:password@mysql:3306/ecommerce_db
    depends_on:
      - mysql
    volumes:
      - ./logs:/app/logs

  mysql:
    image: mysql:5.7
    restart: unless-stopped
    environment:
      - MYSQL_ROOT_PASSWORD=secure_root_password
      - MYSQL_DATABASE=ecommerce_db
      - MYSQL_USER=ecommerce_user
      - MYSQL_PASSWORD=secure_user_password
    volumes:
      - mysql_data:/var/lib/mysql
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "3306:3306"

  nginx:
    image: nginx:alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - api

volumes:
  mysql_data:
```

### 健康检查配置

**docker-compose.yml 健康检查:**
```yaml
services:
  api:
    build: .
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9099/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

## 📊 API端点概览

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

### 📦 商品管理 (新增POST搜索)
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

### 📋 订单管理 (新增POST搜索)
- `POST /api/v1/orders/search` - 订单搜索 ⭐
- `POST /api/v1/orders/admin/search` - 管理员订单搜索 ⭐
- `POST /api/v1/orders/` - 创建订单
- `POST /api/v1/orders/checkout` - 结账购物车 (兼容路由)
- `GET /api/v1/orders/{order_id}` - 获取订单详情

### 🔧 系统端点 (非 API v1)
- `GET /health` - 健康检查端点
- `GET /` - 根端点，显示API信息
- `GET /test-error` - 测试错误端点 (仅开发环境)
- `GET /debug/info` - 调试信息端点 (仅开发环境)

## 🧪 测试与验证

### 运行测试套件

```bash
# 等待服务启动完成
sleep 30

# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试组
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_products.py -v
python -m pytest tests/test_post_search.py -v
```

### 手动测试示例

```bash
# 1. 用户登录获取Token
TOKEN=$(curl -s -X POST http://localhost:9099/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"demo","password":"demo123"}' | \
  python -c "import sys,json; print(json.load(sys.stdin)['data']['access_token'])")

# 2. 测试高级产品搜索
curl -X POST http://localhost:9099/api/v1/products/search \
  -H "Content-Type: application/json" \
  -d '{
    "search": "phone",
    "min_price": 100,
    "max_price": 2000,
    "limit": 10
  }'

# 3. 测试订单搜索
curl -X POST http://localhost:9099/api/v1/orders/search \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "skip": 0,
    "limit": 10,
    "sort_by": "created_at",
    "sort_order": "desc"
  }'
```

### 预设测试账户

| 用户名 | 密码 | 角色 | 权限 |
|--------|------|------|------|
| admin | admin123 | admin | 所有权限 |
| demo | demo123 | user | 用户权限 |

## 🔍 故障排除

### 常见问题

**1. 服务无法启动**
```bash
# 检查端口占用
netstat -tlnp | grep :9099

# 检查Docker状态
docker compose logs api
```

**2. 数据库连接失败**
```bash
# 检查MySQL容器状态
docker compose logs mysql

# 检查网络连接
docker compose exec api ping mysql
```

**3. 认证失败**
```bash
# 验证JWT密钥配置
grep SECRET_KEY .env

# 检查用户数据
docker compose exec mysql mysql -u ecommerce_user -p ecommerce_db -e "SELECT username, role FROM users;"
```

### 日志查看

```bash
# 实时查看API日志
docker compose logs -f api

# 查看MySQL日志
docker compose logs -f mysql

# 查看容器资源使用
docker stats
```

## 🔒 安全建议

### 生产环境安全配置

1. **更改默认密钥**
   ```bash
   # 生成强密钥
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **数据库安全**
   - 使用强密码
   - 限制网络访问
   - 定期备份数据

3. **网络安全**
   - 配置防火墙规则
   - 使用HTTPS (Nginx + SSL证书)
   - 限制API访问频率

4. **监控告警**
   - 设置健康检查监控
   - 配置日志轮转
   - 设置错误告警

## 📈 性能优化

### 数据库优化

```sql
-- 添加索引优化查询
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_created ON orders(created_at);
```

### 缓存策略

- **Redis集成**: 为频繁查询添加缓存层
- **查询优化**: 使用数据库连接池
- **API缓存**: 在Nginx层面添加缓存

### 扩展方案

- **负载均衡**: 多实例部署
- **读写分离**: 主从数据库配置
- **微服务**: 按业务域拆分服务

---

**文档版本**: v2.0.0
**最后更新**: 2025-10-30
**维护状态**: 活跃维护