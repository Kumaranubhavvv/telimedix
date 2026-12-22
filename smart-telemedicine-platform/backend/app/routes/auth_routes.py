from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

router = APIRouter()

@router.post("/login")
async def login(
    db: AsyncSession = Depends(get_db)
):
    return {"message": "Database connected successfully"}