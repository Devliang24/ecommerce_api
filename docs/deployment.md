# 部署说明

## 数据初始化策略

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