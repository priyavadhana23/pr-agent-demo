"""
Data models for the Order/Payment/User Management system.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class User:
    user_id: int
    username: str
    email: str
    password_hash: str
    role: str = "customer"
    created_at: str = ""
    is_active: bool = True


@dataclass
class OrderItem:
    product_id: int
    product_name: str
    quantity: int
    unit_price: float


@dataclass
class Order:
    order_id: int
    user_id: int
    items: List[OrderItem] = field(default_factory=list)
    status: str = "pending"          # pending, confirmed, shipped, delivered, cancelled
    discount_percent: float = 0.0
    total_amount: float = 0.0
    created_at: str = ""
    updated_at: str = ""


@dataclass
class Payment:
    payment_id: int
    order_id: int
    amount: float
    method: str          # credit_card, debit_card, paypal
    status: str = "pending"   # pending, success, failed
    transaction_id: Optional[str] = None
    processed_at: str = ""


@dataclass
class PaymentRequest:
    order_id: int
    amount: float
    method: str
    card_number: Optional[str] = None
    card_expiry: Optional[str] = None
    card_cvv: Optional[str] = None
