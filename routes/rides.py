from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from controllers.rides import create_ride, get_ride_by_id, search_rides
from db import get_db
from models import User
from schemas.rides import RideCreate
from utils.security import get_current_user
from controllers.rides import delete_ride

router = APIRouter(prefix="/rides")

@router.post("/", response_model=None)
async def offer_ride(user_input: RideCreate,db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await create_ride(db, user_input, current_user)


@router.get("/", response_model=None)
async def search(
    origin: str | None = None,
    destination: str | None = None,
    day: date | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await search_rides(db, origin, destination, day)


@router.get("/{ride_id}", response_model = None)
async def get_a_ride(ride_id: UUID, db: AsyncSession = Depends(get_db)):
    return await get_ride_by_id(db, ride_id)

@router.delete("/{ride_id}", response_model = None)
async def delete_a_ride(ride_id: UUID, db: AsyncSession = Depends(get_db),  current_user: User = Depends(get_current_user)):
    return await delete_ride(db, ride_id, current_user)