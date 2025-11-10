import streamlit as st
import smtplib
from email.mime.text import MIMEText

def send_email(result_text, receiver_email):
    sender_email = "your_email@gmail.com"
    sender_password = "your_app_password"

    msg = MIMEText(result_text)
    msg['Subject'] = "Generation Loss Calculation Result"
    msg['From'] = sender_email
    msg['To'] = receiver_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return "✅ Email sent successfully!"
    except Exception as e:
        return f"❌ Email sending failed: {e}"

st.set_page_config(page_title="Generation Loss Calculator", layout="centered")
st.title("⚡ Generation Loss Calculator")

if "reset" not in st.session_state:
    st.session_state.reset = False

def reset_inputs():
    st.session_state.reset = True

assets = {"CEP (10%)": 0.10, "BFP (50%)": 0.50, "FD FAN (50%)": 0.50}

if st.session_state.reset:
    asset_name = st.selectbox("Asset", list(assets.keys()), index=0)
    selling_price = st.number_input("Selling Price", min_value=0.0, max_value=10.0, value=0.0)
    fuel_price = st.number_input("Fuel Price", min_value=0.5, max_value=3.0, value=0.5)
    frequency = st.number_input("Frequency", min_value=48.5, max_value=51.0, value=49.5)
    hours = st.number_input("Hours", min_value=0.0, value=0.0)
    st.session_state.reset = False
else:
    asset_name = st.selectbox("Asset", list(assets.keys()))
    selling_price = st.number_input("Selling Price", min_value=0.0, max_value=10.0)
    fuel_price = st.number_input("Fuel Price", min_value=0.5, max_value=3.0)
    frequency = st.number_input("Frequency", min_value=48.5, max_value=51.0)
    hours = st.number_input("Hours", min_value=0.0)

calculate = st.button("Calculate")
st.button("Reset", on_click=reset_inputs)

rated_capacity_units = 600 * 1000
loss_percentage = assets[asset_name]

if calculate:
    if 49.97 <= frequency <= 50.03:
        result_text = "✅ No loss (deadband)."
        st.info(result_text)
    else:
        units_lost = round(rated_capacity_units * loss_percentage * hours, 2)
        margin = selling_price - fuel_price
        loss_per_unit = round(margin * 1.2, 2)
        total_loss = round(units_lost * loss_per_unit, 2)

        result_text = (
            f"Asset: {asset_name}\n"
            f"Frequency: {frequency:.2f} Hz\n"
            f"Units Lost: {units_lost:.2f}\n"
            f"Loss per Unit: ₹{loss_per_unit:.2f}\n"
            f"Total Loss: ₹{total_loss:.2f} INR"
        )
        st.success("✅ Done")
        st.code(result_text)

    send = st.text_input("Email result to:")
    if st.button("Send Email"):
        st.write(send_email(result_text, send))
