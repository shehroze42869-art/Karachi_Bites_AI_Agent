
import csv
import json
import re
import uuid
from pathlib import Path
from datetime import datetime, date

# --------------------------------
# PROJECT FOLDERS
# --------------------------------

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

ORDERS_FILE = DATA_DIR / "orders.csv"
RESERVATIONS_FILE = DATA_DIR / "reservations.csv"
COMPLAINTS_FILE = DATA_DIR / "complaints.csv"


# --------------------------------
# LOAD RESTAURANT INFORMATION
# --------------------------------

with open(
    BASE_DIR / "restaurant_data.json",
    "r",
    encoding="utf-8"
) as file:
    restaurant_data = json.load(file)

MENU = {
    item["name"].lower(): item["price"]
    for item in restaurant_data["menu"]
}


# --------------------------------
# FOOD ORDER CALCULATOR
# --------------------------------

def calculate_order(items):

    subtotal = 0

    for item in items:

        name = item["name"].lower()
        quantity = int(item["quantity"])

        if name not in MENU:
            raise ValueError(f"{name} is not on our menu.")

        if quantity < 1 or quantity > 20:
            raise ValueError("Quantity must be between 1 and 20.")

        subtotal += MENU[name] * quantity

    minimum = restaurant_data["policies"]["minimum_order"]

    if subtotal < minimum:
        raise ValueError(
            f"Minimum order amount is PKR {minimum}."
        )

    delivery_fee = restaurant_data["policies"]["delivery_fee"]

    return {
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "total": subtotal + delivery_fee
    }


# --------------------------------
# SAVE FOOD ORDER
# --------------------------------

def save_order(
    customer_name,
    email,
    phone,
    items,
    address,
    payment_method
):

    if not customer_name.strip():
        raise ValueError("Customer name is required.")

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        raise ValueError("Please enter a valid email address.")

    if not phone.strip():
        raise ValueError("Phone number is required.")

    if not address.strip():
        raise ValueError("Address or pickup selection is required.")

    allowed_payments = restaurant_data["policies"]["payment"]

    if payment_method not in allowed_payments:
        raise ValueError("Invalid payment method.")

    bill = calculate_order(items)

    # Pickup orders have no delivery fee
    if address.strip().lower().startswith("pickup -"):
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

    file_exists = ORDERS_FILE.exists()

    with open(
        ORDERS_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=order.keys()
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(order)

    return order


# --------------------------------
# TABLE RESERVATION SYSTEM
# --------------------------------

def save_reservation(
    customer_name,
    phone,
    reservation_date,
    reservation_time,
    guests
):

    if not customer_name.strip():
        raise ValueError("Customer name is required.")

    if not phone.strip():
        raise ValueError("Phone number is required.")

    try:
        booking_date = date.fromisoformat(
            str(reservation_date)
        )
    except ValueError:
        raise ValueError("Invalid reservation date.")

    if booking_date < date.today():
        raise ValueError("Please select today or a future date.")

    try:
        booking_time = datetime.strptime(
            str(reservation_time),
            "%H:%M"
        ).time()
    except ValueError:
        raise ValueError("Invalid reservation time.")

    if not (
        datetime.strptime("12:00", "%H:%M").time()
        <= booking_time
        <= datetime.strptime("22:00", "%H:%M").time()
    ):
        raise ValueError(
            "Reservations are available between 12 PM and 10 PM."
        )

    guests = int(guests)

    if guests < 1 or guests > 12:
        raise ValueError("Guest count must be between 1 and 12.")

    if RESERVATIONS_FILE.exists():

        with open(
            RESERVATIONS_FILE,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for reservation in reader:

                if (
                    reservation["reservation_date"] == booking_date.isoformat()
                    and reservation["reservation_time"] == booking_time.strftime("%H:%M")
                    and reservation["status"] == "Confirmed"
                ):
                    raise ValueError(
                        "This time slot is already reserved. "
                        "Please choose another time."
                    )

    reservation_id = "KBR-" + uuid.uuid4().hex[:8].upper()

    reservation = {
        "reservation_id": reservation_id,
        "booking_created": datetime.now().isoformat(timespec="seconds"),
        "customer_name": customer_name.strip(),
        "phone": phone.strip(),
        "reservation_date": booking_date.isoformat(),
        "reservation_time": booking_time.strftime("%H:%M"),
        "guests": guests,
        "status": "Confirmed"
    }

    file_exists = RESERVATIONS_FILE.exists()

    with open(
        RESERVATIONS_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=reservation.keys()
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(reservation)

    return reservation


# --------------------------------
# CUSTOMER COMPLAINT MANAGEMENT
# --------------------------------

def save_complaint(
    customer_name,
    phone,
    category,
    description,
    order_id=""
):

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
        raise ValueError("Complaint cannot exceed 1000 characters.")

    complaint_id = "KBC-" + uuid.uuid4().hex[:8].upper()

    complaint = {
        "complaint_id": complaint_id,
        "date": datetime.now().isoformat(timespec="seconds"),
        "customer_name": customer_name.strip(),
        "phone": phone.strip(),
        "category": category,
        "order_id": order_id.strip(),
        "description": description.strip(),
        "status": "Pending"
    }

    file_exists = COMPLAINTS_FILE.exists()

    with open(
        COMPLAINTS_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=complaint.keys()
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(complaint)

    return complaint
