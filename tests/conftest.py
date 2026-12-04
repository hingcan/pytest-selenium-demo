"""Shared fixtures. pytest finds conftest.py automatically — no imports needed in tests."""
import allure
import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException

from api.booking_client import BookingClient
from config.settings import settings
from data.builders import BookingBuilder
from models.booking import CreatedBooking
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


# ---------- API ----------

@pytest.fixture(scope="session")
def api_client() -> BookingClient:
    """One HTTP session for the whole run (scope=session): cheap and fast."""
    return BookingClient(settings.api_base_url, settings.timeout)


@pytest.fixture(scope="session")
def auth_client() -> BookingClient:
    """Client with a token: auth happens once per session, not in every test."""
    client = BookingClient(settings.api_base_url, settings.timeout)
    response = client.auth(settings.api_user, settings.api_password)
    assert response.status_code == 200, response.text
    client.set_token(response.json()["token"])
    return client


@pytest.fixture
def booking(auth_client) -> CreatedBooking:
    """Fresh test data for every test + cleanup after it (code after yield = teardown).
    Each test owns its data -> tests are independent and can run in parallel."""
    response = auth_client.create(BookingBuilder().build())
    assert response.status_code == 200, response.text
    created = CreatedBooking.model_validate(response.json())
    yield created
    auth_client.delete(created.bookingid)


@pytest.fixture
def create_booking(auth_client):
    """Factory fixture: the test decides WHAT to create; the fixture remembers every id
    and deletes them in teardown — even if the test failed on an assert."""
    created_ids: list[int] = []

    def _create(payload):
        response = auth_client.create(payload)
        if response.status_code == 200:
            created_ids.append(response.json()["bookingid"])
        return response

    yield _create
    for booking_id in created_ids:
        auth_client.delete(booking_id)


# ---------- UI ----------

def _chrome_options() -> webdriver.ChromeOptions:
    options = webdriver.ChromeOptions()
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,900")
    # Docker / CI containers have a 64 MB /dev/shm: Chrome crashes there without this flag
    options.add_argument("--disable-dev-shm-usage")
    # Chrome's "password found in a data breach" popup blocks clicks on the demo site
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    return options


@pytest.fixture
def driver():
    """A fresh browser per test (scope=function) = no shared state between tests."""
    if settings.selenium_url:
        drv = webdriver.Remote(command_executor=settings.selenium_url, options=_chrome_options())
    else:
        drv = webdriver.Chrome(options=_chrome_options())  # Selenium Manager downloads the driver
    drv.implicitly_wait(0)  # explicit waits only — never mix implicit and explicit
    yield drv
    drv.quit()


@pytest.fixture
def inventory(driver) -> InventoryPage:
    """Logged-in standard_user on the product list: the starting point of most UI tests."""
    return LoginPage(driver).open().login_as("standard_user", settings.ui_password)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On a failed UI test, attach a screenshot and page source to the Allure report."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            # If the browser itself died, do not let the attach error hide the real failure
            try:
                allure.attach(drv.get_screenshot_as_png(), name="screenshot",
                              attachment_type=allure.attachment_type.PNG)
                allure.attach(drv.page_source, name="page_source",
                              attachment_type=allure.attachment_type.HTML)
            except WebDriverException as error:
                allure.attach(str(error), name="attach_failed",
                              attachment_type=allure.attachment_type.TEXT)
