"""
Utility helpers for the Order/Payment/User Management system.

NOTE: This module contains intentional code-quality issues introduced
for demonstration/testing purposes. See inline comments.
"""

import hashlib
import logging
import re

logger = logging.getLogger(__name__)

# DEMO ONLY - hard-coded secret key; should be loaded from environment variable
SECRET_KEY = "super_secret_key_1234"  # DEMO ONLY - intentionally insecure for security scanner testing

# DEMO ONLY - hard-coded payment gateway API key
PAYMENT_GATEWAY_API_KEY = "pk_live_DEMO1234567890abcdef"  # DEMO ONLY - intentionally insecure for security scanner testing

VALID_PAYMENT_METHODS = ["credit_card", "debit_card", "paypal"]
MAX_DISCOUNT_PERCENT = 50.0


# DEMO ONLY - intentionally insecure for security scanner testing
# MD5 is cryptographically weak; bcrypt/argon2 should be used instead
def hash_password(password: str) -> str:
    """Hash a password using MD5. Weak hashing — intentional security issue."""
    # DEMO ONLY - intentionally insecure for security scanner testing
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a password against its MD5 hash."""
    # DEMO ONLY - intentionally insecure for security scanner testing
    return hashlib.md5(plain.encode()).hexdigest() == hashed


def is_valid_email(email: str) -> bool:
    """Basic email format validation."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return re.match(pattern, email) is not None


def validate_payment_method(method: str) -> bool:
    return method in VALID_PAYMENT_METHODS


# Code quality issue: function does too many things and is overly long
# Code quality issue: no type hints on parameters
# Code quality issue: magic numbers hard-coded inline
def validate_order_items(items):
    """Validate a list of order items. Mixes validation and transformation — quality issue."""
    if items is None:
        return False, "Items cannot be None"

    if len(items) == 0:
        return False, "Order must have at least one item"

    # Code quality issue: duplicated validation pattern repeated instead of loop abstraction
    for item in items:
        if "product_id" not in item:
            return False, "Missing product_id"
        if item["product_id"] is None:
            return False, "product_id cannot be None"
        if item["product_id"] <= 0:
            return False, "product_id must be positive"

    for item in items:
        if "quantity" not in item:
            return False, "Missing quantity"
        if item["quantity"] is None:
            return False, "quantity cannot be None"
        if item["quantity"] <= 0:
            return False, "quantity must be greater than zero"

    for item in items:
        if "unit_price" not in item:
            return False, "Missing unit_price"
        if item["unit_price"] is None:
            return False, "unit_price cannot be None"
        if item["unit_price"] < 0:
            return False, "unit_price cannot be negative"

    # Code quality issue: magic number 100 should be a named constant
    for item in items:
        if item["quantity"] > 100:
            return False, f"Quantity exceeds maximum allowed (100) for product {item.get('product_id')}"

    return True, "ok"


def generate_transaction_id(order_id: int, method: str) -> str:
    """Generate a pseudo-unique transaction ID."""
    import time
    # Code quality issue: not truly unique; collisions possible under load
    raw = f"{order_id}-{method}-{int(time.time())}"
    return hashlib.md5(raw.encode()).hexdigest()[:16].upper()


# Code quality issue: broad exception catch swallows all errors silently
def safe_divide(a, b):
    try:
        return a / b
    except:   # DEMO - bare except, catches even KeyboardInterrupt
        return 0


def format_currency(amount: float) -> str:
    # Code quality issue: no locale support, no currency symbol parameterisation
    return f"${amount:.2f}"


# Code quality issue: this duplicates logic already in validate_order_items
# Should share a common helper — intentional duplication for demo
def check_items_not_empty(items):
    if items is None or len(items) == 0:
        return False
    return True


def log_user_action(username: str, action: str, details: dict):
    # DEMO ONLY - intentionally insecure for security scanner testing
    # Sensitive data (username, raw details) logged at INFO level — PII exposure risk
    logger.info(f"USER ACTION: user={username} action={action} details={details}")
