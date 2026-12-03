# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 15:27:02 2026

@author: USER
"""


import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="WattWise - Electricity Predictor",
    page_icon="⚡",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------

st.title("⚡ WattWise")
st.subheader("Smart Electricity Consumption & Bill Predictor")

st.write(
    "Monitor your household electricity consumption "
    "and estimate your monthly electricity expenses."
)

st.divider()

# ---------------- SESSION STORAGE ----------------

if "appliances" not in st.session_state:
    st.session_state.appliances = []

# ---------------- SIDEBAR ----------------

st.sidebar.title("WattWise Menu")

page = st.sidebar.radio(
    "Navigate",
    ["Home", "Bill Calculator", "Consumption Analysis", "History"]
)

# ---------------- HOME PAGE ----------------

if page == "Home":

    st.header("Welcome to WattWise!")

    st.write("""
    WattWise helps households understand their electricity usage.

    **What you can do:**

    - Calculate appliance-wise electricity consumption.
    - Estimate monthly electricity bills.
    - Compare energy consumption.
    - Identify high-consuming appliances.
    - Save your calculation history.
    """)

    st.info(
        "Go to Bill Calculator to start calculating "
        "your household electricity consumption."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Application", "WattWise")
    col2.metric("Technology", "Python")
    col3.metric("Purpose", "Bill Prediction")


# ---------------- BILL CALCULATOR ----------------

elif page == "Bill Calculator":

    st.header("Electricity Bill Calculator")

    st.write("Enter your household appliance details.")

    with st.form("appliance_form"):

        name = st.text_input("Appliance Name")

        col1, col2 = st.columns(2)

        with col1:
            wattage = st.number_input(
                "Power Rating (Watts)",
                min_value=1,
                max_value=20000,
                value=100
            )

        with col2:
            quantity = st.number_input(
                "Number of appliances",
                min_value=1,
                max_value=100,
                value=1
            )

        col3, col4 = st.columns(2)

        with col3:
            hours = st.number_input(
                "Usage per day (Hours)",
                min_value=0.0,
                max_value=24.0,
                value=5.0
            )

        with col4:
            days = st.number_input(
                "Usage days per month",
                min_value=1,
                max_value=31,
                value=30
            )

        submitted = st.form_submit_button(
            "Add Appliance",
            use_container_width=True
        )

        if submitted:

            if name.strip():

                monthly_units = (
                    wattage * quantity * hours * days
                ) / 1000

                st.session_state.appliances.append({
                    "Appliance": name.strip(),
                    "Quantity": quantity,
                    "Wattage": wattage,
                    "Hours/Day": hours,
                    "Days/Month": days,
                    "Monthly Units": monthly_units
                })

                st.success("Appliance added successfully!")

            else:
                st.error("Please enter an appliance name.")

    # DISPLAY APPLIANCES

    if st.session_state.appliances:

        st.divider()

        st.subheader("Your Appliances")

        df = pd.DataFrame(st.session_state.appliances)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # TOTAL CONSUMPTION

        total_units = df["Monthly Units"].sum()

        rate = st.number_input(
            "Estimated electricity rate (₹ per unit)",
            min_value=0.0,
            value=5.0,
            step=0.5
        )

        estimated_bill = total_units * rate

        daily_units = total_units / 30

        st.divider()

        st.subheader("Your Electricity Report")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Monthly Consumption",
            f"{total_units:.2f} units"
        )

        col2.metric(
            "Daily Consumption",
            f"{daily_units:.2f} units"
        )

        col3.metric(
            "Estimated Bill",
            f"₹{estimated_bill:.2f}"
        )

        # SAVE HISTORY

        if st.button("Save This Calculation"):

            history_file = "electricity_history.csv"

            record = pd.DataFrame([{
                "Date": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
                "Monthly Units": total_units,
                "Rate": rate,
                "Estimated Bill": estimated_bill
            }])

            if os.path.exists(history_file):

                record.to_csv(
                    history_file,
                    mode="a",
                    header=False,
                    index=False
                )

            else:

                record.to_csv(
                    history_file,
                    index=False
                )

            st.success("Calculation saved successfully!")

        if st.button("Clear All Appliances"):

            st.session_state.appliances = []
            st.rerun()


# ---------------- CONSUMPTION ANALYSIS ----------------

elif page == "Consumption Analysis":

    st.header("Electricity Consumption Analysis")

    if st.session_state.appliances:

        df = pd.DataFrame(st.session_state.appliances)

        # BAR CHART

        st.subheader("Appliance-wise Consumption")

        bar_chart = px.bar(
            df,
            x="Appliance",
            y="Monthly Units",
            color="Monthly Units",
            title="Monthly Electricity Consumption",
            labels={
                "Monthly Units": "Consumption (kWh)"
            }
        )

        st.plotly_chart(
            bar_chart,
            use_container_width=True
        )

        # PIE CHART

        st.subheader("Consumption Distribution")

        pie_chart = px.pie(
            df,
            names="Appliance",
            values="Monthly Units",
            hole=0.4
        )

        st.plotly_chart(
            pie_chart,
            use_container_width=True
        )

        # HIGHEST CONSUMING APPLIANCE

        highest = df.loc[
            df["Monthly Units"].idxmax()
        ]

        st.success(
            f"Highest consuming appliance: "
            f"{highest['Appliance']} "
            f"({highest['Monthly Units']:.2f} units/month)"
        )

    else:

        st.warning(
            "Please add appliances in the Bill Calculator first."
        )


# ---------------- HISTORY ----------------

elif page == "History":

    st.header("Consumption History")

    history_file = "electricity_history.csv"

    if os.path.exists(history_file):

        history = pd.read_csv(history_file)

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        chart = px.line(
            history,
            x="Date",
            y="Monthly Units",
            markers=True,
            title="Saved Consumption Records"
        )

        st.plotly_chart(
            chart,
            use_container_width=True
        )

    else:

        st.info(
            "No saved records yet. Calculate a bill and save it first."
        )

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "WattWise | Developed using Python | "
    "Electricity consumption estimation system"
)
