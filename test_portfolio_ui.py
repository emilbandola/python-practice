import re
from playwright.sync_api import Page, expect


PORTFOLIO_URL = "https://emilbandola.github.io/portfolio-page/"


def test_portfolio_loads_with_the_name_heading(page: Page):
    # 1. Open your live GitHub Pages site in Chromium
    page.goto(PORTFOLIO_URL)

    # 2. Verify the page has a non-empty title
    expect(page).to_have_title(re.compile(r".+"))

    # 3. Verify your name appears visibly on the page
    expect(page.get_by_text("Emil", exact=False).first).to_be_visible()


def test_portfolio_has_github_link(page: Page):
    page.goto(PORTFOLIO_URL)

    # Verify at least one link points to your GitHub profile
    github_link = page.get_by_role("link", name="View My GitHub")
    expect(github_link).to_be_visible()