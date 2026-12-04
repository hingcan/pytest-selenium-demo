"""DTOs for the booking API. Parsing a response into a model = schema validation for free:
a missing field or a wrong type raises pydantic.ValidationError and fails the test."""
from pydantic import BaseModel


class BookingDates(BaseModel):
    checkin: str
    checkout: str


class Booking(BaseModel):
    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str | None = None


class CreatedBooking(BaseModel):
    bookingid: int
    booking: Booking
