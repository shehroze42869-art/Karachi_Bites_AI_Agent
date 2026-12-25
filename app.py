
import streamlit as st
import json
import csv
from pathlib import Path
from datetime import date

from agent import ask_restaurant_agent

from database import (
    calculate_order,
    save_order,
    save_reservation,
    save_complaint,
    save_feedback,
    ORDERS_FILE,
    RESERVATIONS_FILE,
    COMPLAINTS_FILE,
    FEEDBACK_FILE
)

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Karachi Bites",
    page_icon="🍔",
    layout="wide"
)

BASE_DIR = Path(__file__).parent

with open(BASE_DIR / "restaurant_data.json", "r", encoding="utf-8") as f:
    restaurant_data = json.load(f)

menu = restaurant_data["menu"]
payment_methods = restaurant_data["policies"]["payment"]

# ==========================================
# COLOURFUL BRANDING AND DESIGN
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=Poppins:wght@400;500;600;700;800&display=swap');

.stApp {
    background: linear-gradient(135deg,#FFF7E6,#E0F7FA,#FCE4EC);
    color: #17324D;
    font-family: 'Poppins', sans-serif;
}

h1,h2,h3,h4 {
    color: #075E54 !important;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 800 !important;
}

p,label,li {
    color: #17324D !important;
}

[data-testid="stSidebar"] {
    background: #D1FAE5;
}

input,textarea {
    background: white !important;
    color: #123B32 !important;
    -webkit-text-fill-color: #123B32 !important;
    border: 2px solid #10B981 !important;
}

[data-baseweb="select"] > div {
    background: white !important;
    color: #123B32 !important;
}

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(90deg,#E11D48,#F97316,#FBBF24) !important;
    color: white !important;
    border-radius: 12px !important;
    font-weight: bold !important;
    border: none !important;
    padding: 10px !important;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    transform: scale(1.02);
}

[data-testid="stMetric"] {
    background: #DBEAFE;
    padding: 16px;
    border-radius: 14px;
}

[data-testid="stMetric"] label,
[data-testid="stMetricValue"] {
    color: #123B32 !important;
}

[data-testid="stChatMessage"] {
    background: white;
    border: 2px solid #A7F3D0;
    border-radius: 15px;
}

.food-card {
    background: white;
    border: 2px solid #FDBA74;
    border-radius: 14px;
    padding: 15px;
    margin-bottom: 10px;
}

.brand-header {
    background: linear-gradient(110deg,#082F49,#064E3B,#9A3412);
    padding: 30px;
    border-radius: 22px;
    text-align: center;
    border: 3px solid #FBBF24;
    box-shadow: 0 8px 25px rgba(0,0,0,0.15);
}

.brand-title {
    font-family: 'Playfair Display', serif !important;
    font-size: 48px;
    font-weight: 800;
    color: #FFD166 !important;
    margin: 0;
    letter-spacing: 1px;
}

.brand-subtitle {
    color: white !important;
    font-size: 19px;
    font-weight: 600;
}

.brand-monogram {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 95px;
    height: 95px;
    border-radius: 25px;
    background: linear-gradient(135deg,#EF4444,#F97316,#FACC15);
    border: 4px solid #FFFFFF;
    box-shadow: 0 5px 18px rgba(0,0,0,0.3);
    font-family: 'Playfair Display',serif;
    font-size: 43px;
    font-weight: 900;
    color: white;
    text-shadow: 2px 3px 4px #713F12;
    margin: auto;
}

.brand-tagline {
    color: #FEF3C7 !important;
    font-size: 14px;
    font-weight: 500;
    letter-spacing: 2px;
}

.feedback-card {
    background: linear-gradient(135deg,#FFF7ED,#FFEDD5);
    border: 2px solid #F97316;
    border-radius: 18px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# BRAND HEADER AND KB MONOGRAM
# ==========================================

logo_col, title_col, logo_col2 = st.columns([1,4,1])

with logo_col:
    st.markdown("""
    <div class="brand-monogram">KB</div>
    """, unsafe_allow_html=True)

with title_col:
    st.markdown("""
    <div class="brand-header">
        <h1 class="brand-title">Karachi Bites</h1>
        <p class="brand-subtitle">
            AI Restaurant Assistant
        </p>
        <p class="brand-tagline">
            FRESH FOOD • FRIENDLY SERVICE • EASY ORDERING
        </p>
    </div>
    """, unsafe_allow_html=True)

with logo_col2:
    st.markdown("""
    <div class="brand-monogram">KB</div>
    """, unsafe_allow_html=True)

st.write("")


# ==========================================
# SIX MAIN TABS
# ==========================================

(
    chat_tab,
    order_tab,
    reservation_tab,
    complaint_tab,
    feedback_tab,
    admin_tab
) = st.tabs([
    "💬 AI Chat",
    "🍔 Order Food",
    "🍽️ Reservations",
    "📢 Complaints",
    "⭐ Customer Feedback",
    "🔐 Admin Dashboard"
])


# ==========================================
# TAB 1: AI CHAT
# ==========================================

with chat_tab:

    st.subheader("💬 Chat with Karachi Bites AI")

    st.write(
        "Ask about our menu, prices, opening hours and delivery."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_message = st.chat_input(
        "Ask Karachi Bites anything...",
        key="restaurant_chat"
    )

    if user_message:

        st.session_state.messages.append({
            "role": "user",
            "content": user_message
        })

        with st.chat_message("user"):
            st.markdown(user_message)

        with st.chat_message("assistant"):

            with st.spinner("AI is thinking..."):

                try:
                    response = ask_restaurant_agent(user_message)
                    st.markdown(response)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response
                    })

                except Exception as e:
                    st.error("AI connection problem.")
                    st.caption(str(e))


# ==========================================
# TAB 2: FOOD ORDERING
# ==========================================

with order_tab:

    st.subheader("🍔 Order Your Favourite Food")

    with st.form("food_order_form"):

        customer_name = st.text_input("Customer Name")
        customer_email = st.text_input("Email Address")
        customer_phone = st.text_input("Phone Number")

        st.markdown("### 🍟 Our Menu")

        quantities = {}

        for index, item in enumerate(menu):

            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(f"""
                <div class="food-card">
                    <h3>{item['name']}</h3>
                    <h4>PKR {item['price']}</h4>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                quantities[item["name"]] = st.number_input(
                    "Quantity",
                    min_value=0,
                    max_value=20,
                    value=0,
                    key=f"food_{index}"
                )

        order_type = st.radio(
            "Order Type",
            ["Delivery", "Pickup"],
            horizontal=True
        )

        address = ""

        if order_type == "Delivery":
            address = st.text_area("Delivery Address")

        payment_method = st.selectbox(
            "Payment Method",
            payment_methods
        )

        submitted = st.form_submit_button(
            "Calculate My Bill",
            use_container_width=True
        )

    if submitted:

        selected_items = [
            {"name": name, "quantity": quantity}
            for name, quantity in quantities.items()
            if quantity > 0
        ]

        if not customer_name.strip():
            st.error("Please enter your name.")

        elif not customer_email.strip():
            st.error("Please enter your email.")

        elif not customer_phone.strip():
            st.error("Please enter your phone number.")

        elif not selected_items:
            st.warning("Please select at least one food item.")

        elif order_type == "Delivery" and not address.strip():
            st.error("Please enter your delivery address.")

        else:
            try:
                bill = calculate_order(selected_items)

                delivery_fee = (
                    bill["delivery_fee"]
                    if order_type == "Delivery"
                    else 0
                )

                total = bill["subtotal"] + delivery_fee

                st.session_state.pending_order = {
                    "name": customer_name,
                    "email": customer_email,
                    "phone": customer_phone,
                    "items": selected_items,
                    "address": address if order_type == "Delivery" else "Pickup",
                    "payment": payment_method,
                    "subtotal": bill["subtotal"],
                    "delivery_fee": delivery_fee,
                    "total": total
                }

            except Exception as e:
                st.error(f"Order calculation failed: {e}")

    if "pending_order" in st.session_state:

        pending = st.session_state.pending_order

        st.markdown("### 🧾 Your Bill")

        st.write(f"Subtotal: PKR {pending['subtotal']}")
        st.write(f"Delivery: PKR {pending['delivery_fee']}")

        st.markdown(f"""
        <div style="
        background:linear-gradient(120deg,#047857,#10B981);
        padding:22px;border-radius:16px;text-align:center;">
        <h2 style="color:white!important;">
        TOTAL: PKR {pending['total']}
        </h2>
        </div>
        """, unsafe_allow_html=True)

        if st.button("✅ Confirm My Order"):

            try:
                order = save_order(
                    customer_name=pending["name"],
                    email=pending["email"],
                    phone=pending["phone"],
                    items=pending["items"],
                    address=pending["address"],
                    payment_method=pending["payment"]
                )

                st.success("Your order has been saved!")

                st.markdown(f"""
                <div style="
                background:linear-gradient(120deg,#2563EB,#0891B2);
                padding:20px;border-radius:15px;">
                <h3 style="color:white!important;">
                Order Confirmed!
                </h3>
                <h2 style="color:white!important;">
                {order['order_id']}
                </h2>
                <p style="color:white!important;">
                Total: PKR {order['total']}
                </p>
                </div>
                """, unsafe_allow_html=True)

                del st.session_state.pending_order

            except Exception as e:
                st.error(f"Could not save order: {e}")


# ==========================================
# TAB 3: TABLE RESERVATIONS
# ==========================================

with reservation_tab:

    st.subheader("🍽️ Reserve Your Table")

    with st.form("reservation_form"):

        name = st.text_input("Customer Name", key="reservation_name")
        phone = st.text_input("Phone Number", key="reservation_phone")

        reservation_date = st.date_input(
            "Reservation Date",
            min_value=date.today()
        )

        reservation_time = st.selectbox(
            "Reservation Time",
            [
                "12:00 PM", "01:00 PM", "02:00 PM",
                "03:00 PM", "04:00 PM", "05:00 PM",
                "06:00 PM", "07:00 PM", "08:00 PM",
                "09:00 PM", "10:00 PM"
            ]
        )

        guests = st.number_input(
            "Number of Guests",
            min_value=1,
            max_value=20,
            value=2
        )

        reserve = st.form_submit_button(
            "Confirm Reservation",
            use_container_width=True
        )

    if reserve:

        if not name.strip() or not phone.strip():
            st.error("Please complete your details.")

        else:
            try:
                booking = save_reservation(
                    customer_name=name,
                    phone=phone,
                    reservation_date=reservation_date,
                    reservation_time=reservation_time,
                    guests=guests
                )

                st.success("Reservation saved successfully!")

                st.markdown(f"""
                <div style="
                background:linear-gradient(120deg,#7C3AED,#2563EB);
                padding:22px;border-radius:16px;">
                <h3 style="color:white!important;">
                Table Reserved!
                </h3>
                <h2 style="color:white!important;">
                {booking['reservation_id']}
                </h2>
                <p style="color:white!important;">
                Date: {booking['reservation_date']}
                </p>
                <p style="color:white!important;">
                Time: {booking['reservation_time']}
                </p>
                </div>
                """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Reservation failed: {e}")


# ==========================================
# TAB 4: CUSTOMER COMPLAINTS
# ==========================================

with complaint_tab:

    st.subheader("📢 Customer Complaint Management")

    with st.form("complaint_form"):

        complaint_name = st.text_input("Customer Name")
        complaint_phone = st.text_input("Phone Number")

        category = st.selectbox(
            "Complaint Category",
            [
                "Late Delivery",
                "Wrong Order",
                "Food Quality",
                "Staff Behaviour",
                "Missing Items",
                "Other"
            ]
        )

        order_id = st.text_input("Order ID (Optional)")

        description = st.text_area(
            "Describe Your Complaint"
        )

        submit_complaint = st.form_submit_button(
            "Submit Complaint",
            use_container_width=True
        )

    if submit_complaint:

        if not complaint_name.strip():
            st.error("Enter your name.")

        elif not complaint_phone.strip():
            st.error("Enter your phone number.")

        elif not description.strip():
            st.error("Please describe your complaint.")

        else:
            try:
                complaint = save_complaint(
                    customer_name=complaint_name,
                    phone=complaint_phone,
                    category=category,
                    description=description,
                    order_id=order_id
                )

                st.success("Complaint submitted successfully!")

                st.info(
                    f"Your Complaint ID: {complaint['complaint_id']}"
                )

                st.warning("Current Status: Pending")

            except Exception as e:
                st.error(f"Complaint submission failed: {e}")


# ==========================================
# TAB 5: CUSTOMER FEEDBACK
# ==========================================

with feedback_tab:

    st.subheader("⭐ Customer Feedback")

    st.markdown("""
    <div class="feedback-card">
        <h2 style="color:#9A3412!important;">
            We Value Your Feedback!
        </h2>
        <p>
            Your opinion helps Karachi Bites improve
            its food and customer service.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    with st.form("customer_feedback_form"):

        feedback_name = st.text_input(
            "Your Name",
            key="feedback_name"
        )

        feedback_order_id = st.text_input(
            "Order ID (Optional)",
            key="feedback_order_id"
        )

        st.markdown("### ⭐ Rate Your Experience")

        rating = st.select_slider(
            "Overall Rating",
            options=[1, 2, 3, 4, 5],
            value=5,
            format_func=lambda x: "⭐" * x
        )

        st.caption("1 = Poor | 5 = Excellent")

        food_quality = st.selectbox(
            "Food Quality",
            [
                "Excellent",
                "Very Good",
                "Good",
                "Average",
                "Poor"
            ]
        )

        service_rating = st.selectbox(
            "Service Experience",
            [
                "Excellent",
                "Very Good",
                "Good",
                "Average",
                "Poor"
            ]
        )

        comments = st.text_area(
            "Your Comments",
            placeholder="Tell us about your experience..."
        )

        submit_feedback = st.form_submit_button(
            "⭐ Submit Feedback",
            use_container_width=True
        )

    if submit_feedback:

        if not feedback_name.strip():
            st.error("Please enter your name.")

        elif not comments.strip():
            st.error("Please write your feedback.")

        else:
            try:
                feedback_id = save_feedback(
                    customer_name=feedback_name,
                    order_id=feedback_order_id,
                    rating=rating,
                    food_quality=food_quality,
                    service_rating=service_rating,
                    comments=comments
                )

                st.success(
                    "Thank you! Your feedback was submitted successfully."
                )

                st.markdown(f"""
                <div style="
                background:linear-gradient(120deg,#059669,#10B981);
                padding:22px;border-radius:16px;text-align:center;">
                    <h2 style="color:white!important;">
                        THANK YOU!
                    </h2>
                    <h3 style="color:white!important;">
                        {'⭐' * rating}
                    </h3>
                    <p style="color:white!important;">
                        Feedback ID: {feedback_id}
                    </p>
                </div>
                """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Feedback submission failed: {e}")


# ==========================================
# TAB 6: ADMIN DASHBOARD
# ==========================================

with admin_tab:

    st.subheader("🔐 Karachi Bites Admin Dashboard")

    st.write("Private restaurant management and statistics.")

    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False

    if not st.session_state.admin_logged_in:

        password = st.text_input(
            "Admin Password",
            type="password"
        )

        if st.button("🔓 Login to Dashboard"):

            try:
                correct_password = st.secrets["ADMIN_PASSWORD"]

                if password == correct_password:
                    st.session_state.admin_logged_in = True
                    st.rerun()

                else:
                    st.error("Incorrect password.")

            except Exception:
                st.error(
                    "Admin password not configured. "
                    "Please configure Streamlit Secrets."
                )

    else:

        st.success("Admin login successful!")

        if st.button("🚪 Logout"):
            st.session_state.admin_logged_in = False
            st.rerun()

        def read_admin_csv(file_path):

            if not Path(file_path).exists():
                return []

            with open(
                file_path,
                "r",
                encoding="utf-8",
                newline=""
            ) as f:
                return list(csv.DictReader(f))

        orders = read_admin_csv(ORDERS_FILE)
        reservations = read_admin_csv(RESERVATIONS_FILE)
        complaints = read_admin_csv(COMPLAINTS_FILE)
        feedback_records = read_admin_csv(FEEDBACK_FILE)

        revenue = sum(
            float(order.get("total", 0) or 0)
            for order in orders
        )

        pending_complaints = sum(
            1 for complaint in complaints
            if complaint.get("status", "").lower() == "pending"
        )

        ratings = [
            float(record["rating"])
            for record in feedback_records
            if record.get("rating")
        ]

        average_rating = (
            sum(ratings) / len(ratings)
            if ratings else 0
        )

        # Restaurant statistics

        st.markdown("---")
        st.subheader("📊 Restaurant Statistics")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Orders", len(orders))
            st.metric("Total Reservations", len(reservations))
            st.metric("Total Complaints", len(complaints))

        with col2:
            st.metric("Total Revenue", f"PKR {revenue:,.2f}")
            st.metric("Pending Complaints", pending_complaints)
            st.metric("Total Feedback", len(feedback_records))

        st.markdown("---")

        st.subheader("⭐ Customer Satisfaction")

        rating_col1, rating_col2 = st.columns(2)

        with rating_col1:
            st.metric(
                "Average Customer Rating",
                f"{average_rating:.2f} / 5"
            )

        with rating_col2:
            st.metric(
                "Total Ratings",
                len(ratings)
            )

        # All orders

        st.markdown("---")
        st.subheader("🍔 All Orders")

        if orders:
            st.dataframe(orders, use_container_width=True)
        else:
            st.info("No orders recorded yet.")

        # Reservations

        st.subheader("🍽️ All Reservations")

        if reservations:
            st.dataframe(reservations, use_container_width=True)
        else:
            st.info("No reservations recorded yet.")

        # Complaints

        st.subheader("📢 All Customer Complaints")

        if complaints:
            st.dataframe(complaints, use_container_width=True)
        else:
            st.info("No complaints recorded yet.")

        # Feedback

        st.markdown("---")
        st.subheader("⭐ All Customer Feedback")

        if feedback_records:
            st.dataframe(
                feedback_records,
                use_container_width=True
            )
        else:
            st.info("No customer feedback recorded yet.")

        st.caption(
            "Statistics are calculated from actual CSV records."
        )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:15px;">
    <h3 style="color:#D97706!important;">
        KB • Karachi Bites
    </h3>
    <p>
        Taste the Difference! 🍔
    </p>
    <p>
        © Karachi Bites | AI-Powered Restaurant Assistant
    </p>
</div>
""", unsafe_allow_html=True)
