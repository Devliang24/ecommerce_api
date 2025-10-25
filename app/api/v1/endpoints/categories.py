from fastapi import APIRouter, Depends, HTTPException, status
from app.core.deps_loader import get_category_repository
from app.api.deps import get_current_admin_user
from app.schemas.category import CategoryCreate
from app.models.user import User
from app.core.utils import make_response
from app.repositories.category import CategoryRepository

router = APIRouter()

# Response examples for documentation
admin_required_responses = {
    403: {
        "description": "Forbidden - Admin role required",
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "code": 403,
                    "message": "Not enough permissions",
                    "timestamp": "2025-09-02T10:00:00.000000",
                    "request_id": "abc12345"
                }
            }
        }
    }
}


@router.post("/", status_code=status.HTTP_201_CREATED, summary="[Admin Only] Create Category", responses=admin_required_responses)
async def create_category(
    category_data: CategoryCreate,
    current_admin: User = Depends(get_current_admin_user),
    category_repo: CategoryRepository = Depends(get_category_repository),
):
    """
    Create a new category - **REQUIRES ADMIN ROLE**
    
    ⚠️ **Authorization Required**: Admin role only
    
    Regular users will receive 403 Forbidden error.
    
    **Request Body:**
    - **name**: unique category name
    - **description**: optional category description
    
    **Responses:**
    - **201**: Category created successfully
    - **403**: Forbidden - Admin role required
    - **400**: Bad request - Category name already exists
    - **401**: Unauthorized - Invalid credentials
    """
    # Check if category name already exists
    existing_category = await category_repo.get_by_name(category_data.name)
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category name already exists"
        )
    
    # Create category
    category_dict = category_data.model_dump()
    category = await category_repo.create_category(category_dict)
    
    return make_response(
        success=True,
        code=201,
        message="分类创建成功",
        data=category
    )


@router.get("/")
async def get_all_categories(
    category_repo: CategoryRepository = Depends(get_category_repository),
):
    """
    Get all categories.
    
    Accessible by: Public (no authentication required)
    
    Returns all categories ordered by name.
    This endpoint is typically used for dropdown menus and navigation.
    """
    categories = await category_repo.get_all_categories()
    return make_response(
        success=True,
        code=200,
        message="获取分类列表成功",
        data=categories
    )


@router.get("/{category_id}")
async def get_category_by_id(
    category_id: int,
    category_repo: CategoryRepository = Depends(get_category_repository),
):
    """
    Get category by ID.
    
    Accessible by: Public (no authentication required)
    """
    category = await category_repo.get_by_id(category_id)
    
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

