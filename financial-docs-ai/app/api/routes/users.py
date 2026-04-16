from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def users_root():
    return {"message": "Users route working"}
