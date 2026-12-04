from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from core.base_page import BasePage
from pages.checkout_page import CheckoutInfoPage


class CartPage(BasePage):
    path = "/cart.html"

    CART_LIST = (By.CSS_SELECTOR, "[data-test='cart-list']")
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    CHECKOUT_BUTTON = (By.CSS_SELECTOR, "[data-test='checkout']")

    def wait_loaded(self) -> "CartPage":
        self.wait.until(EC.url_contains(self.path))
        self.find(self.CART_LIST)
        return self

    @property
    def item_names(self) -> list[str]:
        return [el.text for el in self.find_all(self.ITEM_NAMES)]

    def checkout(self) -> CheckoutInfoPage:
        self.click(self.CHECKOUT_BUTTON)
        return CheckoutInfoPage(self.driver).wait_loaded()
