CREATE DATABASE IF NOT EXISTS reconciliation_db;
USE reconciliation_db;

CREATE TABLE IF NOT EXISTS platform_transactions (
    txn_id VARCHAR(50),
    amount DECIMAL(10, 3),
    txn_date DATE,
    type VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS bank_settlements (
    txn_id VARCHAR(50),
    amount DECIMAL(10, 3),
    settlement_date DATE
);

TRUNCATE TABLE platform_transactions;
TRUNCATE TABLE bank_settlements;

INSERT INTO platform_transactions VALUES
('T001', 100.00, '2025-01-05', 'payment'),
('T002', 200.00, '2025-01-10', 'payment'),
('T003', 150.50, '2025-01-15', 'payment'),
('T004', 300.00, '2025-01-20', 'payment'),
('T005', 250.75, '2025-01-25', 'payment'),
('T005', 250.75, '2025-01-25', 'payment'), -- duplicate
('T006', -100.00, '2025-01-18', 'refund'),
('T999', -50.00, '2025-01-28', 'refund'), -- refund without original
('T007', 100.005, '2025-01-12', 'payment'); -- rounding case

INSERT INTO bank_settlements VALUES
('T001', 100.00, '2025-01-06'),
('T002', 200.00, '2025-01-11'),
('T003', 150.50, '2025-01-16'),
('T005', 250.75, '2025-02-01'), -- next month settlement
('T006', -90.00, '2025-01-19'), -- amount mismatch
('T888', 500.00, '2025-01-22'), -- extra entry
('T007', 100.01, '2025-01-13'); -- rounding difference
