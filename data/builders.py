"""Builder: a valid booking by default; a test overrides only the field it is about.

    BookingBuilder().with_price(0).build()
"""
from datetime import date, timedelta

from faker import Faker

from models.booking import Booking, BookingDates

fake = Faker()


class BookingBuilder:
    def __init__(self):
        checkin = date.today() + timedelta(days=7)
        self._data = {
            "firstname": fake.first_name(),
            "lastname": fake.last_name(),
            "totalprice": fake.random_int(50, 500),
            "depositpaid": True,
            "bookingdates": BookingDates(
                checkin=checkin.isoformat(),
                checkout=(checkin + timedelta(days=3)).isoformat(),
            ),
            "additionalneeds": "Breakfast",
        }

    def with_name(self, firstname: str, lastname: str) -> "BookingBuilder":
        self._data.update(firstname=firstname, lastname=lastname)
        return self

    def with_price(self, price: int) -> "BookingBuilder":
        self._data["totalprice"] = price
        return self

    def without_deposit(self) -> "BookingBuilder":
        self._data["depositpaid"] = False
        return self

    def build(self) -> Booking:
        return Booking(**self._data)
