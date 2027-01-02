# Developer & QA Automation Cheat Sheet (Emil Bandola)

My personal quick-reference guide covering everything I have learned and practiced from **Day 1 to Day 11. Whenever I forget a command or prepare for an interview, I checked here first.

---

## Day 1-7: Python Foundations, Flask & Git Basics

### 1. Python Clean Code Rules
* **Modular Functions:** Give every function one clear job (e.g., `get_valid_amount`, `calculate_budget_summary`,`display_summary`).
* **Separate Math from `input()` / `print()`:** Functions that calculate results should `return` values instead of printing them, so automated tests can verify the math.
* **Entry Point Guard:** Always wrap the program runner at the bottom so importing the file does not trigger `input()` prompts:
    ```python
    if __name__ == "__main__":
        main()
    ```
* **Input Validation:** Always wrap user numbers inside `try / except ValueError` and check for negative numbers (`if amount < 0: raise ValueError(...)).
* **Currency Formatting:** Format money cleanly to 2 decimal places with commas using f-strings: `f"PHP {amount:,.2f}"`.

### 2. Flask Web App Basics (`flask-portfolio-app`)
* **Project Structure:**
    * `app.py` -> Main Python routes (`@app.route("/")`).
    * `templates/index.html` -> HTML pages rendered via `render_template("index.html")`.
    * `static/style.css` -> Linked safely in HTML using Jinja2: `{{ url_for('static', filename='style.css)}}`.
    **Run Flask Locally:**
    ```powershell
    python app.py
    ```
### 3. Essential Git & GitHub Commands
* **Check Status & Remote Connection:**
    ```powershell
    git status
    git remote -v
    ```
* **Save & Push Code to Github (Daily Workflow):**
    ```powershell
    git add .
    git commit -m "Clear description of what I built"
    git push origin main
    ```
* **Clone an Existing GitHub Repo onto My PC:**
    ```powershell
    git clone https://github.com<rep-name>.git
    ```

---

# Day 8-10: Automated Unit Testing (`pytest`) & CI/CD

### 4. Writing & Running `pytest` Unit Tests (`test_project.py`)
* **Naming Rule:** Test files must start with `test_` and test functions must start with `def test_...`.
* **Install & Run `pytest` on Windows:**
    ```powershell
    python -m pip install --user pytest
    python -m pytest -v
    ```
* **Verify Expected Errors (`pytest.raises`):**
    ```python
    with pytest.raises(ValueError):
        convert_php_to_jpy(-100, 2.65)
    ```
* **Fake User Keyboard Input (`monkeypatch`):**
    ```python
    def test_input(monkeypatch):
        monkeypatch.setattr("builtins.input", lambda _: "2500.50")
        assert get_valid_amount("Enter amount: ") == 2500.50
    ```

### 5. GitHub Actions CI/CD (`.github/workflows/python-tests.yml`)
* **What It Does:** Automatically runs my entire `pytest` and Playwright suite on GitHub's cloud servers every time I `git push` to `main`.
* **Where to Check Results:** Open my GitHub repo -> click the **Actions** tab look for the green checkmark `✓`.

---

## Day 11: End-to-End Browser Automation (`Playwright`)

### 6. Testing Live Websites in a Real Browser (`test_portfolio_ui.py)
* **Install Playwright & Chromium:**
    ```powershell
    python -m pip install --user pytest-playwright
    python -m playwright install chromium
    ```
* **Run Browser Tests (Watch Chromium Open on Screen):**
    ```powershell
    python -m pytest test_portfolio_ui.py -v --headed
    ```
* **Core Playwright Assertions:**
    * `page.goto("https://...")` -> Navigate to a live URL.
    * `expect(page).to_have_title(re.compile(r".+"))` -> Verify the browser tab has a title.
    * `expect(page.get_by_text("Emil", exact=False).first).to_be_visible()` -> Verify text appears visibly on screen.
    * `expect(page.get_by_role("link", name="View My GitHub")).to_be_visible()` -> Verify a specific link is rendered and visible.

---

## Day 12-13: SQLite Persistence & Safe Database Testing (`tmp_path`)
* **SQLite (`sqlite3`)**: Save structured data locally in a single `.db` file (`CREATE TABLE IF NOT EXISTS`, `INSERT INTO`, `SELECT ... ORDER BY id DESC`).
* **Separation of Concerns**: Keep math in pure functions (`calculate_payout`) and put `input()`, `init_db()`, and `save_payout()` inside `main()` so unit tests never touch the database.
* **Testing Databases (`tmp_path`)**: Pass pytest's built-in `tmp_path` fixture (`tmp_path / "test_payouts.db"`) into database tests so real `.db` files stay untouched and clean.
* **`.gitignore`**: Always add `*.db` to `.gitignore` so personal/local database files never get pushed to GitHub.

---

## Day 14: FastAPI REST Endpoints & Automated API Testing
- Built `api.py` on top of `payout_calculator.py` and `payout_db.py` (Separation of Concerns):
    - `GET /health`: Health check returning JSON status.
    - `GET /payouts`: Reads SQLite rows via `get_all_payouts()` and returns labeled JSON objects.
    - `POST /payouts` (status `201`): Uses Pydantic `BaseModel` (`PayoutCreate`) to validate input (`422` on wrong data types) and catches `ValueError` (`400 Bad Request` on negative amounts) before saving to SQLite.
-Tested interactively via Swagger UI (`http://localhost:8000/docs`) using Uvicorn (`python -m uvicorn api: app --reload`).
-Built `test_api.py` using FastAPI's `TestClient` + `tmp_path` + `monkeypatch` so automated tests run against an isolated temporary database without touching `payouts.db` (19/19 tests passing).

---

## Day 15: SQL Aggregation & Path Parameters (`GET /payouts/summary` & `DELETE /payouts/{payout_id}`)
- Added `get_payout_summary()` and `delete_payout()` to `payout_db.py`:
    - Used `SELECT COUNT(*), COALESCE(SUM(usd_amount), 0.0), COALESCE(SUM(php_amount), 0.0)` so an empty database safely returns `0.0` instead of `NONE`.
    - Checked `cursor.rowcount > 0` after `DELETE FROM payouts WHERE id = ?` to confirm whether a row was actually deleted.
- Added `GET /payouts/summary` (placed above dynamic path routes) and `DELETE /payouts/{payout_id}` (`404 Not Found` if ID does not exist) to `api.py`.
- Added 3 new `TestClient` tests in `test_api.py` (22/22 automated tests passing in pytest and GitHub Actions).

---

## Day 16: Completing Full CRUD (`PUT /payouts/{payout_id}`)
- Added `update_payout()` to `payout_db.py` using SQL `UPDATE payouts SET platform = ?, usd_amount = ?, php_amount = ?, WHERE id = ?,` and checking `cursor.rowcount > 0`.
- Added `PUT /payouts/{payout_id}` to `api.py`, reusing `PayoutCreate` for validation, returning `400` on negative amounts, and `404` when the ID does not exist.
- Added 3 `PUT` tests to `test_api.py` (25/25 automated tests passing in pytest and GitHub Actions).

---

## Day 17: Full-Stack Dashboard (`index.html` + JavaScript `fetch()` + FastAPI)
- Added `GET /` in `api.py` using `FileResponse("index.html")` to serve the frontend directly from FastAPI.
- Built `index.html` with JavaScript `fetch()` calling `GET /payouts/summary`, `GET /payouts`, `POST /payouts`, and `DELETE /payouts/{id}` dynamically without page reloads.
- Debugged DOM typo (`getElementById`) using Chrome DevTools Console (`inspect`).
- Added `test_serve_dashboard()` to `test_api.py` (26/26 automated tests passing).

---

## Day 18: - End-to-End (E2E) Browser Testing & CI/CD Server Isolation
* **Playwright E2E Form Tests (`test_dashboard_ui.py`):** Used `page.fill("#id", "value")`, `page.get_by_role("button", name="Add Payout").click`, and `expect(page.locator("#payout-rows")).to_contain_text(...)` to test real user interactions in Chromium.
* **Environment Variable DB Isolation (`api.py`):** Used `os.getenv("PAYOUT_DB_PATH", "payouts.db")` so tests can point FastAPI to a temporary SQLite file without touching production data.
* **Pytest Auto-Server Fixture (`@pytest.fixture(scope="module", autouse=True)`):** Used `subprocess.Popen` + `tmp_path_factory` to boot Uvicorn automatically on port `8001` during `pytest` runs (making E2E tests pass in GitHub Actions CI/CD) and shut it down cleanly with `process.terminate()`.
* **Git Hygiene (`.gitignore`):** Saved `.gitignore` in `UTF-8` encoding (avoiding Windows `UTF-16 LE` issues) and used `git rm -r --cached __pycache__` to untrack cached files.

---

## Day 19: - Closed-Book Muscle Memory Drills
* **Exception Testing (`test_drill_1.py`):** Use `with pytest.raises(ValueError):` to test that invalid inputs raise the expected error.
* **FastAPI `TestClient` (`test_drill_2.py`):** Always instantiate `app = FastAPI()` with `()` and test routes using `client = TestClient(app)`.

---

## Day 20: - Dynamic FastAPI Path Parameters & TestClient Drills
- Added dynamic path-parameter rout `GET /multiply/{a}/{b}` in `test_drill_2.py` (`a: int, b: int` automatically parsed by FastAPI).
- Wrote 2 closed-book `TestClient` tests from scratch (`test_multiply_positive` and `test_multiply_zero`), verifying `response.status_code == 200` (attribute, no `()`) and `response.json()`.
- Command reminder on Windows: run `python -m pytest` -> **34/34 passing**.

---

## Day 21: - FastAPI 422 Validation Error Testing
- Added `test_multiply_invalid_input` in `test_drill_2.py` testing `GET /multiply/abc/5` -> `assert response.status_code == 422`.
- Verified automatic Pydantic/FastAPI type validation without manual `if` checks -> **35/35 passing**.

---

## Day 22: - FastAPI Query Parameters & Default Values
- Added query-parameter route`GET /greet` (`def greet(name: str = "Guest"):`) in `test_drill_2.py`.
- Wrote 2 closed-book `TestClient` tests from scratch (`test_greet_custom` for `/greet?name=Emil` and `test_greet_default` for `/greet` fallback) -> **37/37 passing**.

---

## Day 23: -FastAPI POST Request & Pydantic BaseModel
- Defined `Item(BaseModer)` (`name: str`, `price: float`) and `POST /items` route in `test_drill_2.py`.
- Wrote `test_create_item()` using `client.post("/items", json=...) and verified JSON response -> **38/38 passing**.

---

