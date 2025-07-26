from typing import TypeVar, Optional, Any, Dict, List
from datetime import datetime
import uuid
import json
from fastapi import Response
from fastapi.responses import JSONResponse
from app.schemas.response import (
    ApiResponse, 
    PaginatedResponse, 
    ApiError, 
    ErrorDetail,
    BusinessCode, 
    ResponseMessage
)

T = TypeVar('T')


def serialize_datetime(obj):
    """自定义日期时间序列化"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj


def safe_json_response(data: Dict[str, Any], status_code: int = 200) -> JSONResponse:
    """安全的JSON响应，处理datetime序列化"""
    # 递归处理datetime对象
    def convert_datetime(obj):
        if isinstance(obj, dict):
            return {k: convert_datetime(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_datetime(item) for item in obj]
        elif isinstance(obj, datetime):
            return obj.isoformat()
        else:
            return obj
    
    serialized_data = convert_datetime(data)
    return JSONResponse(status_code=status_code, content=serialized_data)


class ResponseHelper:
    """
    统一响应处理工具类
    """
    
    @staticmethod
    def success(
        data: Optional[T] = None,
        message: str = ResponseMessage.SUCCESS,
        code: int = BusinessCode.SUCCESS,
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        成功响应
        """
        response_data = {
            "success": True,
            "code": code,
            "message": message,
            "data": data,
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id or str(uuid.uuid4())[:8]
        }
        return response_data
    
    @staticmethod
    def created(
        data: Optional[T] = None,
        message: str = ResponseMessage.CREATED,
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        创建成功响应
        """
        return ResponseHelper.success(
            data=data, 
            message=message, 
            code=BusinessCode.CREATED,
            request_id=request_id
        )
    
    @staticmethod
    def paginated(
        items: List[T],
        total: int,
        page: int,
        page_size: int,
        message: str = ResponseMessage.SUCCESS,
        request_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        分页响应
        """
        total_pages = (total + page_size - 1) // page_size
        
        paginated_data = PaginatedResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1
        )
        
        # 手动创建字典避免Pydantic序列化问题
        paginated_dict = {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
        
        return ResponseHelper.success(
            data=paginated_dict,
            message=message,
            request_id=request_id
        )
    
    @staticmethod
    def error(
        message: str,
        code: int = BusinessCode.BUSINESS_ERROR,
        details: Optional[List[ErrorDetail]] = None,
        request_id: Optional[str] = None,
        path: Optional[str] = None
    ) -> JSONResponse:
        """
        错误响应
        """
        status_code = 200  # 统一返回200，业务状态通过code字段区分
        
        # 如果是HTTP标准错误码，使用对应的HTTP状态码
        if code in [400, 401, 403, 404, 405, 422, 500, 503]:
            status_code = code
        
        error_data = {
            "success": False,
            "code": code,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id or str(uuid.uuid4())[:8]
        }
        
        if details:
            error_data["details"] = [detail.dict() if hasattr(detail, 'dict') else detail for detail in details]
        
        if path:
            error_data["path"] = path
        
        return JSONResponse(
            status_code=status_code,
            content=error_data
        )
    
    @staticmethod
    def validation_error(
        errors: List[Dict[str, Any]],
        message: str = ResponseMessage.VALIDATION_ERROR,
        request_id: Optional[str] = None
    ) -> JSONResponse:
        """
        数据验证错误响应
        """
        details = []
        for error in errors:
            details.append(ErrorDetail(
                field=".".join(str(loc) for loc in error.get("loc", [])),
                message=error.get("msg", ""),
                code=error.get("type", "")
            ))
        
        return ResponseHelper.error(
            message=message,
            code=BusinessCode.VALIDATION_ERROR,
            details=details,
            request_id=request_id
        )
    
    @staticmethod
    def not_found(
        message: str = ResponseMessage.NOT_FOUND,
        request_id: Optional[str] = None
    ) -> JSONResponse:
        """
        资源不存在响应
        """
        return ResponseHelper.error(
            message=message,
            code=BusinessCode.NOT_FOUND,
            request_id=request_id
        )
    
    @staticmethod
    def unauthorized(
        message: str = ResponseMessage.UNAUTHORIZED,
        request_id: Optional[str] = None
    ) -> JSONResponse:
        """
        未授权响应
        """
        return ResponseHelper.error(
            message=message,
            code=BusinessCode.UNAUTHORIZED,
            request_id=request_id
        )
    
    @staticmethod
    def forbidden(
        message: str = ResponseMessage.FORBIDDEN,
        request_id: Optional[str] = None
    ) -> JSONResponse:
        """
        禁止访问响应
        """
        return ResponseHelper.error(
            message=message,
            code=BusinessCode.FORBIDDEN,
            request_id=request_id
        )
    
    @staticmethod
    def internal_error(
        message: str = ResponseMessage.INTERNAL_ERROR,
        request_id: Optional[str] = None
    ) -> JSONResponse:
        """
        服务器内部错误响应
        """
        return ResponseHelper.error(
            message=message,
            code=BusinessCode.INTERNAL_ERROR,
            request_id=request_id
        )


# 便捷的响应函数
def success_response(data: Optional[T] = None, message: str = ResponseMessage.SUCCESS) -> Dict[str, Any]:
    """成功响应简化函数"""
    return ResponseHelper.success(data=data, message=message)


def created_response(data: Optional[T] = None, message: str = ResponseMessage.CREATED) -> Dict[str, Any]:
    """创建成功响应简化函数"""
    return ResponseHelper.created(data=data, message=message)


def paginated_response(
    items: List[T], 
    total: int, 
    page: int, 
    page_size: int,
    message: str = ResponseMessage.SUCCESS
) -> Dict[str, Any]:
    """分页响应简化函数"""
    return ResponseHelper.paginated(items, total, page, page_size, message)


def error_response(message: str, code: int = BusinessCode.BUSINESS_ERROR) -> JSONResponse:
    """错误响应简化函数"""
    return ResponseHelper.error(message=message, code=code)