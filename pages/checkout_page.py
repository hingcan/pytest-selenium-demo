"""Checkout flow: step one (customer info) -> step two (overview) -> complete."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from core.base_page import BasePage


class CheckoutInfoPage(BasePage):
    path = "/checkout-step-one.html"

    FIRST_NAME = (By.CSS_SELECTOR, "[data-test='firstName']")
    LAST_NAME = (By.CSS_SELECTOR, "[data-test='lastName']")
    POSTAL_CODE = (By.CSS_SELECTOR, "[data-test='postalCode']")
    CONTINUE = (By.CSS_SELECTOR, "[data-test='continue']")
    ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def wait_loaded(self) -> "CheckoutInfoPage":
        self.wait.until(EC.url_contains(self.path))
        self.find(self.FIRST_NAME)
        return self

    def fill(self, first_name: str, last_name: str, postal_code: str) -> "CheckoutInfoPage":
        self.type(self.FIRST_NAME, first_name)
        self.type(self.LAST_NAME, last_name)
        self.type(self.POSTAL_CODE, postal_code)
        return self

    def submit(self) -> None:
        """Click Continue and stay on the page: for negative checks."""
        self.click(self.CONTINUE)

    def continue_to_overview(self) -> "CheckoutOverviewPage":
        self.submit()
        return CheckoutOverviewPage(self.driver).wait_loaded()

    @property
    def error_text(self) -> str:
        return self.text_of(self.ERROR)


class CheckoutOverviewPage(BasePage):
    path = "/checkout-step-two.html"

    FINISH = (By.CSS_SELECTOR, "[data-test='finish']")

    def wait_loaded(self) -> "CheckoutOverviewPage":
        self.wait.until(EC.url_contains(self.path))
        self.find(self.FINISH)
        return self

    def finish(self) -> "CheckoutCompletePage":
        self.click(self.FINISH)
        return CheckoutCompletePage(self.driver).wait_loaded()


class CheckoutCompletePage(BasePage):
    path = "/checkout-complete.html"

    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")

    def wait_loaded(self) -> "CheckoutCompletePage":
        self.wait.until(EC.url_contains(self.path))
        return self

    @property
    def header_text(self) -> str:
        return self.text_of(self.COMPLETE_HEADER)
