# PR Agent Demo — Order / Payment / User Management

> **This is a demonstration repository created specifically for testing and showcasing an AI Quality Review Platform.**
> It is intentionally imperfect. Security vulnerabilities, code-quality issues, and API design problems have been
> deliberately introduced so that AI-powered review tools can detect and report them.
> **Do NOT use any code from this repository in a production system.**

---

## Project Overview

This repository simulates a small backend service for an e-commerce platform covering three domains:

| Domain | Module | Responsibility |
|---|---|---|
| User Management | `app.py`, `db.py` | Create accounts, authenticate, retrieve user profiles |
| Order Management | `app.py`, `db.py` | Create orders, calculate totals, apply discounts, track status |
| Payment Processing | `app.py`, `db.py` | Process payments, record transactions, retrieve payment status |

Supporting modules:

| File | Purpose |
|---|---|
| `models.py` | Dataclass definitions for User, Order, OrderItem, Payment |
| `utils.py` | Password hashing, validation helpers, logging utilities |
| `openapi.yaml` | OpenAPI 3.0 specification for all REST endpoints |
| `data/sample_users.json` | Dummy user seed data |
| `data/sample_orders.json` | Dummy order and payment seed data |

---

## Features

- `create_user()` — register a new user account
- `authenticate_user()` — validate credentials and return a session token
- `get_user()` — retrieve user profile by ID
- `create_order()` — place a new order with line items and optional discount
- `calculate_order_total()` — compute order total with discount applied
- `apply_discount()` — apply a percentage discount to a subtotal
- `get_order()` — retrieve order details including line items
- `update_order_status()` — transition an order through its lifecycle
- `process_payment()` — submit a payment via mocked gateway
- `get_payment_status()` — retrieve the latest payment record for an order
- `get_order_summary()` — render a human-readable order summary string

---

## How to Run

**Requirements:** Python 3.9+, no external dependencies (uses stdlib only).

```bash
# Clone / enter the repo
cd pr-agent-demo

# Run the smoke-test entry point
python app.py
```

Running `app.py` directly will:
1. Initialise a local SQLite database (`orders_demo.db`)
2. Create a demo user
3. Authenticate that user
4. Place an order
5. Process a payment
6. Print an order summary

---

## Intentional Security Issues

The following vulnerabilities have been deliberately introduced for security scanner demonstration.
Each is marked with `# DEMO ONLY - intentionally insecure for security scanner testing` in the source code.

| # | Issue | Location | CWE Reference |
|---|---|---|---|
| S1 | **Hard-coded admin credentials** (`admin` / `admin123`) | `app.py` | CWE-798 |
| S2 | **Hard-coded secret key** (`SECRET_KEY`) | `utils.py` | CWE-321 |
| S3 | **Hard-coded payment gateway API key** | `utils.py` | CWE-798 |
| S4 | **SQL injection** — `find_user_by_username()` uses string concatenation | `db.py` | CWE-89 |
| S5 | **SQL injection** — `update_order_status_raw()` uses f-string | `db.py` | CWE-89 |
| S6 | **Weak password hashing** — MD5 used instead of bcrypt/argon2 | `utils.py` | CWE-916 |
| S7 | **Plain-text password logged** at DEBUG level | `app.py` | CWE-312 |
| S8 | **Session token logged** after login | `app.py` | CWE-532 |
| S9 | **Card number and CVV logged** in plain text | `app.py` | CWE-312 / PCI-DSS |
| S10 | **Password hash returned** in `get_user()` API response | `app.py` | CWE-200 |
| S11 | **Username enumeration** — distinct error messages reveal whether a username exists | `app.py` | CWE-204 |
| S12 | **Admin back-door bypass** — static token bypasses all authentication | `app.py` | CWE-288 |
| S13 | **No brute-force protection** on login endpoint | `app.py` | CWE-307 |
| S14 | **PII logged** — `log_user_action()` logs email and token details | `utils.py` | CWE-532 |

---

## Code Quality Issues

The following code-quality problems have been deliberately introduced for AI PR review and Improve feature demonstration.

| # | Issue | Location |
|---|---|---|
| Q1 | Duplicated validation logic (`validate_order_items` + inline checks in `calculate_order_total`) | `app.py`, `utils.py` |
| Q2 | `get_order_summary()` mixes data access, business logic, and presentation | `app.py` |
| Q3 | `VALID_STATUSES` list defined inside `update_order_status()` on every call | `app.py` |
| Q4 | String concatenation in loop instead of `join()` | `app.py` |
| Q5 | `for i in range(len(items))` instead of `for item in items` | `app.py` |
| Q6 | `apply_discount()` has no input validation (negative subtotal, discount > 100 allowed) | `app.py` |
| Q7 | Payment amount not verified against order total in `process_payment()` | `app.py` |
| Q8 | No authorisation checks — any caller can read any order or payment | `app.py` |
| Q9 | Bare `except:` swallows all errors including `KeyboardInterrupt` | `utils.py` |
| Q10 | `validate_order_items()` loops over items three times instead of once | `utils.py` |
| Q11 | `check_items_not_empty()` duplicates logic already in `validate_order_items()` | `utils.py` |
| Q12 | No connection pooling — new SQLite connection opened and closed on every query | `db.py` |
| Q13 | Magic numbers hard-coded inline (max quantity 100, max discount 50) | `utils.py`, `app.py` |
| Q14 | Missing type hints on several utility functions | `utils.py` |
| Q15 | No password strength validation during `create_user()` | `app.py` |
| Q16 | No duplicate username/email check before inserting user | `app.py` |
| Q17 | Token generation is a plain UUID — not signed or verifiable (JWT would be appropriate) | `app.py` |

---

## Test Generation Scenarios

The following scenarios are designed so that an AI Test Generator can produce meaningful unit tests.

### `calculate_order_total(items, discount_percent)`
| Scenario | Expected Behaviour |
|---|---|
| Normal order, no discount | Returns correct subtotal |
| Empty items list | Returns `0.0` |
| Zero quantity item | Contributes 0 to total |
| Negative quantity | Currently not rejected — test reveals missing validation |
| Discount = 0 | Returns full subtotal |
| Discount = 50 (max) | Returns 50% of subtotal |
| Discount > 50 | Silently clamped to 50 — test reveals behaviour |
| Large order (100 items) | Verifies no overflow/precision issues |

### `process_payment(payment_request)`
| Scenario | Expected Behaviour |
|---|---|
| Valid credit card, amount ≤ 9999 | Returns `success: True` with `transaction_id` |
| PayPal method | Returns `success: False`, code `PAYPAL_UNAVAILABLE` |
| Amount > 9999 | Returns `success: False`, code `LIMIT_EXCEEDED` |
| Amount = 0 or negative | Returns validation error |
| Missing `order_id` | Returns validation error |
| Unknown order ID | Returns `Order not found` error |
| Invalid payment method | Returns unsupported method error |

### `authenticate_user(username, password)`
| Scenario | Expected Behaviour |
|---|---|
| Valid credentials | Returns token and user_id |
| Wrong password | Returns `Invalid password` |
| Unknown username | Returns `User not found` (reveals enumeration issue) |
| Empty username | Returns `Credentials are required` |
| Empty password | Returns `Credentials are required` |
| Disabled account | Returns `Account is disabled` |
| Admin back-door credentials | Returns static `admin-static-token-DEMO` |

### `apply_discount(subtotal, discount_percent)`
| Scenario | Expected Behaviour |
|---|---|
| Normal case | Returns correct discounted value |
| Discount = 0 | Returns unchanged subtotal |
| Discount = 100 | Returns 0.0 |
| Discount > 100 | Returns negative value — reveals missing validation |
| Negative subtotal | Returns unexpected result — reveals missing validation |

---

## API Quality Scenarios

`openapi.yaml` contains intentional API design issues for the API Quality Analyzer.

| # | Issue Type | Endpoint(s) |
|---|---|---|
| A1 | Missing `operationId` on all operations | All |
| A2 | Missing `tags` on several operations | `/users`, `/login`, `/payments` |
| A3 | Missing `description` on info block and most operations | All |
| A4 | No `servers` block defined | Global |
| A5 | No `components/securitySchemes` and no security requirements | Global |
| A6 | Missing `required` array on request body schemas | `POST /users`, `PATCH /orders/{id}` |
| A7 | `POST /orders` returns `200` instead of `201 Created` | `/orders` |
| A8 | Verb-based endpoint `/login` instead of noun-based `/sessions` | `/login` |
| A9 | `password` field exposed in `GET /users/{user_id}` response | `/users/{user_id}` |
| A10 | Missing `404` responses on all GET endpoints | Multiple |
| A11 | Missing `enum` constraints on `status`, `method`, `role` fields | Multiple |
| A12 | Missing `minimum`/`maximum` constraints matching business rules | Multiple |
| A13 | No `$ref` reuse — all schemas inline and duplicated | Global |
| A14 | Inconsistent casing in response descriptions | `/login`, `/payments/{order_id}` |
| A15 | `card_cvv` not marked `writeOnly: true` | `POST /payments` |
| A16 | `/payments/{order_id}` uses wrong ID type — should be `payment_id` or nested route | `/payments/{order_id}` |
| A17 | Missing `402 Payment Required` response on payment endpoint | `POST /payments` |

---

## Example PR Review Questions

Use these with the **Ask** feature of your AI Quality Review Platform:

- *"How does the payment flow work?"*
- *"What security issues exist in this implementation?"*
- *"What happens when a payment fails?"*
- *"Which functions should have unit tests?"*
- *"How can `calculate_order_total` be improved?"*
- *"Where is authentication handled?"*
- *"What are the biggest risks in this PR?"*
- *"Which parts of this PR have the highest review effort?"*
- *"What SQL injection vulnerabilities are present?"*
- *"What PCI-DSS issues exist in the payment processing code?"*
- *"Is there any missing input validation?"*
- *"What would happen if a user passes a discount of 200%?"*

---

## Demo Story — AI Quality Review Platform Walkthrough

```
Developer creates Order/Payment feature
          ↓
Pull Request opened on this repository
          ↓
AI Quality Review Platform analyses the PR
          ↓
  Review     → identifies bugs, security issues, quality problems
  Describe   → explains what the PR changed at a high level
  Improve    → suggests cleaner implementations for flagged functions
  Ask        → answers natural-language questions about the PR
  Test Gen   → generates unit tests for calculate_order_total,
               process_payment, authenticate_user, apply_discount
  Security   → flags S1–S14 vulnerabilities listed above
  API Qual   → analyses openapi.yaml, flags A1–A17 issues
  Reports    → summarises all findings across all tools
```

---

## File Structure

```
pr-agent-demo/
├── app.py                  # Core business logic (main demo file)
├── db.py                   # Database access layer
├── models.py               # Data model definitions
├── utils.py                # Utility helpers
├── openapi.yaml            # OpenAPI 3.0 specification
├── calculator.py           # Original simple calculator (retained)
├── data/
│   ├── sample_users.json   # Dummy user seed data
│   └── sample_orders.json  # Dummy order and payment seed data
└── README.md               # This file
```

---

## Disclaimer

All security vulnerabilities, code-quality issues, and API design problems in this repository are
**intentional and for demonstration purposes only**. They exist so that AI-powered review tools can
detect, explain, and report them. No real credentials, API keys, or personal data are used anywhere
in this repository. Do not deploy this code or use it as a reference for production systems.
