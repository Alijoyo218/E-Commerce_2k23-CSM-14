from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryTreeNode, CategoryResponse

class CategoryService:
    @staticmethod
    def validate_no_cycles(db: Session, category_id: Optional[int], parent_id: Optional[int]) -> None:
        """
        Ensures a category cannot become its own ancestor or direct parent.
        Traverses upward from parent_id; if category_id is encountered, raises HTTP 400.
        """
        if parent_id is None:
            return

        if category_id is not None and parent_id == category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "CycleDetected", "message": "A category cannot be its own parent."}
            )

        # Check parent existence
        parent = db.query(Category).filter(Category.id == parent_id).first()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "InvalidParent", "message": f"Parent category with id {parent_id} does not exist."}
            )

        # Cycle check: traverse upward from parent
        current_id = parent.parent_id
        visited = {parent_id}
        while current_id is not None:
            if category_id is not None and current_id == category_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "error": "CycleDetected",
                        "message": f"Category hierarchy cycle detected: category {category_id} is an ancestor of proposed parent {parent_id}."
                    }
                )
            if current_id in visited:
                break
            visited.add(current_id)
            anc = db.query(Category).filter(Category.id == current_id).first()
            current_id = anc.parent_id if anc else None

    @staticmethod
    def create_category(db: Session, data: CategoryCreate) -> Category:
        # Check slug uniqueness
        existing = db.query(Category).filter(Category.slug == data.slug).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": "DuplicateSlug", "message": f"Category with slug '{data.slug}' already exists."}
            )

        CategoryService.validate_no_cycles(db, None, data.parent_id)

        category = Category(
            name=data.name,
            slug=data.slug,
            description=data.description,
            parent_id=data.parent_id,
            is_active=data.is_active
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def update_category(db: Session, category_id: int, data: CategoryUpdate) -> Category:
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Category with id {category_id} not found."}
            )

        # Check slug uniqueness if changed
        if data.slug is not None and data.slug != category.slug:
            existing = db.query(Category).filter(Category.slug == data.slug).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={"error": "DuplicateSlug", "message": f"Category with slug '{data.slug}' already exists."}
                )
            category.slug = data.slug

        if data.parent_id is not None:
            CategoryService.validate_no_cycles(db, category.id, data.parent_id)
            category.parent_id = data.parent_id

        if data.name is not None:
            category.name = data.name
        if data.description is not None:
            category.description = data.description
        if data.is_active is not None:
            category.is_active = data.is_active

        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def get_category_tree(db: Session) -> List[CategoryTreeNode]:
        """
        Builds a full hierarchical category tree.
        """
        all_categories = db.query(Category).order_by(Category.name.asc()).all()
        node_map: Dict[int, CategoryTreeNode] = {}

        for cat in all_categories:
            node_map[cat.id] = CategoryTreeNode(
                id=cat.id,
                name=cat.name,
                slug=cat.slug,
                description=cat.description,
                parent_id=cat.parent_id,
                is_active=cat.is_active,
                created_at=cat.created_at,
                updated_at=cat.updated_at,
                children=[]
            )

        root_nodes: List[CategoryTreeNode] = []
        for cat in all_categories:
            node = node_map[cat.id]
            if cat.parent_id is None or cat.parent_id not in node_map:
                root_nodes.append(node)
            else:
                node_map[cat.parent_id].children.append(node)

        return root_nodes
