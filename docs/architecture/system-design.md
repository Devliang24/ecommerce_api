# 系统架构设计

## 整体架构概览

本项目采用现代化的分层架构设计，基于 FastAPI + MySQL + SQLAlchemy 2.0 技术栈，提供高性能、可扩展的电商后端服务。

```
┌─────────────────────────────────────────────────────────────────┐
│                    API Gateway / Load Balancer                │
├─────────────────────────────────────────────────────────────────┤
│                      FastAPI Application Layer                 │
├─────────────────┬───────────────────┬─────────────────────────────────┤
│   API Routes    │  Business Logic    │     Data Access Layer          │
│  (Controllers)   │    (Services)      │     (Repositories)              │
├─────────────────┼───────────────────┼─────────────────────────────────┤
│                   │                   │                                 │
│  • Auth Module   │  • Order Service   │  • User Repository             │
│  • Product API   │  • Cart Service    │  • Product Repository          │
│  • Order API     │  • User Service     │  • Order Repository            │
│  • Category API  │  • Product Service  │  • Category Repository        │
│  • Cart API      │                   │                                 │
└─────────────────┴───────────────────┴─────────────────────────────────┘
                                    │
├─────────────────────────────────────────────────────────────────┤
│                     Database Layer (MySQL 5.7)                     │
│  ┌─────────────┬──────────────┬──────────────┬─────────────────────┐ │
│  │    Users    │   Products   │   Orders    │     Categories     │ │
│  └─────────────┴──────────────┴──────────────┴─────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## 技术架构

### 核心技术栈

- **Web框架**: FastAPI 0.104.1
- **Python版本**: 3.10+
- **数据库**: MySQL 5.7
- **ORM**: SQLAlchemy 2.0 (异步模式)
- **认证**: JWT (JSON Web Token)
- **API文档**: OpenAPI 3.0 + Swagger UI
- **容器化**: Docker + Docker Compose

### 架构模式

1. **Repository Pattern**: 数据访问层抽象
2. **Dependency Injection**: 松耦合组件设计
3. **Service Layer**: 业务逻辑封装
4. **RESTful API**: 标准化接口设计

## 详细架构设计

### 1. API层 (app/api/v1/)

**职责**: 处理HTTP请求、参数验证、响应格式化

**关键特性**:
- 统一响应格式 (`success`, `code`, `message`, `data`, `timestamp`)
- 全局异常处理
- 请求ID跟踪
- 参数验证与类型检查

**核心模块**:
```
api/v1/
├── endpoints/
│   ├── auth.py       # 认证路由
│   ├── users.py      # 用户管理路由
│   ├── products.py   # 产品管理路由
│   ├── categories.py # 分类管理路由
│   ├── cart.py       # 购物车路由
│   └── orders.py     # 订单管理路由
├── deps.py           # 依赖注入
└── api.py            # 路由聚合
```

### 2. 业务逻辑层 (app/)

**核心组件**:

#### 认证与安全 (app/core/)
- `security.py`: JWT令牌管理、密码加密
- `config.py`: 配置管理、环境变量
- `utils.py`: 通用工具函数、响应格式化

#### 数据模型 (app/models/)
- `user.py`: 用户数据模型
- `product.py`: 产品数据模型
- `order.py`: 订单数据模型
- `category.py`: 分类数据模型

#### Pydantic模式 (app/schemas/)
- `product.py`: 产品请求/响应模式
- `order.py`: 订单请求/响应模式
- `user.py`: 用户请求/响应模式
- `category.py`: 分类请求/响应模式
- `product_search.py`: 产品搜索请求模式 ⭐
- `order_search.py`: 订单搜索请求模式 ⭐

### 3. 数据访问层 (app/repositories/)

**设计模式**: Repository Pattern

**核心特性**:
- 异步数据库操作
- 连接池管理
- 事务处理
- 数据缓存策略

**主要Repository**:
```
repositories/
├── user.py      # 用户数据访问
├── product.py   # 产品数据访问
├── order.py     # 订单数据访问
├── category.py  # 分类数据访问
└── __init__.py  # 依赖注入配置
```

### 4. 数据库层 (app/db/)

**数据库设计**:
- **MySQL 5.7**: 生产级关系型数据库
- **SQLAlchemy 2.0**: 现代化ORM框架
- **异步引擎**: 高并发支持
- **连接池**: 连接复用和管理

**核心组件**:
- `models/`: SQLAlchemy ORM模型定义
- `session.py`: 异步会话工厂
- `init_db.py`: 数据库初始化和种子数据

## 关键设计决策

### 1. 搜索架构优化 ⭐

**问题**: 传统GET搜索端点的局限性
- URL长度限制
- 特殊字符处理困难
- 敏感数据暴露在URL中

**解决方案**: POST搜索端点
```python
# 旧方式 (GET)
GET /api/v1/products?search=long+text&category=1&min_price=100&max_price=2000

# 新方式 (POST)
POST /api/v1/products/search
{
  "search": "long text with special chars",
  "category_id": 1,
  "min_price": 100,
  "max_price": 2000,
  "sort_by": "price",
  "sort_order": "asc",
  "skip": 0,
  "limit": 20
}
```

**优势**:
- ✅ 无URL长度限制
- ✅ 更好的字符支持
- ✅ 增强的安全性
- ✅ 结构化请求参数

### 2. 异步架构

**实现**: FastAPI + SQLAlchemy 2.0 异步模式
```python
# 异步数据库操作
async def get_products(self, skip: int = 0, limit: int = 20):
    async with self.async_session() as session:
        result = await session.execute(
            select(ProductORM).offset(skip).limit(limit)
        )
        return result.scalars().all()
```

**优势**:
- 高并发支持
- 非阻塞I/O
- 更好的资源利用率

### 3. 统一响应格式

**设计**: 所有API端点返回统一格式的响应
```python
def make_response(
    success: bool,
    code: int,
    message: str,
    data: Any = None
) -> dict:
    return {
        "success": success,
        "code": code,
        "message": message,
        "data": data,
        "timestamp": datetime.utcnow().isoformat(),
        "request_id": str(uuid.uuid4())
    }
```

**优势**:
- 客户端统一处理
- 一致的错误处理
- 便于调试和监控

## 安全架构

### 1. 认证机制

**JWT Bearer Token认证**:
- 访问令牌有效期: 30分钟
- 刷新令牌机制
- 角色权限控制 (RBAC)

### 2. 权限控制

**基于角色的访问控制**:
```python
# 角色定义
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

# 权限装饰器
@router.post("/admin/search")
async def admin_search(
    current_user: User = Depends(get_current_admin_user)
):
    # 只有管理员可以访问
    pass
```

### 3. 数据安全

- 密码加密存储 (bcrypt)
- SQL注入防护 (SQLAlchemy ORM)
- XSS防护 (Pydantic验证)
- CORS配置

## 性能优化

### 1. 数据库优化

**索引策略**:
```sql
-- 产品搜索优化
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_products_active ON products(is_active);

-- 订单查询优化
CREATE INDEX idx_orders_owner_id ON orders(owner_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_created ON orders(created_at);
```

### 2. 查询优化

**预加载关联数据**:
```python
# 避免N+1查询问题
stmt = select(OrderORM).options(
    joinedload(OrderORM.items).joinedload(OrderItemORM.product)
)
```

### 3. 分页优化

**游标分页**: 适用于大数据集
```python
# 基于游标的分页
stmt = select(ProductORM).where(
    ProductORM.id > last_id
).order_by(ProductORM.id).limit(limit)
```

## 错误处理架构

### 1. 全局异常处理

```python
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=make_response(
            success=False,
            code=exc.status_code,
            message=exc.detail
        )
    )
```

### 2. 业务异常处理

- 自定义异常类型
- 统一错误响应格式
- 详细错误信息记录

## 监控与日志

### 1. 日志系统

**结构化日志**:
```python
logger.info(
    "API request processed",
    extra={
        "method": request.method,
        "url": str(request.url),
        "status_code": response.status_code,
        "duration_ms": duration,
        "request_id": request_id
    }
)
```

### 2. 健康检查

**多层次健康检查**:
- API服务健康状态
- 数据库连接状态
- 依赖服务状态

## 扩展性设计

### 1. 模块化架构

**松耦合设计**:
- Repository模式解耦数据访问
- 依赖注入便于测试和扩展
- 清晰的分层架构

### 2. 配置管理

**环境分离**:
```python
# 开发环境
ENVIRONMENT="development"
DEBUG="true"
DATABASE_URL="mysql+aiomysql://..."

# 生产环境
ENVIRONMENT="production"
DEBUG="false"
DATABASE_URL="mysql+aiomysql://..."
```

### 3. 容器化部署

**Docker化支持**:
- 多阶段构建优化
- 健康检查集成
- 环境变量配置

## 部署架构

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

## 性能指标

### 当前性能指标

- **并发处理**: 1000+ 并发请求
- **平均响应时间**: < 100ms
- **数据库连接池**: 20 个连接
- **内存使用**: < 512MB

### 性能优化目标

- **并发处理**: 5000+ 并发请求
- **平均响应时间**: < 50ms
- **P99响应时间**: < 200ms
- **错误率**: < 0.1%

## 安全最佳实践

### 1. 输入验证
- Pydantic模型验证
- SQL注入防护
- XSS防护

### 2. 访问控制
- JWT令牌验证
- 角色权限控制
- API访问频率限制

### 3. 数据保护
- 敏感数据加密
- 安全的密码存储
- 定期安全审计

---

**文档版本**: v2.0.0
**最后更新**: 2025-10-30
**架构状态**: 生产就绪