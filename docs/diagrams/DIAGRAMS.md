# System Diagrams – InsureTech

## 1. Entity Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o| CUSTOMERS : has_profile
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ AUDIT_LOGS : triggers
    USERS ||--o{ PLATFORM_RATINGS : submits
    CUSTOMERS ||--o{ POLICY_HOLDERS : registers_as
    CUSTOMERS ||--o{ POLICIES : owns
    CUSTOMERS ||--o{ PREMIUM_CALCULATIONS : requests
    CUSTOMERS ||--o{ PAYMENTS : makes
    CUSTOMERS ||--o{ CLAIMS : files
    INSURANCE_CATEGORIES ||--o{ INSURANCE_PRODUCTS : groups
    INSURANCE_CATEGORIES ||--o{ PREMIUM_CALCULATIONS : categorizes
    INSURANCE_PRODUCTS ||--o{ POLICIES : instantiates
    INSURANCE_PRODUCTS ||--o{ PREMIUM_CALCULATIONS : quotes
    POLICY_HOLDERS ||--o{ POLICIES : covered_under
    POLICIES ||--o{ PAYMENTS : paid_by
    POLICIES ||--o{ CLAIMS : claimed_against
    POLICIES ||--o{ RISK_ASSESSMENTS : evaluated_by
    CLAIMS ||--o{ CLAIM_DOCUMENTS : attaches
    CLAIMS ||--o{ FRAUD_ALERTS : flagged_by
```

## 2. Use Case Diagram (Flowchart Representation)

```mermaid
flowchart LR
    Guest((Public Visitor))
    Customer((Customer))
    Admin((Administrator))

    Guest --> UC1["Browse Categories & Policies"]
    Guest --> UC2["Compare Policies & Ratings"]
    Guest --> UC3["Register / Login / Reset Demo"]

    Customer --> UC4["Manage Profile & Dashboard"]
    Customer --> UC5["Calculate Illustrative Premium"]
    Customer --> UC6["Purchase / Renew Policy"]
    Customer --> UC7["Simulate Cash-Free Payment & Receipt"]
    Customer --> UC8["Submit Claim & Upload Evidence"]
    Customer --> UC9["Track Claim Status & Notifications"]
    Customer --> UC10["Submit 1-10 Rating & Feedback"]

    Admin --> UC11["View Analytics Dashboard & Reports"]
    Admin --> UC12["Manage Customers & Products"]
    Admin --> UC13["Manage Policies & Payments"]
    Admin --> UC14["Review / Approve / Reject Claims"]
    Admin --> UC15["Inspect Advisory AI Risk & Fraud Alerts"]
    Admin --> UC16["Moderate Feedback & View Audit Logs"]
```

## 3. Data Flow Diagram (Level 1)

```mermaid
flowchart TD
    C[Customer Browser] -->|REST JSON / JWT| API[Django REST API]
    A[Admin Browser] -->|REST JSON / JWT| API
    API -->|ORM CRUD| DB[(MySQL / SQLite DB)]
    API -->|Feature Vectors| AI[Local AI/ML Engine]
    AI -->|Advisory Risk Score & Fraud Indicators| API
    API -->|Transaction Result| PAY[Simulated Payment Processor]
    PAY -->|Receipt & Tx Ref| DB
    API -->|Event Alerts| NOTIF[In-App Notifications & Audit Logs]
    NOTIF --> DB
```

## 4. Claim Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> Submitted: Customer Submits Claim + Advisory Fraud Check
    Submitted --> Under_Review: Admin Opens Review
    Submitted --> Rejected: Customer Withdraws Claim
    Under_Review --> Additional_Information_Required: Admin Requests Evidence
    Additional_Information_Required --> Under_Review: Customer Uploads Document
    Under_Review --> Approved: Admin Approves with Remarks
    Under_Review --> Rejected: Admin Rejects with Remarks
    Approved --> Settled: Admin Marks Settled
    Settled --> [*]
    Rejected --> [*]
```

## 5. Cash-Free Simulated Payment & Policy Activation Sequence

```mermaid
sequenceDiagram
    participant C as Customer UI
    participant API as Payments API
    participant SIM as Local Simulation Engine
    participant DB as SQLite / MySQL DB
    participant N as Notification Service

    C->>API: POST /api/payments/simulate/ (SUCCESS or FAILURE)
    API->>API: Validate no real card/CVV fields present
    API->>SIM: Generate TXN-* & RCP-* references
    alt Simulate SUCCESS
        API->>DB: Create Payment(SUCCESS) & Policy(ACTIVE)
        API->>N: Emit Payment + Policy Activation Notification
        API-->>C: 201 Created + Printable Receipt
    else Simulate FAILURE / FAILED
        API->>DB: Create Payment(FAILED), keep Policy(PENDING_PAYMENT)
        API->>N: Emit Payment Failed Notification
        API-->>C: 402 Payment Required + Failure Receipt
    end
```
