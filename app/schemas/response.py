from typing import TypeVar, Generic, Optional, Any, Dict
from pydantic import BaseModel
from datetime import datetime

T = TypeVar('T')


class ApiResponse(BaseModel, Generic[T]):
    """
    统一API响应格式
    
    企业规范：
    - success: 操作是否成功
    - code: 业务状态码
    - message: 响应消息
    - data: 响应数据
    - timestamp: 响应时间戳
    - request_id: 请求追踪ID（可选）
    """
    success: bool
    code: int
    message: str
    data: Optional[T] = None
    timestamp: datetime
    request_id: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PaginatedResponse(BaseModel, Generic[T]):
    """
    分页响应数据格式
    """
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class ErrorDetail(BaseModel):
    """
    错误详情
    """
    field: Optional[str] = None
    message: str
    code: Optional[str] = None


class ApiError(BaseModel):
    """
    统一错误响应格式
    """
    success: bool = False
    code: int
    message: str
    details: Optional[list[ErrorDetail]] = None
    timestamp: datetime
    request_id: Optional[str] = None
    path: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# 常用的业务状态码
class BusinessCode:
    """业务状态码定义"""
    # 成功状态码
    SUCCESS = 200
    CREATED = 201
    ACCEPTED = 202
    NO_CONTENT = 204
    
    # 客户端错误状态码
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    METHOD_NOT_ALLOWED = 405
    CONFLICT = 409
    VALIDATION_ERROR = 422
    
    # 服务器错误状态码
    INTERNAL_ERROR = 500
    SERVICE_UNAVAILABLE = 503
    
    # 业务错误状态码
    BUSINESS_ERROR = 1000
    USER_NOT_FOUND = 1001
    PRODUCT_NOT_FOUND = 1002
    CATEGORY_NOT_FOUND = 1003
    ORDER_NOT_FOUND = 1004
    REVIEW_NOT_FOUND = 1005
    CART_EMPTY = 1006
    INSUFFICIENT_STOCK = 1007
    DUPLICATE_USERNAME = 1008
    DUPLICATE_EMAIL = 1009
    INVALID_CREDENTIALS = 1010
    USER_INACTIVE = 1011
    PERMISSION_DENIED = 1012


# 常用响应消息
class ResponseMessage:
    """响应消息定义"""
    # 成功消息
    SUCCESS = "操作成功"
    CREATED = "创建成功"
    UPDATED = "更新成功"
    DELETED = "删除成功"
    
    # 错误消息
    BAD_REQUEST = "请求参数错误"
    UNAUTHORIZED = "未授权访问"
    FORBIDDEN = "访问被禁止"
    NOT_FOUND = "资源不存在"
    VALIDATION_ERROR = "数据验证失败"
    INTERNAL_ERROR = "服务器内部错误"
    
    # 业务错误消息
    USER_NOT_FOUND = "用户不存在"
    PRODUCT_NOT_FOUND = "商品不存在"
    CATEGORY_NOT_FOUND = "分类不存在"
    ORDER_NOT_FOUND = "订单不存在"
    REVIEW_NOT_FOUND = "评价不存在"
    CART_EMPTY = "购物车为空"
    INSUFFICIENT_STOCK = "库存不足"
    DUPLICATE_USERNAME = "用户名已存在"
    DUPLICATE_EMAIL = "邮箱已被注册"
    INVALID_CREDENTIALS = "用户名或密码错误"
    USER_INACTIVE = "用户账户已被停用"
    PERMISSION_DENIED = "权限不足"