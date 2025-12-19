import streamlit as st
import pandas as pd
import requests
from datetime import datetime

API_URL = "http://127.0.0.1:8000/predict"

st.set_page_config(page_title="Support Ticket Dashboard", layout="wide")

st.title("Support Ticket Classification Dashboard")

if "tickets" not in st.session_state:
    st.session_state.tickets = pd.DataFrame(
        columns=[
            "Ticket ID",
            "Ticket Text",
            "Category",
            "Priority",
            "Assigned Team",
            "Confidence",
            "Created At"
        ]
    )

st.subheader("Add New Ticket")

ticket_text = st.text_area(
    "Ticket Description",
    placeholder="e.g. Payment failed but money deducted..."
)

submit = st.button("Submit Ticket")

if submit and ticket_text.strip():
    response = requests.post(
        API_URL,
        json={"ticket_text": ticket_text}
    )

    if response.status_code == 200:
        result = response.json()

        new_ticket = {
            "Ticket ID": len(st.session_state.tickets) + 1,
            "Ticket Text": ticket_text,
            "Category": result["category"],
            "Priority": result["priority"],
            "Assigned Team": result["assigned_team"],
            "Confidence": round(result["confidence"], 3),
            "Created At": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        st.session_state.tickets = pd.concat(
            [st.session_state.tickets, pd.DataFrame([new_ticket])],
            ignore_index=True
        )

        st.success(" Ticket added successfully")
    else:
        st.error(" API Error")

st.subheader("Existing Tickets")

if st.session_state.tickets.empty:
    st.info("No tickets yet. Add one above.")
else:
    st.dataframe(
        st.session_state.tickets,
        use_container_width=True
    )

st.subheader(" Filter Tickets")

col1, col2 = st.columns(2)

with col1:
    category_filter = st.selectbox(
        "Filter by Category",
        ["All"] + sorted(st.session_state.tickets["Category"].unique().tolist())
        if not st.session_state.tickets.empty else ["All"]
    )

with col2:
    priority_filter = st.selectbox(
        "Filter by Priority",
        ["All", "Low", "Medium", "High", "Critical"]
    )

if not st.session_state.tickets.empty:
    filtered = st.session_state.tickets.copy()

    if category_filter != "All":
        filtered = filtered[filtered["Category"] == category_filter]

    if priority_filter != "All":
        filtered = filtered[filtered["Priority"] == priority_filter]

    st.dataframe(filtered, use_container_width=True)
