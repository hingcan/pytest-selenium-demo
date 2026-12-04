"""Product list: sorting."""
import pytest

from pages.inventory_page import InventoryPage

pytestmark = pytest.mark.ui


@pytest.mark.regression
def test_sort_by_price_low_to_high(inventory):
    inventory.sort_by(InventoryPage.SORT_PRICE_ASC)

    prices = inventory.item_prices
    assert len(prices) == 6
    assert prices == sorted(prices)
