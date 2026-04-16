from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.role import Role
from app.models.user import User
import uuid

def create_role(db: Session, name: str):
    role_name = name.strip().upper()
    existing = db.query(Role).filter(Role.name == role_name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Role already exists")
    
    role = Role(id=str(uuid.uuid4()), name=role_name)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role

def assign_role(db: Session, user_id: str, role_name: str):
    role_name = role_name.strip().upper()
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    role = db.query(Role).filter(Role.name == role_name).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
        
    if role in user.roles:
        raise HTTPException(status_code=400, detail="User already has this role")
        
    user.roles.append(role)
    db.commit()
    return {"message": f"Assigned {role_name} to user"}

def get_user_roles(db: Session, user_id: str):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.roles

def get_user_permissions(user: User):
    PERMISSIONS_MAP = {
        "ADMIN": ["all"],
        "ANALYST": ["upload", "edit"],
        "AUDITOR": ["review"],
        "CLIENT": ["view"]
    }
    permissions = set()
    for role in user.roles:
        allowed = PERMISSIONS_MAP.get(role.name.upper(), [])
        permissions.update(allowed)
    return list(permissions)
