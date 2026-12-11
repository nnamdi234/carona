from datetime import date, datetime, time, timedelta, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import User, Vehicle
from models.ride import Ride
from schemas.rides import RideCreate

# Lagos is UTC+1 all year (no daylight saving)
LAGOS = timezone(timedelta(hours=1))



def format_ride(ride: Ride, driver: User, vehicle: Vehicle):

    return {
        "id": ride.id,
        "origin": ride.origin,
        "destination": ride.destination,
        "departure_time": ride.departure_time,
        "arrival_time": ride.arrival_time,
        "fare": ride.fare,
        "status": ride.status,
        "seats_offered": ride.seats_offered,
        "seats_left": ride.seats_offered,
        "driver": {
            "id": driver.id,
            "first_name": driver.first_name,
            "last_name": driver.last_name,
        },
        "vehicle": {
            "make": vehicle.make,
            "model": vehicle.model,
            "colour": vehicle.colour,
            "capacity": vehicle.capacity,
        }
    }






async def create_ride(db: AsyncSession, user_input:RideCreate, current_user:User):

    result = await db.execute(
        select(Vehicle).where(Vehicle.id == user_input.vehicle_id)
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
            detail="You can only offer rides in your own vehicle"
        )

    if user_input.seats_offered > vehicle.capacity:
        raise HTTPException(
            status_code=400,
            detail="You can't offer more seats than your vehicle has"
        )

    if user_input.departure_time <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Departure time must be in the future"
        )
    
    new_ride = Ride(
        driver_id = current_user.id,
        vehicle_id = vehicle.id,
        origin = user_input.origin.strip(),
        destination = user_input.destination.strip(),
        departure_time = user_input.departure_time,
        seats_offered = user_input.seats_offered,
        fare = user_input.fare,
        status = "scheduled"
    )

    db.add(new_ride)
    await db.flush()
    await db.refresh(new_ride)

    formatted_ride = format_ride(new_ride, current_user, vehicle)

    return {"success": True, "message": "ride created successfully", "data": formatted_ride}


async def search_rides(db: AsyncSession, origin: str | None, destination: str | None, day: date | None):
    query = (
        select(Ride, User, Vehicle)
        .join(User, Ride.driver_id == User.id)
        .join(Vehicle, Ride.vehicle_id == Vehicle.id)
        .where(Ride.status == "scheduled")
        .where(Ride.departure_time > datetime.now(timezone.utc))
    )

    if origin:
        query = query.where(Ride.origin.ilike(f"%{origin.strip()}%"))

    if destination:
        query = query.where(Ride.destination.ilike(f"%{destination.strip()}%"))

    if day:
        start = datetime.combine(day, time.min, tzinfo=LAGOS)
        end = start + timedelta(days=1)
        query = query.where(Ride.departure_time >= start, Ride.departure_time < end)

    query = query.order_by(Ride.departure_time)

    result = await db.execute(query)
    rides = [format_ride(ride, driver, vehicle) for ride, driver, vehicle in result.all()]

    return {"success": True, "message": "rides retrieved successfully", "data": rides}


async def get_ride_by_id(db: AsyncSession, ride_id: UUID):

    result = await db.execute(
        select(Ride, User, Vehicle)
        .join(User, Ride.driver_id == User.id)
        .join(Vehicle,Ride.vehicle_id == Vehicle.id)
        .where(Ride.id == ride_id)
    )
    row = result.one_or_none()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Ride not found"
        )

    ride, driver, vehicle = row
    return {"success": True, "message": "ride retrieved successfully","data":format_ride(ride, driver, vehicle)}


async def delete_ride(db: AsyncSession, ride_id: UUID, current_user: User):
    result = await db.execute(
        select(Ride).where(Ride.id == ride_id)
    )
    ride = result.scalar_one_or_none()

    if ride is None:
        raise HTTPException(
            status_code=404,
            detail="Ride not found"
        )

    if ride.driver_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You csn only delete your own ride"
        )

    await db.delete(ride)
    await db.flush()

    return {"success": True, "message":"ride deleted successfully", "data":None}