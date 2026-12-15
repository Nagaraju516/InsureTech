-- ============================================================================
-- InsureTech – Seed Data Integrity & Zero-Fabricated-Ratings Check
-- Compatible with SQLite & MySQL after running: python manage.py seed_data
-- ============================================================================

-- 1. Confirm all 4 insurance categories exist and are active
SELECT code, name, is_active
FROM insurance_categories
ORDER BY id;

-- 2. Confirm product distribution across each insurance category
SELECT c.code AS category_code, COUNT(p.id) AS product_count
FROM insurance_categories c
LEFT JOIN insurance_products p ON p.category_id = c.id
GROUP BY c.id, c.code
ORDER BY c.id;

-- 3. Confirm seeded role distribution (ADMIN vs CUSTOMER)
SELECT role, COUNT(*) AS user_count
FROM users
GROUP BY role
ORDER BY role;

-- 4. Confirm zero fabricated reviews on initial seed (must be 0 before real user feedback)
SELECT COUNT(*) AS platform_ratings_count
FROM platform_ratings;
