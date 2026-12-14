-- ============================================================================
-- InsureTech – Normalized Relational Database Schema (MySQL 8+ / SQLite compatible reference)
-- Note: Django migrations manage runtime tables across MySQL and SQLite;
-- this DDL serves as the canonical relational reference & standalone MySQL schema.
-- ============================================================================

CREATE TABLE IF NOT EXISTS Users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(150) NOT NULL UNIQUE,
    email VARCHAR(254) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    first_name VARCHAR(150) NOT NULL DEFAULT '',
    last_name VARCHAR(150) NOT NULL DEFAULT '',
    role VARCHAR(20) NOT NULL DEFAULT 'CUSTOMER', -- CUSTOMER | ADMIN
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_staff BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_role (role),
    INDEX idx_users_email (email)
);

CREATE TABLE IF NOT EXISTS Customers (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL DEFAULT '',
    date_of_birth DATE NULL,
    address_line1 VARCHAR(255) NOT NULL DEFAULT '',
    address_line2 VARCHAR(255) NOT NULL DEFAULT '',
    city VARCHAR(100) NOT NULL DEFAULT '',
    state VARCHAR(100) NOT NULL DEFAULT '',
    postal_code VARCHAR(20) NOT NULL DEFAULT '',
    country VARCHAR(100) NOT NULL DEFAULT 'India',
    occupation VARCHAR(120) NOT NULL DEFAULT '',
    emergency_contact VARCHAR(120) NOT NULL DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_customers_user FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Insurance_Categories (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(30) NOT NULL UNIQUE, -- HEALTH | LIFE | VEHICLE | PROPERTY
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    eligibility_summary TEXT NOT NULL,
    claim_requirements_summary TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Insurance_Products (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    category_id BIGINT NOT NULL,
    product_code VARCHAR(40) NOT NULL UNIQUE,
    name VARCHAR(160) NOT NULL,
    sub_type VARCHAR(80) NOT NULL, -- e.g. Individual Health, Term Life, Car, Home
    summary TEXT NOT NULL,
    coverage_details JSON NOT NULL,
    exclusions JSON NOT NULL,
    eligibility_rules JSON NOT NULL,
    min_coverage_amount DECIMAL(14,2) NOT NULL,
    max_coverage_amount DECIMAL(14,2) NOT NULL,
    base_rate_percent DECIMAL(6,4) NOT NULL,
    min_duration_years INT NOT NULL DEFAULT 1,
    max_duration_years INT NOT NULL DEFAULT 30,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_products_category (category_id),
    INDEX idx_products_active (is_active),
    CONSTRAINT fk_products_category FOREIGN KEY (category_id) REFERENCES Insurance_Categories(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Policy_Holders (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    customer_id BIGINT NOT NULL,
    full_name VARCHAR(160) NOT NULL,
    relationship VARCHAR(60) NOT NULL DEFAULT 'SELF', -- SELF | SPOUSE | CHILD | PARENT | ASSET_OWNER
    date_of_birth DATE NULL,
    nominee_name VARCHAR(160) NOT NULL DEFAULT '',
    nominee_relationship VARCHAR(60) NOT NULL DEFAULT '',
    vehicle_registration VARCHAR(40) NOT NULL DEFAULT '',
    vehicle_type VARCHAR(40) NOT NULL DEFAULT '',
    property_address VARCHAR(255) NOT NULL DEFAULT '',
    property_value DECIMAL(14,2) NULL,
    declared_risk_factors JSON NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_policyholders_customer FOREIGN KEY (customer_id) REFERENCES Customers(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Policies (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    policy_number VARCHAR(50) NOT NULL UNIQUE,
    customer_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    policy_holder_id BIGINT NOT NULL,
    coverage_amount DECIMAL(14,2) NOT NULL,
    premium_amount DECIMAL(12,2) NOT NULL,
    duration_years INT NOT NULL DEFAULT 1,
    coverage_tier VARCHAR(40) NOT NULL DEFAULT 'STANDARD',
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING_PAYMENT', -- PENDING_PAYMENT | ACTIVE | EXPIRED | CANCELLED
    metadata JSON NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_policies_customer (customer_id),
    INDEX idx_policies_status (status),
    CONSTRAINT fk_policies_customer FOREIGN KEY (customer_id) REFERENCES Customers(id) ON DELETE CASCADE,
    CONSTRAINT fk_policies_product FOREIGN KEY (product_id) REFERENCES Insurance_Products(id) ON DELETE RESTRICT,
    CONSTRAINT fk_policies_holder FOREIGN KEY (policy_holder_id) REFERENCES Policy_Holders(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Premium_Calculations (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    customer_id BIGINT NULL,
    category_id BIGINT NOT NULL,
    product_id BIGINT NULL,
    input_payload JSON NOT NULL,
    base_premium DECIMAL(12,2) NOT NULL,
    loading_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    discount_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    tax_rate_percent DECIMAL(5,2) NOT NULL DEFAULT 18.00,
    tax_amount DECIMAL(12,2) NOT NULL,
    final_premium DECIMAL(12,2) NOT NULL,
    breakdown JSON NOT NULL,
    is_illustrative BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_premcalc_customer FOREIGN KEY (customer_id) REFERENCES Customers(id) ON DELETE SET NULL,
    CONSTRAINT fk_premcalc_category FOREIGN KEY (category_id) REFERENCES Insurance_Categories(id) ON DELETE RESTRICT,
    CONSTRAINT fk_premcalc_product FOREIGN KEY (product_id) REFERENCES Insurance_Products(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Payments (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    transaction_reference VARCHAR(64) NOT NULL UNIQUE,
    customer_id BIGINT NOT NULL,
    policy_id BIGINT NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    payment_method VARCHAR(40) NOT NULL DEFAULT 'SIMULATED_GATEWAY',
    status VARCHAR(20) NOT NULL, -- SUCCESS | FAILED | PENDING
    failure_reason VARCHAR(255) NOT NULL DEFAULT '',
    receipt_number VARCHAR(64) NOT NULL UNIQUE,
    paid_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_payments_customer (customer_id),
    INDEX idx_payments_policy (policy_id),
    INDEX idx_payments_status (status),
    CONSTRAINT fk_payments_customer FOREIGN KEY (customer_id) REFERENCES Customers(id) ON DELETE CASCADE,
    CONSTRAINT fk_payments_policy FOREIGN KEY (policy_id) REFERENCES Policies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Claims (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    claim_reference VARCHAR(50) NOT NULL UNIQUE,
    customer_id BIGINT NOT NULL,
    policy_id BIGINT NOT NULL,
    claim_amount DECIMAL(14,2) NOT NULL,
    approved_amount DECIMAL(14,2) NULL,
    incident_date DATE NOT NULL,
    title VARCHAR(180) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(40) NOT NULL DEFAULT 'Submitted', -- Submitted | Under Review | Additional Information Required | Approved | Rejected | Settled
    admin_remarks TEXT NOT NULL,
    reviewed_by_id BIGINT NULL,
    reviewed_at TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_claims_customer (customer_id),
    INDEX idx_claims_policy (policy_id),
    INDEX idx_claims_status (status),
    CONSTRAINT fk_claims_customer FOREIGN KEY (customer_id) REFERENCES Customers(id) ON DELETE CASCADE,
    CONSTRAINT fk_claims_policy FOREIGN KEY (policy_id) REFERENCES Policies(id) ON DELETE CASCADE,
    CONSTRAINT fk_claims_reviewer FOREIGN KEY (reviewed_by_id) REFERENCES Users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Claim_Documents (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    claim_id BIGINT NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    content_type VARCHAR(100) NOT NULL,
    file_size_bytes BIGINT NOT NULL,
    uploaded_by_id BIGINT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_claimdocs_claim FOREIGN KEY (claim_id) REFERENCES Claims(id) ON DELETE CASCADE,
    CONSTRAINT fk_claimdocs_user FOREIGN KEY (uploaded_by_id) REFERENCES Users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Risk_Assessments (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    customer_id BIGINT NOT NULL,
    policy_id BIGINT NULL,
    category_code VARCHAR(30) NOT NULL,
    risk_score DECIMAL(5,2) NOT NULL,
    risk_category VARCHAR(30) NOT NULL, -- Low | Moderate | High | Very High
    contributing_factors JSON NOT NULL,
    explanation TEXT NOT NULL,
    model_version VARCHAR(40) NOT NULL,
    is_advisory BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_risk_customer FOREIGN KEY (customer_id) REFERENCES Customers(id) ON DELETE CASCADE,
    CONSTRAINT fk_risk_policy FOREIGN KEY (policy_id) REFERENCES Policies(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Fraud_Alerts (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    claim_id BIGINT NOT NULL,
    fraud_score DECIMAL(5,2) NOT NULL,
    severity VARCHAR(20) NOT NULL, -- LOW | MEDIUM | HIGH | CRITICAL
    suspicious_indicators JSON NOT NULL,
    explanation TEXT NOT NULL,
    review_recommendation TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN', -- OPEN | ACKNOWLEDGED | DISMISSED | ESCALATED
    reviewed_by_id BIGINT NULL,
    resolution_notes TEXT NOT NULL,
    is_advisory BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_fraud_claim (claim_id),
    INDEX idx_fraud_status (status),
    CONSTRAINT fk_fraud_claim FOREIGN KEY (claim_id) REFERENCES Claims(id) ON DELETE CASCADE,
    CONSTRAINT fk_fraud_reviewer FOREIGN KEY (reviewed_by_id) REFERENCES Users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Notifications (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    notification_type VARCHAR(40) NOT NULL, -- POLICY | PAYMENT | CLAIM | RENEWAL | ADMIN_ALERT
    title VARCHAR(180) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    link_url VARCHAR(255) NOT NULL DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_notifications_user_read (user_id, is_read),
    CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Audit_Logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    actor_id BIGINT NULL,
    actor_role VARCHAR(20) NOT NULL DEFAULT 'SYSTEM',
    action VARCHAR(80) NOT NULL,
    entity_type VARCHAR(80) NOT NULL,
    entity_id VARCHAR(80) NOT NULL DEFAULT '',
    details JSON NULL,
    ip_address VARCHAR(45) NOT NULL DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_audit_action (action),
    INDEX idx_audit_entity (entity_type, entity_id),
    CONSTRAINT fk_audit_actor FOREIGN KEY (actor_id) REFERENCES Users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Platform_Ratings (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    reviewable_type VARCHAR(40) NOT NULL DEFAULT 'PLATFORM', -- PLATFORM | PRODUCT | CLAIM_EXPERIENCE
    reviewable_id BIGINT NOT NULL DEFAULT 0,
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 10),
    feedback TEXT NOT NULL,
    is_moderated_hidden BOOLEAN NOT NULL DEFAULT FALSE,
    moderation_reason VARCHAR(255) NOT NULL DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_user_review_item (user_id, reviewable_type, reviewable_id),
    CONSTRAINT fk_ratings_user FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
);
