import os
import subprocess
import sys
import time
import httpx
import pytest
from playwright.sync_api import Page, expect

DASHBOARD_URL = "http://127.0.0.1:8001"

@pytest.fixture(scope="module", autouse=True)


def start_test_server(tmp_path_factory):
    # Create a temporary DB path
    db_path = tmp_path_factory.mktemp("ui_db") / "test_ui.db"

    # Copy current invironment variables and set PAYOUT_DB_PATH
    env = os.environ.copy()
    env["PAYOUT_DB_PATH"] = str(db_path)

    #Launch Uvicorn in the background using the exact same Python interpreter
    process = subprocess.Popen([sys.executable, "-m", "uvicorn", "api:app", "--host", "127.0.0.1", "--port", "8001"], env=env)

    for _ in range(30):
        try:
            if httpx.get(f"{DASHBOARD_URL}/health").status_code == 200:
                break
        except httpx.ConnectError:
            time.sleep(0.2)

    yield
    process.terminate()
    process.wait()

def test_dashboard_loads(page: Page):
    # Open your live local dashboard on Chromium
    page.goto(DASHBOARD_URL)

    # Verify that the word Payout appears visibly on the page
    expect(page.get_by_text("Payout", exact=False).first).to_be_visible()


def test_add_payout_via_ui(page: Page):
    page.goto(DASHBOARD_URL)

    page.fill("#platform", "Outlier Test")
    page.fill("#usd-amount", "25")
    page.get_by_role("button", name="Add Payout").click()

    #Verify Outlier Test shows up inside
    expect(page.locator("#payout-rows")).to_contain_text("Outlier Test")




