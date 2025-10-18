import streamlit as st
import pandas as pd
import numpy as np
import altair as alt  # For interactive charts in Streamlit

# App title and description
st.title("Personal Finance Scenario Simulator")
st.markdown("""
This tool helps you model your personal budget under various life events. 
Enter your financial details and select a scenario to forecast your savings over 10 years.
""")

# Sidebar for user inputs
with st.sidebar:
    st.header("Your Financial Inputs")
    initial_savings = st.number_input("Initial Savings ($)", min_value=0.0, value=10000.0, step=100.0)
    monthly_income = st.number_input("Monthly Income ($)", min_value=0.0, value=5000.0, step=100.0)
    monthly_expenses = st.number_input("Monthly Expenses ($)", min_value=0.0, value=3000.0, step=100.0)
    annual_inflation_rate = st.slider("Expected Annual Inflation Rate (%)", min_value=0.0, max_value=10.0, value=2.0, step=0.1) / 100
    annual_investment_return = st.slider("Expected Annual Investment Return (%)", min_value=0.0, max_value=15.0, value=5.0, step=0.1) / 100
    
    st.header("Scenario Selection")
    scenario = st.selectbox("Choose a Scenario", [
        "Baseline (No Major Changes)",
        "Job Loss",
        "Inflation Spike",
        "Investment Boost"
    ])
    
    # Scenario-specific parameters
    if scenario == "Job Loss":
        job_loss_months = st.number_input("Months of Job Loss", min_value=1, max_value=24, value=6, step=1)
        unemployment_income = st.number_input("Monthly Unemployment Income During Loss ($)", min_value=0.0, value=2000.0, step=100.0)
    elif scenario == "Inflation Spike":
        spike_rate = st.slider("Inflation Spike Rate (%)", min_value=5.0, max_value=20.0, value=10.0, step=0.5) / 100
        spike_duration_years = st.number_input("Duration of Spike (Years)", min_value=1, max_value=5, value=2, step=1)
    elif scenario == "Investment Boost":
        boost_return = st.slider("Boosted Annual Return (%)", min_value=10.0, max_value=30.0, value=15.0, step=0.5) / 100
        boost_start_year = st.number_input("Start Year of Boost", min_value=1, max_value=10, value=3, step=1)

# Simulation parameters
years = 10
months = years * 12
monthly_investment_return = (1 + annual_investment_return) ** (1/12) - 1
monthly_inflation_rate = (1 + annual_inflation_rate) ** (1/12) - 1

# Initialize DataFrame for simulation
df = pd.DataFrame({
    "Month": range(1, months + 1),
    "Income": [monthly_income] * months,
    "Expenses": [monthly_expenses] * months,
    "Savings": [0.0] * months,
    "Cumulative Savings": [0.0] * months
})

# Apply monthly inflation to expenses
for m in range(1, months):
    df.loc[m, "Expenses"] = df.loc[m-1, "Expenses"] * (1 + monthly_inflation_rate)

# Apply scenario modifications
if scenario == "Job Loss":
    if 'job_loss_months' in locals():
        start_month = 12  # Assume job loss starts after 1 year, adjustable if needed
        end_month = start_month + job_loss_months
        df.loc[start_month:end_month, "Income"] = unemployment_income
elif scenario == "Inflation Spike":
    if 'spike_rate' in locals() and 'spike_duration_years' in locals():
        monthly_spike_rate = (1 + spike_rate) ** (1/12) - 1
        spike_months = spike_duration_years * 12
        start_month = 0  # Starts immediately
        for m in range(start_month, min(start_month + spike_months, months)):
            if m > 0:
                df.loc[m, "Expenses"] = df.loc[m-1, "Expenses"] * (1 + monthly_spike_rate + monthly_inflation_rate)
            else:
                df.loc[m, "Expenses"] *= (1 + monthly_spike_rate)
elif scenario == "Investment Boost":
    if 'boost_return' in locals() and 'boost_start_year' in locals():
        monthly_boost_return = (1 + boost_return) ** (1/12) - 1
        boost_start_month = (boost_start_year - 1) * 12

# Run the simulation
cumulative_savings = initial_savings
for m in range(months):
    monthly_savings = df.loc[m, "Income"] - df.loc[m, "Expenses"]
    df.loc[m, "Savings"] = monthly_savings
    
    # Apply investment return
    if scenario == "Investment Boost" and m >= boost_start_month:
        cumulative_savings = cumulative_savings * (1 + monthly_boost_return) + monthly_savings
    else:
        cumulative_savings = cumulative_savings * (1 + monthly_investment_return) + monthly_savings
    
    df.loc[m, "Cumulative Savings"] = cumulative_savings

# Display results
st.header("Simulation Results")

# Key metrics
final_savings = df["Cumulative Savings"].iloc[-1]
min_savings = df["Cumulative Savings"].min()
break_even_month = df[df["Cumulative Savings"] >= initial_savings].index.min() + 1 if min_savings < initial_savings else 0

st.subheader("Key Metrics")
st.write(f"Final Savings after {years} years: ${final_savings:,.2f}")
st.write(f"Minimum Savings During Period: ${min_savings:,.2f}")
if break_even_month > 0:
    st.write(f"Break-Even Month: {break_even_month} (returns to initial savings level)")
else:
    st.write("Savings never drop below initial level.")

# Chart: Cumulative Savings Over Time
chart_data = df[["Month", "Cumulative Savings"]].copy()
chart_data["Year"] = chart_data["Month"] / 12

savings_chart = alt.Chart(chart_data).mark_line().encode(
    x="Year:Q",
    y="Cumulative Savings:Q",
    tooltip=["Year", "Cumulative Savings"]
).properties(
    title="Cumulative Savings Over Time"
).interactive()

st.altair_chart(savings_chart, use_container_width=True)

# Data table (optional, expandable)
with st.expander("View Detailed Monthly Data"):
    st.dataframe(df.style.format({
        "Income": "${:,.2f}",
        "Expenses": "${:,.2f}",
        "Savings": "${:,.2f}",
        "Cumulative Savings": "${:,.2f}"
    }))