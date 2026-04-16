import pandas as pd
import numpy as np

def perform_reconciliation(platform_df: pd.DataFrame, bank_df: pd.DataFrame, period_month=1, period_year=2025):
    """
    Core reconciliation logic using pandas dataframes.
    Returns a dictionary of summary statistics and exception dataframes.
    """
    exceptions = {
        "missing_settlements": [],
        "extra_settlements": [],
        "amount_mismatches": [],
        "delayed_settlements": [],
        "duplicates": [],
        "refund_anomalies": [],
        "rounding_discrepancies": []
    }
    
    # 1. Duplicates
    # Find exact same txn_id appearing more than once in platform
    dup_mask = platform_df.duplicated(subset=['txn_id'], keep=False)
    if not platform_df.empty and dup_mask.any():
        exceptions["duplicates"] = platform_df[dup_mask].to_dict('records')
        
    # We drop duplicates for the purpose of matching to avoid cartesian products
    platform_unique = platform_df.drop_duplicates(subset=['txn_id'], keep='first')
        
    # 2. Refund Anomalies
    if not platform_unique.empty:
        refunds = platform_unique[platform_unique['type'] == 'refund']
        payments = platform_unique[platform_unique['type'] == 'payment']
        
        # A refund without original is a refund whose txn_id doesn't appear in payments
        # In reality, sometimes platforms use different txn_ids for refunds with a parent_id, 
        # but based on the schema, txn_id is the only link.
        # We flag any refund that lacks a corresponding payment txn_id.
        orphan_refunds = refunds[~refunds['txn_id'].isin(payments['txn_id'])]
        if not orphan_refunds.empty:
            # Let's put them in exceptions
            exceptions["refund_anomalies"] = orphan_refunds.to_dict('records')
            
    # For matching Platform to Bank, we will use txn_id. 
    # Notice that T006 is a refund (-100) and in bank it's (-90). So we match refunds as well.
    merged = pd.merge(platform_unique, bank_df, on='txn_id', how='outer', 
                      suffixes=('_platform', '_bank'))
    
    # 3. Missing Settlements (in platform, not in bank)
    missing = merged[merged['amount_bank'].isna()]
    if not missing.empty:
        exceptions["missing_settlements"] = missing[['txn_id', 'amount_platform', 'txn_date']].rename(
            columns={'amount_platform': 'amount'}).to_dict('records')
            
    # 4. Extra Settlements (in bank, not in platform)
    extra = merged[merged['amount_platform'].isna()]
    if not extra.empty:
        exceptions["extra_settlements"] = extra[['txn_id', 'amount_bank', 'settlement_date']].rename(
            columns={'amount_bank': 'amount'}).to_dict('records')
            
    # Matched records (exist in both)
    matched = merged.dropna(subset=['amount_platform', 'amount_bank']).copy()
    
    if not matched.empty:
        # Convert amounts to float for comparison if they aren't already
        matched['amount_platform'] = matched['amount_platform'].astype(float)
        matched['amount_bank'] = matched['amount_bank'].astype(float)
        
        # Calculate differences
        matched['diff'] = (matched['amount_platform'] - matched['amount_bank']).abs()
        
        # 5. Amount Mismatches (difference > 0.05, handle float issues)
        mismatch_mask = matched['diff'] > 0.05
        mismatches = matched[mismatch_mask]
        
        # 6. Rounding Discrepancies (0 < difference <= 0.05)
        rounding_mask = (matched['diff'] > 1e-5) & (matched['diff'] <= 0.05)
        rounding = matched[rounding_mask]
        
        if not mismatches.empty:
            exceptions["amount_mismatches"] = mismatches[['txn_id', 'amount_platform', 'amount_bank']].to_dict('records')
            
        if not rounding.empty:
            exceptions["rounding_discrepancies"] = rounding[['txn_id', 'amount_platform', 'amount_bank', 'diff']].to_dict('records')
            
        # 7. Delayed Settlements (cross-month)
        # Assuming the reconciliation period is January 2025.
        # Ensure dates are datetime
        matched['txn_date'] = pd.to_datetime(matched['txn_date'])
        matched['settlement_date'] = pd.to_datetime(matched['settlement_date'])
        
        # Find where settlement month/year is greater than transaction month/year 
        # (or specifically greater than Jan 2025)
        delayed_mask = (matched['settlement_date'].dt.year > matched['txn_date'].dt.year) | \
                       ((matched['settlement_date'].dt.year == matched['txn_date'].dt.year) & \
                        (matched['settlement_date'].dt.month > matched['txn_date'].dt.month))
        
        delayed = matched[delayed_mask]
        if not delayed.empty:
            exceptions["delayed_settlements"] = delayed[['txn_id', 'txn_date', 'settlement_date']].to_dict('records')


    # Summary totals
    # Total platform transaction amount (sum of all valid platform txns)
    total_platform = platform_df['amount'].astype(float).sum() if not platform_df.empty else 0.0
    
    # Total bank settlement amount
    total_bank = bank_df['amount'].astype(float).sum() if not bank_df.empty else 0.0
    
    net_difference = total_platform - total_bank

    summary = {
        "total_platform_amount": round(total_platform, 2),
        "total_bank_settlement_amount": round(total_bank, 2),
        "net_difference": round(net_difference, 2)
    }

    return {
        "summary": summary,
        "exceptions": exceptions
    }
