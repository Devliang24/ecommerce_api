import json
from datetime import datetime, date
from typing import Any


class DateTimeEncoder(json.JSONEncoder):
    """自定义JSON编码器，处理datetime对象"""
    
    def default(self, obj: Any) -> Any:
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, date):
            return obj.isoformat()
        return super().default(obj)


def safe_json_dumps(obj: Any) -> str:
    """安全的JSON序列化函数"""
    return json.dumps(obj, cls=DateTimeEncoder, ensure_ascii=False)