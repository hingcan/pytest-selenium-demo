"""Booking API client: one method per endpoint. Returns raw Response, so tests can check
status codes for both positive and negative cases."""
import requests

from core.base_client import BaseClient
from models.booking import Booking


class BookingClient(BaseClient):
    def auth(self, username: str, password: str) -> requests.Response:
        return self.request("POST", "/auth", json={"username": username, "password": password})

    def set_token(self, token: str) -> None:
        # restful-booker expects the token as a cookie for PUT / PATCH / DELETE
        self.session.cookies.set("token", token)

    def list_ids(self, **filters) -> requests.Response:
        return self.request("GET", "/booking", params=filters)

    def get(self, booking_id: int) -> requests.Response:
        return self.request("GET", f"/booking/{booking_id}")

    def create(self, booking: Booking | dict) -> requests.Response:
        body = booking.model_dump() if isinstance(booking, Booking) else booking
        return self.request("POST", "/booking", json=body)

    def update(self, booking_id: int, booking: Booking) -> requests.Response:
        return self.request("PUT", f"/booking/{booking_id}", json=booking.model_dump())

    def partial_update(self, booking_id: int, fields: dict) -> requests.Response:
        """PATCH: send only the fields to change, the rest stays as it was."""
        return self.request("PATCH", f"/booking/{booking_id}", json=fields)

    def delete(self, booking_id: int) -> requests.Response:
        return self.request("DELETE", f"/booking/{booking_id}")
