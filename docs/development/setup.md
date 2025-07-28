# 开发环境搭建指南

## 环境要求

- Python 3.10+
- Docker & Docker Compose
- Git
- MySQL 8.0
- Redis 7.0

## 快速开始

1. 克隆项目
```bash
git clone <repository_url>
cd demo_api
```

2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate   # Windows
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 环境配置
```bash
cp .env.example .env
# 编辑 .env 文件，配置必要的环境变量
```

5. 启动开发环境
```bash
docker-compose up -d
```

6. 运行测试
```bash
pytest
```

7. 启动开发服务器
```bash
uvicorn app.main:app --reload
```

## 开发工具配置

### VS Code 配置

1. 推荐插件：
   - Python
   - Pylance
   - Python Test Explorer
   - Docker
   - REST Client

2. 工作区设置：
```json
{
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "editor.formatOnSave": true
}
```

### Git 配置

1. 配置 Git 钩子：
```bash
pre-commit install
```

2. 提交规范：
```
<type>(<scope>): <subject>

<body>

<footer>
```

## 开发流程

1. 创建功能分支
```bash
git checkout -b feature/your-feature
```

2. 开发功能
   - 遵循编码规范
   - 编写单元测试
   - 本地测试通过

3. 提交代码
```bash
git add .
git commit -m "feat: add new feature"
git push origin feature/your-feature
```

4. 创建合并请求
   - 填写 PR 模板
   - 等待代码审查
   - 解决反馈意见

## 调试技巧

1. 使用 VS Code 调试器
2. 使用 pytest 进行测试
3. 使用 FastAPI 的调试模式

## 常见问题

1. 数据库连接问题
   - 检查配置文件
   - 确认 Docker 服务状态

2. 依赖安装失败
   - 更新 pip
   - 检查 Python 版本

3. 测试失败
   - 检查测试数据
   - 确认环境变量

## 帮助和支持

- 查看项目 Wiki
- 提交 Issue
- 联系技术支持

## 相关文档

- [编码规范](./coding-standards.md)
- [测试指南](./testing.md)
- [API 文档](../api/overview.md)
