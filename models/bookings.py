from models.base import BaseModel
from sqlalchemy.orm import mapped_column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import ForeignKey
from sqlalchemy import Integer, String

class Booking(BaseModel):
    __tablename__ = "bookings"

    ride_id = mapped_column(
        UUID(as_uuid = True),
        ForeignKey("rides.id", ondelete="CASCADE"),
        nullable=False
    )

    passenger_id = mapped_column(
        UUID(as_uuid= True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    seats = mapped_column(
        Integer, nullable= False, default= 1
    )

    status = mapped_column(String(100), nullable=False, default="confirmed")

