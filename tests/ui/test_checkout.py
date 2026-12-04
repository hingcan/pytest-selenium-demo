"""Checkout flow: login -> cart -> customer info -> overview -> complete."""
import pytest
from faker import Faker

pytestmark = pytest.mark.ui

fake = Faker()

BACKPACK = "sauce-labs-backpack"


@pytest.mark.smoke
def test_checkout_end_to_end(inventory):
    cart = inventory.add_to_cart(BACKPACK).open_cart()
    assert cart.item_names == ["Sauce Labs Backpack"]

    complete = (
        cart.checkout()
        .fill(fake.first_name(), fake.last_name(), fake.postcode())
        .continue_to_overview()
        .finish()
    )

    assert complete.header_text == "Thank you for your order!"


@pytest.mark.regression
@pytest.mark.parametrize(
    "first_name, last_name, postal_code, expected_error",
    [
        ("", "Doe", "12345", "First Name is required"),
        ("John", "", "12345", "Last Name is required"),
        ("John", "Doe", "", "Postal Code is required"),
    ],
    ids=["empty-first-name", "empty-last-name", "empty-postal-code"],
)
def test_checkout_required_fields(inventory, first_name, last_name, postal_code, expected_error):
    checkout = inventory.add_to_cart(BACKPACK).open_cart().checkout()

    checkout.fill(first_name, last_name, postal_code).submit()

    assert expected_error in checkout.error_text
