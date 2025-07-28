# API 概览

## 简介

本文档描述了 E-commerce API 的整体设计和使用方法。

## API 版本

当前 API 版本: v1
基础路径: `/api/v1`

## 认证方式

API 使用 JWT (JSON Web Token) 进行认证。所有的请求（除了认证相关的端点）都需要在 Header 中包含有效的 Bearer Token：

```
Authorization: Bearer <your_token>
```

## 通用格式

### 请求格式

- Content-Type: application/json
- 分页参数: page_size, page_number
- 排序参数: sort_by, order_by

### 响应格式

所有的响应都遵循以下格式：

```json
{
    "success": true,
    "data": {},
    "message": "操作成功",
    "error": null
}
```

### 错误响应

错误响应的格式如下：

```json
{
    "success": false,
    "data": null,
    "message": "操作失败",
    "error": {
        "code": "ERROR_CODE",
        "detail": "详细错误信息"
    }
}
```

## 速率限制

- 普通用户: 100 请求/分钟
- 管理员: 1000 请求/分钟

## API 分组

1. 认证服务 (/auth)
   - 用户登录
   - 令牌刷新
   - 密码重置

2. 用户管理 (/users)
   - 用户注册
   - 用户信息管理
   - 地址管理

3. 商品管理 (/products)
   - 商品列表
   - 商品详情
   - 商品搜索

4. 购物车 (/cart)
   - 购物车操作
   - 结算

5. 订单管理 (/orders)
   - 订单创建
   - 订单状态
   - 订单历史

6. 分类管理 (/categories)
   - 分类列表
   - 分类详情

## 详细文档

- [认证与授权](./auth.md)
- [用户管理](./users.md)
- [商品管理](./products.md)
- [购物车](./cart.md)
- [订单管理](./orders.md)
- [分类管理](./categories.md)

## 状态码说明

- 200: 成功
- 201: 创建成功
- 400: 请求参数错误
- 401: 未认证
- 403: 权限不足
- 404: 资源不存在
- 429: 请求过于频繁
- 500: 服务器内部错误

## 最佳实践

1. 总是检查响应的 success 字段
2. 实现错误重试机制
3. 合理使用缓存
4. 遵循 API 速率限制
