
import csv
import json
import re
import uuid
from pathlib import Path
from datetime import datetime, date

# ==========================================
# PROJECT FOLDERS
# ==========================================

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

ORDERS_FILE = DATA_DIR / "orders.csv"
RESERVATIONS_FILE = DATA_DIR / "reservations.csv"
COMPLAINTS_FILE = DATA_DIR / "complaints.csv"
FEEDBACK_FILE = DATA_DIR / "feedback.csv"

# ==========================================
# RESTAURANT INFORMATION
# ==========================================

with open(BASE_DIR / "restaurant_data.json", "r", encoding="utf-8") as file:
    restaurant_data = json.load(file)

MENU = {
    item["name"].lower(): float(item["price"])
    for item in restaurant_data["menu"]
}

POLICIES = restaurant_data["policies"]


# ==========================================
# CSV HELPER
# ==========================================

def save_csv(file_path, record):
    file_exists = file_path.exists()

    with open(file_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=record.keys())

        if not file_exists or file_path.stat().st_size == 0:
            writer.writeheader()

        writer.writerow(record)


# ==========================================
# FOOD ORDER CALCULATOR
# ==========================================

def calculate_order(items):
    if not items:
        raise ValueError("Please select at least one food item.")

    subtotal = 0

    for item in items:
        name = item["name"].strip().lower()
        quantity = int(item["quantity"])

        if name not in MENU:
            raise ValueError(f"{name} is not on our menu.")

        if quantity < 1 or quantity > 20:
            raise ValueError("Quantity must be between 1 and 20.")

        subtotal += MENU[name] * quantity

    minimum = float(POLICIES["minimum_order"])

    if subtotal < minimum:
        raise ValueError(f"Minimum order amount is PKR {minimum:g}.")

    delivery_fee = float(POLICIES["delivery_fee"])

    return {
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "total": subtotal + delivery_fee
    }


# ==========================================
# SAVE FOOD ORDER
# ==========================================

def save_order(customer_name, email, phone, items, address, payment_method):

    if not customer_name.strip():
        raise ValueError("Customer name is required.")

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
        raise ValueError("Please enter a valid email address.")

    if not phone.strip():
        raise ValueError("Phone number is required.")

    if not address.strip():
        raise ValueError("Delivery address or pickup selection is required.")

    if payment_method not in POLICIES["payment"]:
        raise ValueError("Invalid payment method.")

    bill = calculate_order(items)

    is_pickup = address.strip().lower().startswith("pickup")

    if is_pickup:
        bill["delivery_fee"] = 0
        bill["total"] = bill["subtotal"]

    order_id = "KB-" + uuid.uuid4().hex[:8].upper()

    order_items = ", ".join(
        f'{item["name"]} x {item["quantity"]}'
        for item in items
    )

    order = {
        "order_id": order_id,
        "date": datetime.now().isoformat(timespec="seconds"),
        "customer_name": customer_name.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "items": order_items,
        "subtotal": bill["subtotal"],
        "delivery_fee": bill["delivery_fee"],
        "total": bill["total"],
        "address": address.strip(),
        "payment_method": payment_method,
        "status": "Confirmed"
    }

    save_csv(ORDERS_FILE, order)

    return order


# ==========================================
# TABLE RESERVATION SYSTEM
# ==========================================

def save_reservation(customer_name, phone, reservation_date, reservation_time, guests):

    if not customer_name.strip():
        raise ValueError("Customer name is required.")

    if not phone.strip():
        raise ValueError("Phone number is required.")

    try:
        booking_date = date.fromisoformat(str(reservation_date))
    except ValueError:
        raise ValueError("Invalid reservation date.")

    if booking_date < date.today():
        raise ValueError("Please select today or a future date.")

    try:
        time_text = str(reservation_time).strip()

        try:
            booking_time = datetime.strptime(time_text, "%H:%M").time()
        except ValueError:
            booking_time = datetime.strptime(time_text, "%I:%M %p").time()

    except ValueError:
        raise ValueError("Invalid reservation time.")

    if not (
        datetime.strptime("12:00", "%H:%M").time()
        <= booking_time
        <= datetime.strptime("22:00", "%H:%M").time()
    ):
        raise ValueError("Reservations are available between 12 PM and 10 PM.")

    guests = int(guests)

    if guests < 1 or guests > 12:
        raise ValueError("Guest count must be between 1 and 12.")

    normalized_time = booking_time.strftime("%H:%M")

    if RESERVATIONS_FILE.exists():
        with open(RESERVATIONS_FILE, "r", newline="", encoding="utf-8") as file:
            for reservation in csv.DictReader(file):
                if (
                    reservation["reservation_date"] == booking_date.isoformat()
                    and reservation["reservation_time"] == normalized_time
                    and reservation["status"] == "Confirmed"
                ):
                    raise ValueError(
                        "This time slot is already reserved. Please choose another time."
                    )

    reservation = {
        "reservation_id": "KBR-" + uuid.uuid4().hex[:8].upper(),
        "booking_created": datetime.now().isoformat(timespec="seconds"),
        "customer_name": customer_name.strip(),
        "phone": phone.strip(),
        "reservation_date": booking_date.isoformat(),
        "reservation_time": normalized_time,
        "guests": guests,
        "status": "Confirmed"
    }

    save_csv(RESERVATIONS_FILE, reservation)

    return reservation


# ==========================================
# CUSTOMER COMPLAINT MANAGEMENT
# ==========================================

def save_complaint(customer_name, phone, category, description, order_id=""):

    if not customer_name.strip():
        raise ValueError("Customer name is required.")

    if not phone.strip():
        raise ValueError("Phone number is required.")

    allowed_categories = [
        "Late Delivery",
        "Wrong Order",
        "Food Quality",
        "Missing Items",
        "Payment Issue",
        "Staff Behaviour",
        "Other"
    ]

    if category not in allowed_categories:
        raise ValueError("Please select a valid complaint category.")

    if not description.strip():
        raise ValueError("Please describe your complaint.")

    if len(description.strip()) < 10:
        raise ValueError("Please provide at least 10 characters.")

    if len(description.strip()) > 1000:
        raise ValueError("Your complaint cannot exceed 1000 characters.")

    complaint = {
        "complaint_id": "KBC-" + uuid.uuid4().hex[:8].upper(),
        "date": datetime.now().isoformat(timespec="seconds"),
        "customer_name": customer_name.strip(),
        "phone": phone.strip(),
        "category": category,
        "order_id": order_id.strip(),
        "description": description.strip(),
        "status": "Pending"
    }

    save_csv(COMPLAINTS_FILE, complaint)

    return complaint


# ==========================================
# CUSTOMER FEEDBACK SYSTEM
# ==========================================

def save_feedback(
    customer_name,
    order_id,
    rating,
    food_quality,
    service_rating,
    comments
):

    if not customer_name.strip():
        raise ValueError("Customer name is required.")

    if not comments.strip():
        raise ValueError("Please write your feedback.")

    rating = int(rating)

    if rating < 1 or rating > 5:
        raise ValueError("Rating must be between 1 and 5.")

    allowed_ratings = [
        "Excellent",
        "Good",
        "Average",
        "Poor"
    ]

    if food_quality not in allowed_ratings:
        raise ValueError("Invalid food quality rating.")

    if service_rating not in allowed_ratings:
        raise ValueError("Invalid service rating.")

    feedback = {
        "feedback_id": "KBF-" + uuid.uuid4().hex[:8].upper(),
        "date": datetime.now().isoformat(timespec="seconds"),
        "customer_name": customer_name.strip(),
        "order_id": order_id.strip(),
        "rating": rating,
        "food_quality": food_quality,
        "service_rating": service_rating,
        "comments": comments.strip()
    }

    save_csv(FEEDBACK_FILE, feedback)

    return feedback["feedback_id"]
