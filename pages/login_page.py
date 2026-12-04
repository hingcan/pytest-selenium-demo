from selenium.webdriver.common.by import By

from core.base_page import BasePage
from pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    path = "/"

    USERNAME = (By.CSS_SELECTOR, "[data-test='username']")
    PASSWORD = (By.CSS_SELECTOR, "[data-test='password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "[data-test='login-button']")
    ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def login(self, username: str, password: str) -> None:
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click(self.LOGIN_BUTTON)

    def login_as(self, username: str, password: str) -> InventoryPage:
        """Fluent step for the happy path: returns the next page."""
        self.login(username, password)
        return InventoryPage(self.driver).wait_loaded()

    @property
    def error_text(self) -> str:
        return self.text_of(self.ERROR)
