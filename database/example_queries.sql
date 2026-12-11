
-- WM9QF-15 SQL Query Examples
-- Supermarket Basket Analytics

-- Q1: Total purchase records
SELECT COUNT(*) AS total_records
FROM basket_items;


-- Q2: Number of unique members
SELECT COUNT(*) AS total_members
FROM members;


-- Q3: Number of unique baskets
SELECT COUNT(*) AS total_baskets
FROM transactions;


-- Q4: Top 10 most frequently purchased items
SELECT
    i.item_description,
    COUNT(*) AS purchase_count
FROM basket_items AS bi
JOIN items AS i
    ON bi.item_id = i.item_id
GROUP BY i.item_id, i.item_description
ORDER BY purchase_count DESC, i.item_description
LIMIT 10;


-- Q5: Purchase records for member 1000
SELECT
    m.member_number,
    t.transaction_date,
    i.item_description
FROM basket_items AS bi
JOIN transactions AS t
    ON bi.basket_id = t.basket_id
JOIN members AS m
    ON t.member_id = m.member_id
JOIN items AS i
    ON bi.item_id = i.item_id
WHERE m.member_number = 1000
ORDER BY t.transaction_date;


-- Q6: Daily basket activity in January 2015
SELECT
    transaction_date,
    COUNT(*) AS basket_count
FROM transactions
WHERE transaction_date BETWEEN
    '2015-01-01' AND '2015-01-31'
GROUP BY transaction_date
ORDER BY transaction_date;


-- Q7: The 10 largest baskets
SELECT
    t.basket_id,
    m.member_number,
    t.transaction_date,
    COUNT(bi.basket_item_id) AS basket_size
FROM transactions AS t
JOIN members AS m
    ON t.member_id = m.member_id
JOIN basket_items AS bi
    ON t.basket_id = bi.basket_id
GROUP BY
    t.basket_id,
    m.member_number,
    t.transaction_date
ORDER BY basket_size DESC, t.basket_id
LIMIT 10;
