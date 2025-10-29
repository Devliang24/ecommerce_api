# MySQL 5.7 迁移指南

本文档介绍如何将 E-commerce API 从 SQLite 迁移到 MySQL 5.7。

## 📋 前置要求

- Python 3.11+
- MySQL 5.7+
- Docker & Docker Compose（推荐使用容器部署）

## 🔄 迁移变更内容

### 1. 依赖包变更

**已移除：**
- `aiosqlite==0.20.0`

**已添加：**
- `aiomysql==0.2.0` - MySQL 异步驱动
- `PyMySQL==1.1.0` - MySQL 驱动（aiomysql 的依赖）

### 2. 配置变更

#### 环境变量（.env）

**旧配置（SQLite）：**
```bash
DATABASE_URL=sqlite+aiosqlite:///./ecommerce.db
```

**新配置（MySQL）：**
```bash
# MySQL 连接配置
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/ecommerce
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_RECYCLE=3600
DB_POOL_PRE_PING=True
DB_ECHO=False
```

### 3. 数据库连接池

新增了 MySQL 连接池配置（`app/db/session.py`）：
- `pool_size=10` - 连接池大小
- `max_overflow=20` - 最大溢出连接数
- `pool_recycle=3600` - 连接回收时间（秒）
- `pool_pre_ping=True` - 连接前 ping 检测（自动重连）
- `charset=utf8mb4` - 字符集配置

## 🚀 快速开始

### 方式一：使用 Docker Compose（推荐）

1. **启动所有服务**
```bash
docker compose up -d
```

Docker Compose 会自动：
- 启动 MySQL 5.7 容器
- 创建数据库 `ecommerce`
- 等待 MySQL 健康检查通过
- 启动 API 服务
- 自动创建数据表和种子数据

2. **查看日志**
```bash
# 查看 API 日志
docker logs -f ecommerce_api

# 查看 MySQL 日志
docker logs -f ecommerce_mysql
```

3. **访问 API**
- API 文档：http://localhost:9099/docs
- 健康检查：http://localhost:9099/health

### 方式二：本地 MySQL + Python 运行

#### 步骤 1: 安装 MySQL 5.7

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install mysql-server-5.7
```

**macOS (使用 Homebrew):**
```bash
brew install mysql@5.7
brew services start mysql@5.7
```

**Windows:**
下载并安装 MySQL 5.7 Installer：
https://dev.mysql.com/downloads/mysql/5.7.html

#### 步骤 2: 创建数据库

```bash
# 登录 MySQL
mysql -u root -p

# 执行以下 SQL
CREATE DATABASE ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit;
```

或使用提供的脚本：
```bash
mysql -u root -p < init_mysql.sql
```

#### 步骤 3: 安装 Python 依赖

```bash
# 推荐使用虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

#### 步骤 4: 配置环境变量

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env 文件，修改数据库连接信息
# DATABASE_URL=mysql+aiomysql://root:your_password@localhost:3306/ecommerce
```

#### 步骤 5: 启动应用

```bash
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

应用会自动：
- 创建数据表结构
- 插入种子数据（admin 和 demo 用户，测试商品等）

## 🔐 预设测试账号

**管理员账号：**
- 用户名：`admin`
- 密码：`admin123`

**普通用户账号：**
- 用户名：`demo`
- 密码：`demo123`

## 🔧 MySQL 配置参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| DATABASE_URL | - | MySQL 连接字符串 |
| DB_POOL_SIZE | 10 | 连接池大小 |
| DB_MAX_OVERFLOW | 20 | 最大溢出连接数 |
| DB_POOL_RECYCLE | 3600 | 连接回收时间（秒） |
| DB_POOL_PRE_PING | True | 使用前 ping 测试连接 |
| DB_ECHO | False | 是否打印 SQL 日志 |

## 📊 MySQL 连接字符串格式

```
mysql+aiomysql://用户名:密码@主机:端口/数据库名
```

示例：
```bash
# 本地连接
mysql+aiomysql://root:password@localhost:3306/ecommerce

# Docker 容器间连接
mysql+aiomysql://root:password@mysql:3306/ecommerce

# 远程连接
mysql+aiomysql://user:pass@192.168.1.100:3306/ecommerce
```

## 🛠️ 常见问题

### 1. 连接失败：Access denied

**问题：** MySQL 用户权限不足

**解决方案：**
```sql
-- 登录 MySQL
mysql -u root -p

-- 创建用户并授权
CREATE USER 'ecommerce_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON ecommerce.* TO 'ecommerce_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2. 字符集问题

**问题：** 插入中文数据乱码

**解决方案：** 确保数据库使用 `utf8mb4` 字符集
```sql
ALTER DATABASE ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 连接池耗尽

**问题：** `sqlalchemy.exc.TimeoutError: QueuePool limit exceeded`

**解决方案：** 增加连接池大小
```bash
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
```

### 4. Docker 容器无法连接 MySQL

**问题：** API 容器无法连接 MySQL 容器

**解决方案：**
```bash
# 确保 MySQL 容器健康
docker compose ps

# 查看 MySQL 日志
docker logs ecommerce_mysql

# 重启服务
docker compose down
docker compose up -d
```

## 📈 性能优化建议

### 1. 连接池配置
- 生产环境建议 `DB_POOL_SIZE=20`，`DB_MAX_OVERFLOW=40`
- 开发环境使用默认值即可

### 2. 索引优化
所有模型已包含必要索引：
- 用户表：`username`, `email`, `id`
- 商品表：`id`
- 订单表：`owner_id`, `id`
- 购物车：`owner_id`, `product_id`

### 3. 查询优化
- 使用 `pool_pre_ping=True` 避免连接失效
- 使用 `pool_recycle=3600` 定期回收连接

## 🔄 从 SQLite 数据迁移

如需从现有 SQLite 数据库迁移数据到 MySQL：

```bash
# 1. 导出 SQLite 数据为 SQL
sqlite3 ecommerce.db .dump > data.sql

# 2. 转换并导入 MySQL（需手动调整 SQL 语法差异）
# SQLite 和 MySQL 语法有差异，建议使用数据迁移工具或手动调整
```

**推荐工具：**
- [pgloader](https://github.com/dimitri/pgloader)
- [sqlalchemy-migrate](https://github.com/openstack/sqlalchemy-migrate)

## ✅ 验证迁移成功

1. **检查数据库连接**
```bash
curl http://localhost:9099/health
```

2. **登录并测试 API**
访问 http://localhost:9099/docs，使用测试账号登录

3. **查看数据表**
```bash
docker exec -it ecommerce_mysql mysql -u root -ppassword -e "USE ecommerce; SHOW TABLES;"
```

预期输出：
```
+---------------------+
| Tables_in_ecommerce |
+---------------------+
| cart_items          |
| categories          |
| order_items         |
| orders              |
| products            |
| users               |
+---------------------+
```

## 📝 技术支持

如遇问题，请检查：
1. MySQL 版本是否为 5.7+
2. Python 依赖是否正确安装
3. 环境变量配置是否正确
4. MySQL 服务是否正常运行
5. 数据库用户权限是否足够

---

**版本：** 1.0.0  
**最后更新：** 2025
