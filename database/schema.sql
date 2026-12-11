
-- ============================================
-- WM9QF-15 Programming for Artificial Intelligence
-- Supermarket Basket Analytics System
-- SQLite Database Schema
-- ============================================

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;


-- ============================================
-- 1. Members Table
-- ============================================

CREATE TABLE IF NOT EXISTS members (
    member_id INTEGER PRIMARY KEY,
    member_number INTEGER NOT NULL UNIQUE
);


-- ============================================
-- 2. Items Table
-- ============================================

CREATE TABLE IF NOT EXISTS items (
    item_id INTEGER PRIMARY KEY,
    item_description TEXT NOT NULL UNIQUE
);


-- ============================================
-- 3. Transactions Table
-- ============================================

CREATE TABLE IF NOT EXISTS transactions (
    basket_id TEXT PRIMARY KEY,
    member_id INTEGER NOT NULL,
    transaction_date TEXT NOT NULL,

    FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    UNIQUE (member_id, transaction_date)
);


-- ============================================
-- 4. Basket Items Table
-- ============================================

CREATE TABLE IF NOT EXISTS basket_items (
    basket_item_id INTEGER PRIMARY KEY,
    basket_id TEXT NOT NULL,
    item_id INTEGER NOT NULL,
    source_row_number INTEGER UNIQUE,

    FOREIGN KEY (basket_id)
        REFERENCES transactions(basket_id)
        ON DELETE CASCADE,

    FOREIGN KEY (item_id)
        REFERENCES items(item_id)
);


-- ============================================
-- 5. Database Indexes
-- ============================================

-- Improve date-based searches
CREATE INDEX IF NOT EXISTS idx_transactions_date
ON transactions(transaction_date);

-- Improve item-based searches
CREATE INDEX IF NOT EXISTS idx_basket_items_item
ON basket_items(item_id);

-- Improve basket-based searches
CREATE INDEX IF NOT EXISTS idx_basket_items_basket
ON basket_items(basket_id);
