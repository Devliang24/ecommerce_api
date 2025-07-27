# 项目文档

## 文档结构

```
docs/
├── README.md              # 文档索引（本文件）
├── deployment.md          # 部署指南
├── development/           # 开发相关文档
│   └── projectplan.md    # 项目实施计划
└── internal/             # 内部文档
    ├── CLAUDE.md         # Claude Code 配置
    └── project_requirements.md  # 项目需求文档
```

## 快速导航

### 🚀 快速开始
- 一键启动: `./scripts/quick-start.sh`
- 健康检查: `./scripts/health-check.sh`
- 运行测试: `./scripts/test.sh`

### 📖 部署与运维
- [部署指南](./deployment.md) - 轻量化部署、接口概览、测试验证

### 🔧 开发文档
- [项目实施计划](./development/projectplan.md) - 核心版本架构、技术栈、实施成果

### 📝 内部文档
- [Claude 配置](./internal/CLAUDE.md) - Claude Code 工作流程和配置
- [项目需求](./internal/project_requirements.md) - 原始项目需求和架构设计

## API 文档

在线 API 文档在服务启动后可以通过以下地址访问：
- Swagger UI: http://localhost:9099/docs
- ReDoc: http://localhost:9099/redoc

## 相关链接

- [项目 README](../README.md)
- [源代码仓库](https://gitee.com/Disss44/ecommerce_api)