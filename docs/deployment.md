# 部署说明

## 部署模式选择

### Mock模式（轻量化部署）

无需MySQL和Redis，使用内存数据存储，适合以下场景：
- 快速演示和POC
- 开发测试
- 轻量化部署
- 无需持久化的场景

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

#### Mock模式特点
- ✅ 无需外部依赖（MySQL/Redis）
- ✅ 内置测试数据
- ✅ 快速启动
- ✅ 支持Docker容器化部署
- ❌ 数据不持久化（重启后数据丢失）
- ❌ 不支持多实例部署

#### 容器化部署优势
- 环境一致性
- 无需本地安装Python和依赖
- 一键启动和停止
- 易于分发和部署

### 生产模式（Docker部署）

使用MySQL和Redis，支持数据持久化和高可用部署。

## 数据初始化策略（生产模式）

### 1. 环境变量控制

通过 `INIT_DEMO_DATA` 环境变量控制是否在启动时初始化演示数据：

- `INIT_DEMO_DATA=false` (默认值) - 不初始化演示数据
- `INIT_DEMO_DATA=true` - 启动时自动初始化演示数据

### 2. 部署场景

#### 开发环境
```bash
# 使用开发配置，自动初始化演示数据
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

#### 生产环境
```bash
# 使用默认配置，不初始化演示数据
docker compose up -d
```

#### 手动初始化数据
```bash
# 在容器内手动运行初始化脚本
docker exec ecommerce_api python3 scripts/init_products.py
```

### 3. 启动流程

1. 等待数据库就绪
2. 运行 Alembic 数据库迁移
3. 根据环境变量决定是否初始化演示数据
4. 启动应用服务

### 4. 注意事项

- 初始化脚本会检查数据是否已存在，避免重复插入
- 生产环境建议关闭自动初始化，通过专门的数据管理流程处理
- 开发和测试环境可以开启自动初始化，方便快速搭建环境

### 5. 自定义初始化

如需自定义初始化数据，可以修改 `scripts/init_products.py` 文件：

- 修改商品分类
- 修改商品数据
- 添加其他初始化逻辑（如用户、订单等）

## 部署模式对比

| 特性 | Mock模式 | 生产模式 |
|------|----------|----------|
| 外部依赖 | 无 | MySQL + Redis |
| 数据持久化 | ❌ | ✅ |
| 性能 | 中等 | 高 |
| 部署复杂度 | 简单 | 中等 |
| 适用场景 | 演示/测试 | 生产环境 |
| 多实例支持 | ❌ | ✅ |
| 资源占用 | 低 | 中等 |

## 切换部署模式

### 从Mock模式切换到生产模式

1. 切换到主分支
```bash
git checkout master
```

2. 设置环境变量
```bash
# .env 文件
USE_MOCK_DB=False
DATABASE_URL=mysql+aiomysql://user:pass@host:3306/db
REDIS_URL=redis://host:6379/0
```

3. 使用Docker部署
```bash
docker compose up -d
```

### 从生产模式切换到Mock模式

1. 切换到Mock分支
```bash
git checkout feature/lightweight-mock
```

2. 使用Mock配置
```bash
cp .env.mock .env
```

3. 直接启动
```bash
uvicorn app.main:app --reload
```