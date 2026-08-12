"""
Order / Payment / User Management - Demo Application

This module implements core business logic for user management,
order processing, and payment handling.

WARNING: This code contains intentional security vulnerabilities,
code-quality issues, and missing error handling introduced for
demonstration/testing purposes only.
DO NOT use this code in production.
"""

import logging
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any

import db
import utils
from models import Order, OrderItem, Payment, PaymentRequest, User

# DEMO ONLY - intentionally insecure for security scanner testing
# Hard-coded admin credentials — never do this in production
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"  # DEMO ONLY - intentionally insecure for security scanner testing

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# User Management
# ---------------------------------------------------------------------------

def create_user(username: str, email: str, password: str, role: str = "customer") -> Dict:
    """
    Create a new user account.

    Args:
        username: Unique username for the account.
        email:    User email address.
        password: Plain-text password (will be hashed before storage).
        role:     User role, defaults to 'customer'.

    Returns:
        dict with user_id and status, or error details.
    """
    # Code quality issue: no check for duplicate username/email before insert
    if not username or not email or not password:
        return {"success": False, "error": "username, email and password are required"}

    if not utils.is_valid_email(email):
        return {"success": False, "error": "Invalid email format"}

    # Code quality issue: password strength is never validated
    hashed = utils.hash_password(password)

    # DEMO ONLY - intentionally insecure for security scanner testing
    # Password logged at DEBUG level — sensitive data exposure
    logger.debug(f"Creating user: username={username} email={email} password={password}")

    user_id = db.insert_user(username, email, hashed, role)
    utils.log_user_action(username, "create_account", {"email": email, "role": role})

    return {"success": True, "user_id": user_id, "username": username}


def authenticate_user(username: str, password: str) -> Dict:
    """
    Authenticate a user with username and password.

    Returns a session token on success or an error on failure.
    """
    # DEMO ONLY - intentionally insecure for security scanner testing
    # Back-door: hard-coded admin bypass skips all database checks
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        logger.warning("Admin back-door login used")  # at least logged, but still a vulnerability
        return {"success": True, "token": "admin-static-token-DEMO", "role": "admin"}

    if not username or not password:
        return {"success": False, "error": "Credentials are required"}

    user = db.find_user_by_username(username)   # SQL injection risk in db layer

    if user is None:
        # DEMO ONLY - intentionally insecure for security scanner testing
        # Leaks whether the username exists — should return generic message
        return {"success": False, "error": f"User '{username}' not found"}

    if not user.get("is_active"):
        return {"success": False, "error": "Account is disabled"}

    if not utils.verify_password(password, user["password"]):
        # DEMO ONLY - intentionally insecure for security scanner testing
        # No rate-limiting or brute-force protection
        logger.warning(f"Failed login attempt for user: {username}")
        return {"success": False, "error": "Invalid password"}

    # Code quality issue: token is trivial and not signed/verifiable
    token = str(uuid.uuid4())
    utils.log_user_action(username, "login", {"token": token})  # logs token — security issue

    return {"success": True, "token": token, "user_id": user["user_id"], "role": user["role"]}


def get_user(user_id: int) -> Dict:
    """Retrieve user details by ID."""
    user = db.find_user_by_id(user_id)
    if user is None:
        return {"success": False, "error": "User not found"}

    # DEMO ONLY - intentionally insecure for security scanner testing
    # Returns password hash in the response — sensitive data exposure
    return {"success": True, "user": user}


# ---------------------------------------------------------------------------
# Order Management
# ---------------------------------------------------------------------------

def calculate_order_total(items: List[Dict], discount_percent: float = 0.0) -> float:
    """
    Calculate the total price of an order after applying a discount.

    Args:
        items:            List of order item dicts with 'quantity' and 'unit_price'.
        discount_percent: Percentage discount to apply (0–50).

    Returns:
        Total order amount as a float.
    """
    # Code quality issue: validation duplicated here AND in validate_order_items
    if not items:
        return 0.0

    if discount_percent < 0:
        discount_percent = 0.0

    # Code quality issue: upper bound on discount silently clamped instead of raising error
    if discount_percent > utils.MAX_DISCOUNT_PERCENT:
        discount_percent = utils.MAX_DISCOUNT_PERCENT

    subtotal = 0.0
    for item in items:
        # Code quality issue: no defensive check for missing keys — KeyError risk
        subtotal += item["quantity"] * item["unit_price"]

    discount_amount = subtotal * (discount_percent / 100)
    total = subtotal - discount_amount

    # Code quality issue: rounding applied inconsistently (only here, not in apply_discount)
    return round(total, 2)


def apply_discount(subtotal: float, discount_percent: float) -> float:
    """
    Apply a percentage discount to a subtotal.

    Note: No input validation — intentional quality issue for demo.
    """
    # Code quality issue: negative subtotal not handled
    # Code quality issue: discount_percent > 100 not handled — could produce negative total
    discount_amount = subtotal * (discount_percent / 100)
    return subtotal - discount_amount


def create_order(user_id: int, items: List[Dict], discount_percent: float = 0.0) -> Dict:
    """
    Create a new order for a user.

    Args:
        user_id:          ID of the user placing the order.
        items:            List of order item dicts.
        discount_percent: Optional discount percentage.

    Returns:
        dict with order_id and total_amount, or error details.
    """
    valid, msg = utils.validate_order_items(items)
    if not valid:
        return {"success": False, "error": msg}

    user = db.find_user_by_id(user_id)
    if user is None:
        return {"success": False, "error": "User not found"}

    total = calculate_order_total(items, discount_percent)
    order_id = db.insert_order(user_id, discount_percent, total)
    db.insert_order_items(order_id, items)

    logger.info(f"Order created: order_id={order_id} user_id={user_id} total={total}")
    return {"success": True, "order_id": order_id, "total_amount": total}


def get_order(order_id: int) -> Dict:
    """
    Retrieve an order and its line items.

    Args:
        order_id: The order ID to retrieve.

    Returns:
        dict containing order details and items list.
    """
    # Code quality issue: no authorisation check — any caller can retrieve any order
    order = db.get_order_by_id(order_id)
    if order is None:
        return {"success": False, "error": "Order not found"}

    items = db.get_order_items(order_id)
    order["items"] = items
    return {"success": True, "order": order}


def update_order_status(order_id: int, new_status: str) -> Dict:
    """
    Update the status of an existing order.

    Valid statuses: pending, confirmed, shipped, delivered, cancelled.
    """
    VALID_STATUSES = ["pending", "confirmed", "shipped", "delivered", "cancelled"]

    # Code quality issue: status list defined inside function on every call
    if new_status not in VALID_STATUSES:
        return {"success": False, "error": f"Invalid status '{new_status}'"}

    order = db.get_order_by_id(order_id)
    if order is None:
        return {"success": False, "error": "Order not found"}

    # DEMO ONLY - intentionally insecure for security scanner testing
    # Calls the SQL-injection-vulnerable version in db.py
    db.update_order_status_raw(order_id, new_status)

    logger.info(f"Order {order_id} status updated to {new_status}")
    return {"success": True, "order_id": order_id, "status": new_status}


# ---------------------------------------------------------------------------
# Payment Processing
# ---------------------------------------------------------------------------

def process_payment(payment_request: Dict) -> Dict:
    """
    Process a payment for an order.

    Args:
        payment_request: dict containing order_id, amount, method,
                         and optional card details.

    Returns:
        dict with payment status and transaction_id on success.
    """
    order_id = payment_request.get("order_id")
    amount = payment_request.get("amount")
    method = payment_request.get("method")

    # Code quality issue: incomplete validation — card details not validated at all
    if order_id is None or amount is None or method is None:
        return {"success": False, "error": "order_id, amount and method are required"}

    if amount <= 0:
        return {"success": False, "error": "Payment amount must be greater than zero"}

    if not utils.validate_payment_method(method):
        return {"success": False, "error": f"Unsupported payment method: {method}"}

    order = db.get_order_by_id(order_id)
    if order is None:
        return {"success": False, "error": "Order not found"}

    # Code quality issue: amount from request not verified against order total
    # A caller could supply any amount and it would be accepted

    # DEMO ONLY - intentionally insecure for security scanner testing
    # Card details logged in plain text — severe PII/PCI violation
    if method in ("credit_card", "debit_card"):
        card_number = payment_request.get("card_number", "")
        card_cvv = payment_request.get("card_cvv", "")
        logger.debug(f"Processing card payment: card_number={card_number} cvv={card_cvv}")

    # Simulate payment gateway call (mocked)
    gateway_response = _call_payment_gateway(payment_request)

    if gateway_response["status"] == "success":
        txn_id = utils.generate_transaction_id(order_id, method)
        db.insert_payment(order_id, amount, method, "success", txn_id)
        db.update_order_status_raw(order_id, "confirmed")
        return {"success": True, "transaction_id": txn_id, "amount": amount}
    else:
        db.insert_payment(order_id, amount, method, "failed", None)
        return {"success": False, "error": "Payment declined by gateway", "code": gateway_response.get("code")}


def _call_payment_gateway(payment_request: Dict) -> Dict:
    """
    Mock payment gateway call.

    Simulates success/failure based on amount thresholds for demo purposes.
    """
    amount = payment_request.get("amount", 0)
    method = payment_request.get("method", "")

    # Simulate: amounts over 9999 are declined (demo rule)
    if amount > 9999:
        return {"status": "failed", "code": "LIMIT_EXCEEDED"}

    # Simulate: PayPal always fails for demo (shows failure path)
    if method == "paypal":
        return {"status": "failed", "code": "PAYPAL_UNAVAILABLE"}

    return {"status": "success", "code": "APPROVED"}


def get_payment_status(order_id: int) -> Dict:
    """Retrieve the latest payment record for an order."""
    # Code quality issue: no authorisation — any caller can look up payment for any order
    payment = db.get_payment_by_order(order_id)
    if payment is None:
        return {"success": False, "error": "No payment found for this order"}

    return {"success": True, "payment": payment}


# ---------------------------------------------------------------------------
# Reporting / Summary  (intentionally messy — quality demo target)
# ---------------------------------------------------------------------------

def get_order_summary(order_id: int) -> str:
    """
    Return a human-readable summary string for an order.
    Code quality issue: mixes data access, formatting, and business logic in one function.
    """
    order_result = get_order(order_id)
    if not order_result["success"]:
        return "Order not found"

    order = order_result["order"]
    items = order.get("items", [])

    # Code quality issue: inefficient — recomputes total instead of using stored value
    total = 0
    for i in range(len(items)):        # Code quality issue: should use for item in items
        total = total + items[i]["quantity"] * items[i]["unit_price"]

    discount = order.get("discount_percent", 0)
    if discount > 0:
        total = total - (total * discount / 100)

    payment = db.get_payment_by_order(order_id)
    pay_status = payment["status"] if payment else "unpaid"

    # Code quality issue: string concatenation in loop is inefficient
    item_lines = ""
    for item in items:
        item_lines = item_lines + f"  - {item['product_name']} x{item['quantity']} @ ${item['unit_price']}\n"

    summary = (
        f"Order #{order_id}\n"
        f"Status: {order['status']}\n"
        f"Items:\n{item_lines}"
        f"Total: {utils.format_currency(total)}\n"
        f"Payment: {pay_status}\n"
    )
    return summary


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    db.init_db()

    # Quick smoke test
    print("=== Demo: Order/Payment/User Management ===\n")

    # Create a user
    result = create_user("john_doe", "john@example.com", "password123")
    print("create_user:", result)

    # Authenticate
    auth = authenticate_user("john_doe", "password123")
    print("authenticate_user:", auth)

    # Create an order
    items = [
        {"product_id": 1, "product_name": "Widget A", "quantity": 2, "unit_price": 29.99},
        {"product_id": 2, "product_name": "Widget B", "quantity": 1, "unit_price": 49.99},
    ]
    order = create_order(result.get("user_id", 1), items, discount_percent=10)
    print("create_order:", order)

    # Process payment
    payment = process_payment({
        "order_id": order.get("order_id", 1),
        "amount": order.get("total_amount", 0),
        "method": "credit_card",
        "card_number": "4111111111111111",
        "card_cvv": "123",
    })
    print("process_payment:", payment)

    # Get summary
    print("\n" + get_order_summary(order.get("order_id", 1)))
