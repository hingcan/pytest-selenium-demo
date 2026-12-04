"""Reference UI tests. Assertions live in tests, actions and locators live in Page Objects."""
import pytest

from config.settings import settings
from pages.login_page import LoginPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_standard_user_can_log_in(driver):
    inventory = LoginPage(driver).open().login_as("standard_user", settings.ui_password)

    assert inventory.text_of(inventory.TITLE) == "Products"
    assert len(inventory.item_names) == 6


@pytest.mark.regression
@pytest.mark.parametrize(
    "username, password, expected_error",
    [
        ("locked_out_user", settings.ui_password, "Sorry, this user has been locked out"),
        ("standard_user", "wrong_password", "Username and password do not match"),
        ("", settings.ui_password, "Username is required"),
        ("standard_user", "", "Password is required"),
    ],
    ids=["locked-user", "wrong-password", "empty-username", "empty-password"],
)
def test_login_errors(driver, username, password, expected_error):
    page = LoginPage(driver).open()

    page.login(username, password)

    assert expected_error in page.error_text


@pytest.mark.smoke
def test_add_item_to_cart_updates_badge(driver):
    inventory = LoginPage(driver).open().login_as("standard_user", settings.ui_password)

    inventory.add_to_cart("sauce-labs-backpack").add_to_cart("sauce-labs-bike-light")

    assert inventory.cart_count == 2
