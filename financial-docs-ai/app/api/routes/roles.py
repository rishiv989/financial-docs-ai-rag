from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, require_roles
from app.schemas.role import RoleCreate, RoleAssign, RoleResponse
from app.services.role_service import create_role, assign_role, get_user_roles, get_user_permissions
from app.models.user import User

router = APIRouter()

@router.post("/create", response_model=RoleResponse)
def create_new_role(role: RoleCreate, db: Session = Depends(get_db), current_user: User = Depends(require_roles(["ADMIN"]))):
    """Create a new role structure in the system. Strictly isolated to existing ADMIN personnel."""
    return create_role(db, role.name)

@router.post("/assign")
def assign_role_to_user(assignment: RoleAssign, db: Session = Depends(get_db), current_user: User = Depends(require_roles(["ADMIN"]))):
    """Assign an existing role mapping to an existing user."""
    return assign_role(db, assignment.user_id, assignment.role_name)

@router.get("/user/{user_id}", response_model=list[RoleResponse])
def get_roles_for_user(user_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Fetch roles linked to a specific user id."""
    return get_user_roles(db, user_id)

@router.get("/permissions/{user_id}")
def get_permissions_for_user(user_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Convert roles to effective permissions tree."""
    from app.models.user import User as DbUser
    target_user = db.query(DbUser).filter(DbUser.id == user_id).first()
    if not target_user:
        return {"permissions": []}
    return {"permissions": get_user_permissions(target_user)}