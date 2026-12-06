from payout_db import get_all_payouts, init_db, save_payout


def calculate_php_payout(usd_amount: float, exchange_rate: float = 58.0) -> float:
    """Calculate your payout in USD into PHP. Raises value error if the amount is negative."""
    if usd_amount < 0:
        raise ValueError("Amount in USD cannot be negative.")
    return round(usd_amount * exchange_rate, 2)


def main():
    init_db()
    print("=== USD to PHP Payout Calculator ===")
    platform =  input("Enter platform (e.g., Outlier AI): ")
    usd_amount = float(input("Enter the Payout amount in USD: $"))
    payout_amount_in_peso = calculate_php_payout(usd_amount)
    print(f"{payout_amount_in_peso} PHP is the total payout amount.")

    # Save to SQLite (double-check your payout_db.py parameter order!)
    save_payout(platform, usd_amount, payout_amount_in_peso)
    print("\nSaved to database! Recent payouts:")
    for row in get_all_payouts():
        print(row)

       
if __name__ == "__main__":
    main()