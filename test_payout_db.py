from payout_db import init_db, save_payout, get_all_payouts


def test_init_db_starts_empty(tmp_path):
    # Create a temporary test database path inside pytest's disposable folder
    test_db = str(tmp_path / "test_payout.db")
    init_db(test_db)

    assert get_all_payouts(test_db) == []


def test_save_and_retrieve_multiple_payouts(tmp_path):
    test_db = str(tmp_path / "test_payouts.db")
    init_db(test_db)

    save_payout("Outlier AI", 20.0, 1160.0, db_name=test_db)
    save_payout("DataAnnotation", 50.0, 2900.0, db_name=test_db)

    records = get_all_payouts(test_db)
    assert len(records) == 2
    # Newest record ("DataAnnotation") should be first because of ORDER BY id DESC
    assert records[0][1] == "DataAnnotation"
    assert records[0][3] == 2900.0
    assert records[1][1] == "Outlier AI"