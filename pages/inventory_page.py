from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.select import Select

from core.base_page import BasePage
from pages.cart_page import CartPage


class InventoryPage(BasePage):
    path = "/inventory.html"

    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    SORT_SELECT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    ACTIVE_SORT = (By.CSS_SELECTOR, "[data-test='active-option']")

    # <option value=...> of the sort dropdown
    SORT_NAME_ASC = "az"
    SORT_NAME_DESC = "za"
    SORT_PRICE_ASC = "lohi"
    SORT_PRICE_DESC = "hilo"

    @staticmethod
    def add_button(item_slug: str):
        # e.g. "sauce-labs-backpack" -> [data-test='add-to-cart-sauce-labs-backpack']
        return By.CSS_SELECTOR, f"[data-test='add-to-cart-{item_slug}']"

    @staticmethod
    def remove_button(item_slug: str):
        return By.CSS_SELECTOR, f"[data-test='remove-{item_slug}']"

    def wait_loaded(self) -> "InventoryPage":
        self.wait.until(EC.url_contains(self.path))
        self.find(self.TITLE)
        return self

    def add_to_cart(self, item_slug: str) -> "InventoryPage":
        self.click(self.add_button(item_slug))
        # The button re-renders into "Remove" — wait for the new state instead of sleeping
        self.find(self.remove_button(item_slug))
        return self

    def sort_by(self, value: str) -> "InventoryPage":
        """Pick a sort option by its value, e.g. InventoryPage.SORT_PRICE_ASC."""
        # Read the label BEFORE selecting: React re-renders the <select> after the change,
        # so its elements go stale right after select_by_value
        option = (By.CSS_SELECTOR, f"{self.SORT_SELECT[1]} option[value='{value}']")
        label = self.driver.find_element(*option).text
        Select(self.find(self.SORT_SELECT)).select_by_value(value)
        # Wait for the re-rendered state (visible label, e.g. "Price (low to high)"), never sleep
        self.wait.until(EC.text_to_be_present_in_element(self.ACTIVE_SORT, label))
        return self

    def open_cart(self) -> CartPage:
        self.click(self.CART_LINK)
        return CartPage(self.driver).wait_loaded()

    @property
    def item_prices(self) -> list[float]:
        # "$29.99" -> 29.99
        return [float(el.text.lstrip("$")) for el in self.find_all(self.ITEM_PRICES)]

    @property
    def cart_count(self) -> int:
        return int(self.text_of(self.CART_BADGE)) if self.is_visible(self.CART_BADGE) else 0

    @property
    def item_names(self) -> list[str]:
        return [el.text for el in self.find_all(self.ITEM_NAMES)]
