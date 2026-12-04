def calculate_php_payout(usd_amount: float, exchange_rate: float = 58.0) -> float:
    """Calculate your payout in USD into PHP. Raises value error if the amount is negative."""
    if usd_amount < 0:
        raise ValueError("Amount in USD cannot be negative.")
    return round(usd_amount * exchange_rate, 2)


def main():
    print("=== USD to PHP Payout Calculator ===")
    usd_amount = float(input("Enter the Payout amount in USD: $"))
    payout_amount_in_peso = calculate_php_payout(usd_amount)
    print(f"{payout_amount_in_peso} PHP is the total payout amount.")


if __name__ == "__main__":
    main()