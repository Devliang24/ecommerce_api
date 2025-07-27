from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Category:
    """分类模型 - 轻量化版本"""
    id: int
    name: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None