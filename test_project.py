import pytest
from converter import convert_php_to_jpy
from budget_tracker import calculate_budget_summary, get_valid_amount


# --- Tests for converter.py ---
def test_convert_standard_amount():
    assert convert_php_to_jpy(1000, 2.65) == 2650.0


def test_convert_zero_amount():
    assert convert_php_to_jpy(0, 2.65) == 0.0


def test_convert_negative_raises_error():
    with pytest.raises(ValueError):
        convert_php_to_jpy(-100, 2.65)


# --- Test for budget_tracker.py ---
def test_budget_within_limit():
    sample_expenses = [
        {"item": "Fiber Internet", "amount": 1500.00},
        {"item": "Electricity", "amount": 2200.00},
    ]
    result = calculate_budget_summary(5000.00, sample_expenses)
    assert result["total_spent"] == 3700.00
    assert result["remaining"] == 1300.00
    assert result["is_over_budget"] is False


def test_budget_over_limit():
    sample_expenses = [
        {"item": "Groceries", "amount": 4500.00},
        {"item": "Rent", "amount": 3000.00},
    ]
    result = calculate_budget_summary(6000.00, sample_expenses)
    assert result["total_spent"] == 7500.00
    assert result["remaining"] == -1500.00
    assert result["is_over_budget"] is True


def test_budget_empty_expenses():
    result = calculate_budget_summary(5000, [])
    assert result["total_spent"] == 0.0
    assert result["remaining"] == 5000.00
    assert result["is_over_budget"] is False


# --- Tests for user input handling (monkeypatch) ---
def test_get_valid_amount_accepts_good_number(monkeypatch):
    # Simulate user typing "2500.50"
    monkeypatch.setattr("builtins.input", lambda _: "2500.50")
    assert get_valid_amount("Enter amount: ") == 2500.50


def test_get_valid_amount_retries_on_invalid_then_accepts(monkeypatch):
    # Simulate user typing "abc", then "-50", then finally "1200"
    simulated_inputs = iter(["abc", "-50", "1200"])
    monkeypatch.setattr("builtins.input", lambda _: next(simulated_inputs))
    assert get_valid_amount("Enter amount: ") == 1200.0