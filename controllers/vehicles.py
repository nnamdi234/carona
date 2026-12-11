from sqlalchemy.ext.asyncio import AsyncSession
from schemas.vehicles import VehicleCreate
from sqlalchemy import select
from models import Vehicle
from fastapi import HTTPException
from uuid import UUID
from models import User
from schemas.vehicles import VehicleUpdate


async def create(db: AsyncSession, user_input: VehicleCreate, current_user: User):
    # check if plate number already exists
    existing_vehicle = await db.execute(
        select(Vehicle).where(Vehicle.plate_number == user_input.plate_number)
    )

    if existing_vehicle.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=400,
            detail="Vehicle already exists"
        )

    new_vehicle = Vehicle(
        make = user_input.make,
        model = user_input.model,
        colour = user_input.colour,
        capacity = user_input.capacity,
        plate_number = user_input.plate_number,
        owner_id = current_user.id
    )

    db.add(new_vehicle)
    await db.flush()
    await db.refresh(new_vehicle)

    return {"success": True, "message": "vehicle created successfully", "data": new_vehicle}

async def get_all_vehicles(db:AsyncSession, current_user: User):
    result = await db.execute(
        select(Vehicle).where(Vehicle.owner_id == current_user.id)
    )

    vehicles = result.scalars().all()

    return {"success": True, "message": "vehicles retrieved successfully", "data": vehicles}

async def get_vehicle_by_id(db: AsyncSession, vehicle_id: UUID):

    result = await db.execute(
        select(Vehicle).where(Vehicle.id == vehicle_id)
    )

    vehicle = result.scalar_one_or_none()

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return {"success": True, "message": "vehicle retrieved successfully", "data": vehicle}


async def update_vehicle(db: AsyncSession, vehicle_id: UUID, user_input: VehicleUpdate, current_user: User):
    result = await db.execute(
        select(Vehicle).where(Vehicle.id == vehicle_id)
    )

    vehicle = result.scalar_one_or_none()

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if vehicle.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only update your own vehicle"
        )

    # only the fields the user actually sent (skip missing ones and nulls)
    update_data = user_input.model_dump(exclude_unset=True, exclude_none=True)
    for key, value in update_data.items():
        setattr(vehicle, key, value)

    await db.flush()
    await db.refresh(vehicle)

    return {"success": True, "message": "vehicle updated successfully", "data": vehicle}

async def delete_vehicle(db: AsyncSession, vehicle_id: UUID, current_user: User):
    result = await db.execute(
        select(Vehicle).where(Vehicle.id == vehicle_id)
    )

    vehicle = result.scalar_one_or_none()

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if vehicle.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only delete your own vehicle"
        )

    await db.delete(vehicle)
    await db.flush()

    return {"success": True, "message": "vehicle deleted successfully", "data": None}