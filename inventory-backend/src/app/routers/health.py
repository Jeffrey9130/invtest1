from fastapi import APIRouter, Depends
from app.models import User
from app.auth import get_current_user
from app.health import calculate_warehouse_health

router = APIRouter(prefix="/api/health", tags=["health"])

@router.get("/warehouse", response_model=list)
async def get_warehouse_health(current_user: User = Depends(get_current_user)):
    health_data = calculate_warehouse_health()
    return [h.model_dump() for h in health_data]
