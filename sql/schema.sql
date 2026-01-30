-- MIDAS Database Schema
-- PostgreSQL 15+ (Neon compatible)

-- Categories table
CREATE TABLE IF NOT EXISTS midas_categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    type VARCHAR(20) NOT NULL CHECK (type IN ('income', 'expense', 'transfer')),
    icon VARCHAR(10) DEFAULT '📦',
    parent_id INTEGER REFERENCES midas_categories(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Main transactions table
CREATE TABLE IF NOT EXISTS midas_transactions (
    id SERIAL PRIMARY KEY,
    date DATE NOT NULL,
    description TEXT NOT NULL,
    amount DECIMAL(12, 2) NOT NULL,
    category_id INTEGER REFERENCES midas_categories(id),
    type VARCHAR(20) NOT NULL CHECK (type IN ('income', 'expense', 'transfer')),
    source VARCHAR(50) DEFAULT 'manual',
    merchant VARCHAR(200),
    notes TEXT,
    receipt_image_path TEXT,
    account_id INTEGER,
    is_recurring BOOLEAN DEFAULT FALSE,
    tags TEXT[],
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Learning rules for automatic classification
CREATE TABLE IF NOT EXISTS midas_learning_rules (
    id SERIAL PRIMARY KEY,
    merchant_pattern VARCHAR(200) NOT NULL,
    category_id INTEGER REFERENCES midas_categories(id) NOT NULL,
    confidence DECIMAL(3, 2) DEFAULT 1.0,
    times_used INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    last_used TIMESTAMP DEFAULT NOW()
);

-- Budgets per category
CREATE TABLE IF NOT EXISTS midas_budgets (
    id SERIAL PRIMARY KEY,
    category_id INTEGER REFERENCES midas_categories(id),
    amount DECIMAL(12, 2) NOT NULL,
    period VARCHAR(20) DEFAULT 'monthly' CHECK (period IN ('weekly', 'monthly', 'yearly')),
    start_date DATE,
    end_date DATE,
    alert_threshold DECIMAL(3, 2) DEFAULT 0.80,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Accounts (bank accounts, wallets, etc.)
CREATE TABLE IF NOT EXISTS midas_accounts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL CHECK (type IN ('checking', 'savings', 'credit', 'cash', 'investment', 'crypto')),
    institution VARCHAR(100),
    currency VARCHAR(3) DEFAULT 'EUR',
    current_balance DECIMAL(12, 2) DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Financial goals
CREATE TABLE IF NOT EXISTS midas_goals (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    target_amount DECIMAL(12, 2) NOT NULL,
    current_amount DECIMAL(12, 2) DEFAULT 0,
    deadline DATE,
    category_id INTEGER REFERENCES midas_categories(id),
    priority INTEGER DEFAULT 1,
    is_completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_transactions_date ON midas_transactions(date);
CREATE INDEX IF NOT EXISTS idx_transactions_category ON midas_transactions(category_id);
CREATE INDEX IF NOT EXISTS idx_transactions_type ON midas_transactions(type);
CREATE INDEX IF NOT EXISTS idx_learning_merchant ON midas_learning_rules(merchant_pattern);

-- Default categories (PT-PT)
INSERT INTO midas_categories (name, type, icon) VALUES
    -- Despesas
    ('Alimentação', 'expense', '🍽️'),
    ('Supermercado', 'expense', '🛒'),
    ('Restaurantes', 'expense', '🍕'),
    ('Transportes', 'expense', '🚗'),
    ('Combustível', 'expense', '⛽'),
    ('Saúde', 'expense', '💊'),
    ('Educação', 'expense', '📚'),
    ('Entretenimento', 'expense', '🎬'),
    ('Vestuário', 'expense', '👕'),
    ('Casa', 'expense', '🏠'),
    ('Utilities', 'expense', '💡'),
    ('Telecomunicações', 'expense', '📱'),
    ('Seguros', 'expense', '🛡️'),
    ('Impostos', 'expense', '🏛️'),
    ('Subscrições', 'expense', '📺'),
    ('Presentes', 'expense', '🎁'),
    ('Viagens', 'expense', '✈️'),
    ('Beleza', 'expense', '💅'),
    ('Animais', 'expense', '🐕'),
    ('Outros', 'expense', '📦'),
    -- Receitas
    ('Salário', 'income', '💼'),
    ('Freelance', 'income', '💻'),
    ('Investimentos', 'income', '📈')
ON CONFLICT (name) DO NOTHING;

-- Trigger to update updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS tr_transactions_updated ON midas_transactions;
CREATE TRIGGER tr_transactions_updated
    BEFORE UPDATE ON midas_transactions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();

-- View for monthly summary
CREATE OR REPLACE VIEW midas_monthly_summary AS
SELECT 
    DATE_TRUNC('month', date) as month,
    type,
    SUM(amount) as total,
    COUNT(*) as transaction_count
FROM midas_transactions
GROUP BY DATE_TRUNC('month', date), type
ORDER BY month DESC;

-- View for category breakdown (current month)
CREATE OR REPLACE VIEW midas_category_breakdown AS
SELECT 
    c.name as category,
    c.icon,
    SUM(t.amount) as total,
    COUNT(*) as transactions
FROM midas_transactions t
JOIN midas_categories c ON t.category_id = c.id
WHERE t.date >= DATE_TRUNC('month', CURRENT_DATE)
AND t.type = 'expense'
GROUP BY c.name, c.icon
ORDER BY total DESC;
