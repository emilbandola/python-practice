import pytest

def calculate_net_php(usd: float, rate: float, fee: float = 0.0) -> float:
    if usd < 0 or rate <= 0:
        raise ValueError("USD must be >= and rate must be > 0")
    
    net = (usd  * rate) - fee
    return round(net, 2)

def test_basic_conversion():
    assert calculate_net_php(100, 58.0) == 5800.0

def test_with_fee():
    assert calculate_net_php(100, 58.0, 150) == 5650.0

def test_negative_usd_raises_error():
    with pytest.raises(ValueError):
        calculate_net_php(-10, 58.0)