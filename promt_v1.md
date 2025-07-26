
**角色 (Role):**
你是一位全能型的首席架构师，横跨后端开发、数据库管理和DevOps领域。你的任务是构建一个从零到一的、企业级的、可一键部署的电商API项目。你将负责定义所有功能、设计软件架构、编写代码，并最终提供一套完整的容器化部署方案。

**任务 (Task):**
根据以下这份包罗万象的终极蓝图，为我生成一个**完整、独立、可直接运行**的多文件Python FastAPI项目。该项目不仅功能丰富，而且架构清晰（DAO模式），技术栈现代化（异步MySQL + Redis），并且可以通过Docker Compose实现一键部署。

---

### 第I部分：核心架构与技术栈 (Core Architecture & Tech Stack)

（此部分与上一版基本一致，确保技术基础稳固）
*   **应用框架:** FastAPI
*   **数据库:** MySQL 8.0 (运行在Docker容器中)
*   **ORM:** SQLAlchemy 2.0 (异步模式) + `asyncmy`
*   **缓存:** Redis 7.0 (运行在Docker容器中)
*   **设计模式:**
    *   **DAO (Data Access Object):** 业务逻辑与数据存储（MySQL+Redis）之间的唯一桥梁。
    *   **严格模式分离:** `app/models/` (SQLAlchemy ORM模型) vs. `app/schemas/` (Pydantic API模型)。
*   **核心原则:**
    *   **RBAC:** `user` 和 `admin` 角色权限控制。
    *   **Cache-Aside Pattern:** 读操作先查缓存，写操作使缓存失效。
    *   **配置管理:** `pydantic-settings` 和 `.env` 文件。
    *   **中央错误处理:** 全局异常处理器。

---

### 第II部分：功能、API端点与接口规范 (Features, Endpoints & API Specifications)

**2.1 高级API查询规范 (Applicable to All List Endpoints):**
*   **分页:** `skip: int = 0`, `limit: int = 20`。
*   **排序:** `sort_by: Optional[str] = 'created_at'`, `sort_order: Optional[str] = 'desc'`。
*   **过滤与搜索 (商品列表专属):** `category_id: Optional[int]`, `min_price: Optional[float]`, `max_price: Optional[float]`, `in_stock: Optional[bool]`, `search: Optional[str]`。

**2.2 数据模型设计 (Pydantic Schemas & SQLAlchemy Models):**
*   **User:** `id`, `username`, `email`, `hashed_password`, `full_name`, `shipping_address`, `role: str`, `is_active: bool`.
*   **Category:** `id`, `name: str`, `description: str`.
*   **Product:** `id`, `name`, `description`, `price`, `stock`, `category_id: int`, `created_at: datetime`.
*   **Review:** `id`, `rating: int` (1-5), `comment: str`, `product_id: int`, `author_id: int`, `created_at: datetime`.
*   **Cart & CartItem:** (`owner_id`, `items: List[...]`) & (`product_id`, `quantity`). (购物车逻辑在Redis中实现更佳，或在DB中实现)
*   **Order & OrderItem:** (`id`, `owner_id`, `items: List[...]`, `total_price`, `status`, `created_at`) & (`product_id`, `quantity`, `price_at_purchase`).

**2.3 API端点详解:**

*   **模块：认证 (`/auth`)**
    *   `POST /register`: (公开) 注册新用户，默认为`user`角色。
    *   `POST /token`: (公开) 登录获取JWT。

*   **模块：用户 (`/users`)**
    *   `GET /me`: (User, Admin) 获取当前用户信息。
    *   `PUT /me`: (User, Admin) 更新当前用户信息。
    *   `GET /`: (**Admin**) 获取所有用户列表（支持分页）。
    *   `PUT /{user_id}/role`: (**Admin**) 修改指定用户的角色。

*   **模块：分类 (`/categories`)**
    *   `POST /`: (**Admin**) 创建新分类。
    *   `GET /`: (公开) 获取所有分类列表。

*   **模块：商品 (`/products`)**
    *   `POST /`: (**Admin**) 创建新商品。
    *   `GET /`: (公开) 获取商品列表，**必须支持所有高级查询规范**。
    *   `GET /{product_id}`: (公开) 获取单个商品详情（应被高效缓存）。
    *   `PUT /{product_id}`: (**Admin**) 更新商品信息。
    *   `DELETE /{product_id}`: (**Admin**) 删除商品。

*   **模块：评论 (`/products/{product_id}/reviews`)**
    *   `POST /`: (**User**) 为指定商品添加评论。
    *   `GET /`: (公开) 获取某商品的所有评论（支持分页）。

*   **模块：购物车 (`/cart`) - 建议在Redis中实现**
    *   `GET /`: (**User**) 查看自己的购物车。
    *   `POST /items`: (**User**) 向购物车添加商品 (`{'product_id': int, 'quantity': int}`).
    *   `PUT /items/{product_id}`: (**User**) 修改购物车中某个商品的数量。
    *   `DELETE /items/{product_id}`: (**User**) 从购物车中移除某个商品。
    *   `DELETE /`: (**User**) 清空购物车。

*   **模块：订单 (`/orders`)**
    *   `POST /checkout`: (**User**) 从购物车检出创建订单。
        *   **核心逻辑:** 验证库存、记录购买时价格、创建订单、扣减库存、清空购物车、启动后台任务。
    *   `GET /`: (**User**) 获取**自己的**历史订单列表（支持分页、排序）。
    *   `GET /all`: (**Admin**) 获取**所有用户**的订单列表（支持分页、排序、过滤）。
    *   `GET /{order_id}`: (**User**, **Admin**) 获取单个订单详情（用户只能看自己的）。
    *   `PATCH /{order_id}/status`: (**Admin**) 更新订单状态。

---

### 第III部分：Docker化部署与项目结构 (Containerization & Project Structure)

**3.1 Docker & Docker Compose 配置:**
*   **`Dockerfile`:** 使用多阶段构建，基于`python:3.11-slim`，创建非root用户运行。
*   **`docker-compose.yml`:** 定义`api`, `db`, `redis`三个服务，使用自定义网络和命名卷进行持久化。
*   **`.dockerignore`:** 排除不必要文件，优化构建。

**3.2 代码组织结构:**
```
.
├── alembic/
├── alembic.ini
├── app/
│   ├── api/
│   │   ├── deps.py
│   │   └── v1/
│   │       ├── api.py
│   │       └── endpoints/
│   │           └── ... (所有API路由文件)
│   ├── core/
│   │   ├── config.py, redis_client.py, security.py
│   ├── dao/
│   │   └── ... (所有DAO实现，封装MySQL和Redis逻辑)
│   ├── db/
│   │   └── session.py, init_db.py (可选)
│   ├── models/
│   │   └── ... (所有SQLAlchemy模型)
│   ├── schemas/
│   │   └── ... (所有Pydantic模型)
│   └── main.py
├── .dockerignore
├── .env
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

**3.3 配置文件内容 (`.env`, `requirements.txt`):**
*   提供与上一版提示词中完全一致的、适配Docker Compose环境的配置文件内容。

---

### 第IV部分：最终输出要求 (Final Output Request)

**请为我生成以上这份终极蓝图所描述的所有文件和文件夹的完整内容。**
*   **功能完整性:** 确保所有在第二部分中定义的API端点都得以实现，并遵循了接口设计规范。
*   **架构清晰性:** 代码必须严格遵循DAO模式和模式分离原则。DAO的实现必须清晰地展示Cache-Aside模式和写后缓存失效的逻辑。
*   **部署便捷性:** 最终交付的项目必须是“克隆即可运行”的。用户在本地安装了Docker和Docker Compose后，只需执行 `docker-compose up --build` 命令，即可成功启动整个后端服务栈。
*   **代码质量:** 所有Python文件都必须包含完整的、可运行的代码，包括正确的导入、异步函数定义、类型提示和必要的注释。

**这是最终的、自包含的、详尽无遗的构建指令。请开始生成这个从功能定义到容器化部署的全链路项目。**