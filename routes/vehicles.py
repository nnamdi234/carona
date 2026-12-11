from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.vehicles import VehicleCreate
from db import get_db
from controllers.vehicles import create, get_all_vehicles, get_vehicle_by_id
from uuid import UUID
from utils.security import get_current_user
from models import User
from controllers.vehicles import update_vehicle
from schemas.vehicles import VehicleUpdate
from controllers.vehicles import delete_vehicle

router = APIRouter(prefix="/vehicles")

@router.post("/", response_model=None)
async def create_vehicle(user_input: VehicleCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await create(db, user_input, current_user)

@router.get("/", response_model=None)
async def get_all(db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_user)):
    return await get_all_vehicles(db, current_user)


@router.get("/{vehicle_id}", response_model=None)
async def get(vehicle_id: UUID, db: AsyncSession = Depends(get_db)):
    return await get_vehicle_by_id(db, vehicle_id)

@router.patch("/{vehicle_id}", response_model=None)
async def update(
    vehicle_id: UUID,
    user_input: VehicleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await update_vehicle(db, vehicle_id, user_input, current_user)

@router.delete("/{vehicle_id}", response_model=None)
async def delete(vehicle_id: UUID, db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_user)):
    return await delete_vehicle(db, vehicle_id, current_user)