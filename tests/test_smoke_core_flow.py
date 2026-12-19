"""最小可用 UI 冒烟测试：覆盖 Toolshop 业务流 1~3。

范围：
1. 商品搜索与重置（首页）
2. 商品详情与缺货状态校验
3. 加购（数量=2）→ 购物车金额核对 → 进入结算第 2 步（不提交登录/订单）

运行方式（Chromium）：
    uv run pytest tests/test_smoke_core_flow.py --browser chromium

有头慢放（方便人眼观测，每个 Playwright 操作间隔 800ms，不改变正式回归速度）：
    uv run pytest tests/test_smoke_core_flow.py --browser chromium --headed --slowmo 800
"""

import os
import re
from decimal import Decimal

import pytest
from playwright.sync_api import Page, Playwright, expect

BASE_URL = os.getenv("BASE_URL", "http://localhost:4200").rstrip("/")


@pytest.fixture(scope="session", autouse=True)
def configure_test_id_attribute(playwright: Playwright) -> None:
    """Toolshop 前端使用 data-test 而非默认的 data-testid。"""
    playwright.selectors.set_test_id_attribute("data-test")


def _parse_price(text: str) -> Decimal:
    cleaned = re.sub(r"[^0-9.]", "", text)
    return Decimal(cleaned)


def _search_product(page: Page, keyword: str) -> None:
    page.get_by_test_id("search-query").fill(keyword)
    with page.expect_response(lambda r: "/products/search" in r.url and r.status == 200):
        page.get_by_test_id("search-submit").click()
    expect(page.get_by_test_id("search-caption")).to_contain_text(keyword)


def test_search_and_reset_products(page: Page) -> None:
    page.goto(BASE_URL, wait_until="domcontentloaded")
    expect(page.get_by_test_id("product-name").first).to_be_visible()

    _search_product(page, "Pliers")

    names = [n.strip() for n in page.get_by_test_id("product-name").all_inner_texts()]
    assert len(names) > 0, "搜索 Pliers 应至少返回一个商品"
    assert all("pliers" in n.lower() for n in names), f"搜索结果包含非匹配商品: {names}"

    with page.expect_response(lambda r: "/products" in r.url and r.status == 200):
        page.get_by_test_id("search-reset").click()

    expect(page.get_by_test_id("search-query")).to_have_value("")
    expect(page.get_by_test_id("product-name")).to_have_count(9)


def test_out_of_stock_product_cannot_be_added(page: Page) -> None:
    page.goto(BASE_URL, wait_until="domcontentloaded")
    expect(page.get_by_test_id("product-name").first).to_be_visible()

    _search_product(page, "Long Nose Pliers")
    page.locator("a.card", has_text="Long Nose Pliers").first.click()

    expect(page.get_by_test_id("product-name")).to_have_text("Long Nose Pliers")
    expect(page.get_by_test_id("out-of-stock")).to_be_visible()
    expect(page.get_by_test_id("add-to-cart")).to_be_disabled()


def test_search_detail_add_to_cart_and_checkout_entry(page: Page) -> None:
    product_name = "Combination Pliers"
    quantity = 2

    page.goto(BASE_URL, wait_until="domcontentloaded")
    expect(page.get_by_test_id("product-name").first).to_be_visible()

    _search_product(page, product_name)
    page.locator("a.card", has=page.get_by_test_id("product-name").get_by_text(product_name, exact=True)).click()

    expect(page.get_by_test_id("product-name")).to_have_text(product_name)
    unit_price_text = page.get_by_test_id("unit-price").inner_text().strip()
    unit_price = _parse_price(unit_price_text)
    assert unit_price > 0, f"商品单价应大于 0，实际: {unit_price_text}"

    expect(page.get_by_test_id("quantity")).to_have_value("1")
    page.get_by_test_id("increase-quantity").click()
    expect(page.get_by_test_id("quantity")).to_have_value(str(quantity))

    with page.expect_response(lambda r: "/carts" in r.url and r.ok):
        page.get_by_test_id("add-to-cart").click()

    expect(page.get_by_role("alert")).to_contain_text("Product added to shopping cart.")
    expect(page.get_by_test_id("cart-quantity")).to_have_text(str(quantity))

    page.get_by_test_id("nav-cart").click()
    expect(page).to_have_url(re.compile(r"/checkout$"))

    expect(page.get_by_test_id("product-title")).to_contain_text(product_name)
    expect(page.get_by_test_id("product-quantity")).to_have_value(str(quantity))

    expected_total = (unit_price * quantity).quantize(Decimal("0.01"))
    cart_price = _parse_price(page.get_by_test_id("product-price").inner_text())
    line_price = _parse_price(page.get_by_test_id("line-price").inner_text())
    cart_total = _parse_price(page.get_by_test_id("cart-total").inner_text())

    assert cart_price == unit_price, f"购物车单价 {cart_price} 与详情页单价 {unit_price} 不一致"
    assert line_price == expected_total, f"行小计 {line_price} 与预期 {expected_total} 不一致"
    assert cart_total == expected_total, f"购物车总计 {cart_total} 与预期 {expected_total} 不一致"

    page.get_by_test_id("proceed-1").click()
    expect(page.get_by_role("heading", name="Login")).to_be_visible()
    expect(page.get_by_role("tab", name="Continue as Guest")).to_be_visible()
