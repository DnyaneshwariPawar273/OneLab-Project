import pytest
import pandas as pd
import sys
import os

# Add the parent directory to the python path so modules can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from reconciliation import perform_reconciliation

def test_reconciliation_logic():
    # Synthetic Data representing the test cases
    platform_data = [
        ('T001', 100.00, '2025-01-05', 'payment'),
        ('T002', 200.00, '2025-01-10', 'payment'),
        ('T003', 150.50, '2025-01-15', 'payment'),
        ('T004', 300.00, '2025-01-20', 'payment'),
        ('T005', 250.75, '2025-01-25', 'payment'),
        ('T005', 250.75, '2025-01-25', 'payment'), # Duplicate
        ('T006', -100.00, '2025-01-18', 'refund'),
        ('T999', -50.00, '2025-01-28', 'refund'),  # Refund without original parent
        ('T007', 100.005, '2025-01-12', 'payment') # Rounding case
    ]
    platform_df = pd.DataFrame(platform_data, columns=['txn_id', 'amount', 'txn_date', 'type'])

    bank_data = [
        ('T001', 100.00, '2025-01-06'),
        ('T002', 200.00, '2025-01-11'),
        ('T003', 150.50, '2025-01-16'),
        ('T005', 250.75, '2025-02-01'), # Delayed
        ('T006', -90.00, '2025-01-19'), # Amount Mismatch
        ('T888', 500.00, '2025-01-22'), # Extra
        ('T007', 100.01, '2025-01-13')  # Rounding
    ]
    bank_df = pd.DataFrame(bank_data, columns=['txn_id', 'amount', 'settlement_date'])

    result = perform_reconciliation(platform_df, bank_df)
    
    exceptions = result['exceptions']
    summary = result['summary']

    # 1. Test Missing Settlement (T004)
    assert any(ex['txn_id'] == 'T004' for ex in exceptions['missing_settlements']), "T004 should be missing settlement"

    # 2. Test Duplicate Transaction (T005)
    assert any(ex['txn_id'] == 'T005' for ex in exceptions['duplicates']), "T005 should be duplicate"

    # 3. Test Delayed Settlement (T005)
    assert any(ex['txn_id'] == 'T005' for ex in exceptions['delayed_settlements']), "T005 should be cross month delayed"

    # 4. Test Amount Mismatch (T006)
    assert any(ex['txn_id'] == 'T006' for ex in exceptions['amount_mismatches']), "T006 should be amount mismatch"

    # 5. Test Extra Bank Entry (T888)
    assert any(ex['txn_id'] == 'T888' for ex in exceptions['extra_settlements']), "T888 should be extra settlement"

    # 6. Test Refund Without Original (T999)
    assert any(ex['txn_id'] == 'T999' for ex in exceptions['refund_anomalies']), "T999 should be refund anomaly"

    # 7. Test Rounding Difference (T007)
    assert any(ex['txn_id'] == 'T007' for ex in exceptions['rounding_discrepancies']), "T007 should be rounding discrepancy"

    # 8. Test Summary Totals
    # Total Platform = 100 + 200 + 150.5 + 300 + 250.75 + 250.75 - 100 - 50 + 100.005 = 1202.005 -> 1202.01 (rounded)
    # Total Bank = 100 + 200 + 150.5 + 250.75 - 90 + 500 + 100.01 = 1211.26
    print("Summary:", summary)
    assert summary['net_difference'] != 0.0, "Net diff should not be zero"
