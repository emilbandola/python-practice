def convert_php_to_jpy(pesos: float, exchange_rate:  float = 2.65) -> float:
    """Convert PHP amount to JPY. Raises ValueError if amount is negative."""
    if pesos < 0:
        raise ValueError("Amount in PHP cannot be negative.")
    return round(pesos * exchange_rate, 2)


def main():
    print("=== PHP to JPY Currencty Converter ===")
    pesos = float(input("Enter amount in Philippine Pesos (PHP)"))
    yen = convert_php_to_jpy(pesos)
    print(f"{pesos} PHP is equal to {yen:.2f} Japanese Yen (JPY).")


if __name__ == "__main__":
    main()