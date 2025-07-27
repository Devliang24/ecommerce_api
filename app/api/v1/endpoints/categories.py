from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps_loader import get_db, category_dao
from app.api.deps import get_current_admin_user
from app.schemas.category import CategoryCreate
from app.models.user import User
from app.core.utils import make_response

router = APIRouter()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new category.
    
    Accessible by: Admin only
    
    - **name**: unique category name
    - **description**: optional category description
    """
    # Check if category name already exists
    existing_category = await category_dao.get_by_name(db, category_data.name)
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category name already exists"
        )
    
    # Create category
    category_dict = category_data.model_dump()
    category = await category_dao.create_category(db, category_dict)
    
    return make_response(
        success=True,
        code=201,
        message="分类创建成功",
        data=category
    )


@router.get("/")
async def get_all_categories(
    db: AsyncSession = Depends(get_db)
):
    """
    Get all categories.
    
    Accessible by: Public (no authentication required)
    
    Returns all categories ordered by name.
    This endpoint is typically used for dropdown menus and navigation.
    """
    categories = await category_dao.get_all_categories(db)
    return make_response(
        success=True,
        code=200,
        message="获取分类列表成功",
        data=categories
    )


@router.get("/{category_id}")
async def get_category_by_id(
    category_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get category by ID.
    
    Accessible by: Public (no authentication required)
    """
    category = await category_dao.get_by_id(db, category_id)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    return make_response(
        success=True,
        code=200,
        message="获取分类详情成功",
        data=category
    )


