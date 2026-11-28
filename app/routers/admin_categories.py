from typing import List
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import require_admin
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse, CategoryTreeNode
from app.services.category_service import CategoryService
from app.models.category import Category

router = APIRouter(prefix="/admin/categories", tags=["Admin Categories"])

@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Create a new catalog category. Requires authenticated administrator privileges.
    Enforces slug uniqueness and prevents hierarchical cycles.
    """
    category = CategoryService.create_category(db, payload)
    return category

@router.get("", response_model=List[CategoryTreeNode])
def get_categories_tree(
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Retrieve the full hierarchical category tree.
    """
    return CategoryService.get_category_tree(db)

@router.get("/{id}", response_model=CategoryResponse)
def get_category_by_id(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Retrieve a single category record by its primary key.
    """
    category = db.query(Category).filter(Category.id == id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NotFound", "message": f"Category with id {id} not found."}
        )
    return category

@router.patch("/{id}", response_model=CategoryResponse)
def update_category(
    id: int,
    payload: CategoryUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Update category content, active status, or parent hierarchy.
    Enforces that a category cannot become its own ancestor.
    """
    return CategoryService.update_category(db, id, payload)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Delete a category. Enforces RESTRICT policy: cannot delete category if associated products exist.
    """
    category = db.query(Category).filter(Category.id == id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NotFound", "message": f"Category with id {id} not found."}
        )

    if category.products:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "CategoryNotEmpty",
                "message": f"Cannot delete category '{category.name}' because {len(category.products)} products are assigned to it."
            }
        )

    db.delete(category)
    db.commit()
    return None
