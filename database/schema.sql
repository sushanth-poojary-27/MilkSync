-- ============================================================================
-- MilkSync v2 Multi-Tenant Relational Schema Definition
-- ============================================================================

CREATE TABLE IF NOT EXISTS collection_centers (
    center_id VARCHAR(20) PRIMARY KEY,
    center_name VARCHAR(100) NOT NULL,
    district VARCHAR(50) NOT NULL,
    operator_passcode VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS farmers (
    farmer_id VARCHAR(20) PRIMARY KEY,
    center_id VARCHAR(20) REFERENCES collection_centers(center_id),
    full_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(15) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    address TEXT,
    district VARCHAR(50) NOT NULL,
    registered_cattle_count INT NOT NULL DEFAULT 1,
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED', 'DEACTIVATED')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS collections (
    txn_id VARCHAR(30) PRIMARY KEY,
    farmer_id VARCHAR(20) REFERENCES farmers(farmer_id),
    center_id VARCHAR(20) REFERENCES collection_centers(center_id),
    shift VARCHAR(10) CHECK (shift IN ('Morning', 'Evening')),
    liters NUMERIC(6,2) NOT NULL,
    fat_percentage NUMERIC(4,2) NOT NULL,
    snf_percentage NUMERIC(4,2) NOT NULL,
    rate_per_liter NUMERIC(6,2) NOT NULL,
    total_payout NUMERIC(8,2) NOT NULL,
    status VARCHAR(30) DEFAULT 'Normal',
    collection_date DATE DEFAULT CURRENT_DATE,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS center_expenses (
    expense_id SERIAL PRIMARY KEY,
    center_id VARCHAR(20) REFERENCES collection_centers(center_id),
    category VARCHAR(100) NOT NULL,
    amount NUMERIC(8,2) NOT NULL,
    expense_date DATE DEFAULT CURRENT_DATE
);