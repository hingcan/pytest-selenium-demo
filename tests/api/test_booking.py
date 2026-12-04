"""Reference API tests. Pattern: Arrange (fixture/builder) -> Act (client call) -> Assert."""
import uuid

import pytest

from data.builders import BookingBuilder
from models.booking import Booking, CreatedBooking

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_create_booking_returns_id_and_same_data(create_booking):
    payload = BookingBuilder().build()

    response = create_booking(payload)

    assert response.status_code == 200
    created = CreatedBooking.model_validate(response.json())  # schema check
    assert created.bookingid > 0
    assert created.booking == payload


@pytest.mark.smoke
def test_get_booking_by_id(api_client, booking):
    response = api_client.get(booking.bookingid)

    assert response.status_code == 200
    assert Booking.model_validate(response.json()) == booking.booking


@pytest.mark.regression
@pytest.mark.parametrize(
    "price, deposit",
    [(1, True), (500, False), (99999, True)],
    ids=["min-price", "no-deposit", "large-price"],
)
def test_create_booking_with_various_prices(create_booking, price, deposit):
    builder = BookingBuilder().with_price(price)
    if not deposit:
        builder = builder.without_deposit()

    response = create_booking(builder.build())

    assert response.status_code == 200
    body = response.json()["booking"]
    assert body["totalprice"] == price
    assert body["depositpaid"] is deposit


@pytest.mark.regression
def test_update_without_token_is_forbidden(api_client, booking):
    """Negative: api_client has no token cookie."""
    response = api_client.update(booking.bookingid, BookingBuilder().build())

    assert response.status_code == 403


@pytest.mark.regression
def test_get_nonexistent_booking_returns_404(api_client):
    assert api_client.get(999_999_999).status_code == 404


@pytest.mark.regression
def test_partial_update_changes_only_firstname(auth_client, booking):
    response = auth_client.partial_update(booking.bookingid, {"firstname": "Patched"})

    assert response.status_code == 200
    expected = booking.booking.model_copy(update={"firstname": "Patched"})
    assert Booking.model_validate(response.json()) == expected
    # The response could lie: check what is actually stored
    assert Booking.model_validate(auth_client.get(booking.bookingid).json()) == expected


@pytest.mark.regression
def test_delete_booking_then_get_returns_404(auth_client, booking):
    response = auth_client.delete(booking.bookingid)

    assert response.status_code == 201  # quirk of restful-booker: 201 Created on a successful DELETE
    assert auth_client.get(booking.bookingid).status_code == 404


@pytest.mark.regression
def test_filter_by_name_returns_created_booking(api_client, create_booking):
    # Unique name: the demo API is shared, other people's bookings must not match
    suffix = uuid.uuid4().hex[:8]
    payload = BookingBuilder().with_name(f"First{suffix}", f"Last{suffix}").build()
    booking_id = create_booking(payload).json()["bookingid"]

    response = api_client.list_ids(firstname=payload.firstname, lastname=payload.lastname)

    assert response.status_code == 200
    assert [item["bookingid"] for item in response.json()] == [booking_id]


@pytest.mark.regression
@pytest.mark.xfail(reason="Known bug of the demo API: invalid body returns 500 instead of 400", strict=True)
def test_create_booking_without_required_fields_returns_400(create_booking):
    response = create_booking({"firstname": "OnlyName"})

    assert response.status_code == 400
