# 部署说明

## 轻量化核心版本部署

本项目是精简的电商API核心版本，包含17个核心接口，使用内存数据存储，无需外部依赖。

### 适用场景
- 快速演示和POC验证
- 核心功能测试
- 轻量化部署
- 学习和开发环境
- 无需持久化的临时场景

#### 部署步骤

1. **获取代码**
```bash
git clone <repository-url>
cd demo_api
git checkout feature/lightweight-mock
```

2. **配置环境**
```bash
cp .env.mock .env
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **启动服务**

**选项A: 直接运行**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

**选项B: 使用Docker容器化部署**
```bash
# 构建容器
docker compose -f docker-compose.mock.yml build

# 启动容器
docker compose -f docker-compose.mock.yml up -d

# 查看日志
docker compose -f docker-compose.mock.yml logs -f

# 停止容器
docker compose -f docker-compose.mock.yml down
```

#### 核心版本特点
- ✅ 无需外部依赖（MySQL/Redis）
- ✅ 17个核心接口，涵盖完整电商流程
- ✅ 内置测试数据（admin/demo用户）
- ✅ 快速启动（秒级部署）
- ✅ 支持Docker容器化部署
- ✅ 简化的架构，易于理解和扩展
- ❌ 数据不持久化（重启后数据丢失）
- ❌ 不支持多实例部署

#### 容器化部署优势
- 环境一致性
- 无需本地安装Python和依赖
- 一键启动和停止
- 易于分发和部署

## API 接口概览

本核心版本包含17个精心设计的接口：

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
- `GET /api/v1/products/search/{term}` - 搜索商品

### 🛒 购物车模块 (3个接口)
- `GET /api/v1/cart/` - 获取购物车
- `POST /api/v1/cart/items` - 添加商品到购物车
- `DELETE /api/v1/cart/items/{product_id}` - 从购物车移除商品

### 📋 订单模块 (4个接口)
- `POST /api/v1/orders/checkout` - 结账创建订单
- `GET /api/v1/orders/` - 获取用户订单列表
- `GET /api/v1/orders/{id}` - 根据ID获取订单详情
- `GET /api/v1/orders/all` - 获取所有订单 (管理员)

## 测试与验证

### 运行测试
```bash
# 启动API服务
docker compose up -d

# 运行测试
python -m pytest tests/test_api.py -v
```

### 预设账号
- **管理员**: admin / admin123
- **普通用户**: demo / demo123

## 扩展说明

此核心版本专注于电商平台的基础功能，如需扩展功能：
1. 可以基于此版本添加更多接口
2. 切换到数据库存储模式
3. 添加缓存层和高级功能