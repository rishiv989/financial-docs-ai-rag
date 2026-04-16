from app.db.base import Base
from app.db.session import engine
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Explicitly register models with Base.metadata before database generation
from app.models.user import User
from app.models.role import Role, user_roles
from app.models.document import Document

Base.metadata.create_all(bind=engine)

from app.api.routes import auth, users, roles, documents, rag
app = FastAPI(title="Financial Document AI System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(roles.router, prefix="/roles", tags=["Roles"])
app.include_router(documents.router, prefix="/documents", tags=["Documents"])
app.include_router(rag.router, prefix="/rag", tags=["RAG"])

@app.get("/")
def root():
    return {"message": "API is running 🚀"}