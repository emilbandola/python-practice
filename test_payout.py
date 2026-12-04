import pytest
from payout_calculator import calculate_php_payout


# --- Test for payout_calculator.py ---
def test_payout_standard_amount():
    assert calculate_php_payout(10, 58.0) == 580.0

def test_payout_zero_amount():
    assert calculate_php_payout(0, 58.0) == 0.0

def test_payout_negative_raises_error():
    with pytest.raises(ValueError):
        calculate_php_payout(-25, 58.0)