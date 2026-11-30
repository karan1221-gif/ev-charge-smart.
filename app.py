"""
app.py - Pure Python Single-Page Streamlit Dashboard
Project 1 | EV Charging Calculator – Time and Charger Selection
100% Pure Python. No HTML, no CSS, no unsafe_allow_html.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from calculator import (
    DEFAULT_CHARGERS,
    calculate_battery_energy,
    calculate_grid_energy,
    calculate_energy_split,
    evaluate_chargers,
    generate_soc_curve
)
from tests import run_all_validation_tests

# -----------------------------------------------------------------------------
# 1. PAGE SETUP
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Project 1 | EV Charging Calculator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.title("Project 1 | EV Charging Calculator – Time and Charger Selection")
st.caption("Interactive Single-Page Engineering Dashboard for EV Charging Time, Power Limits, and Cost Analysis")

st.divider()

# -----------------------------------------------------------------------------
# 2. INPUTS PANEL (with default values shown underneath)
# -----------------------------------------------------------------------------
st.subheader("1. System Inputs & Session Parameters")

with st.container(border=True):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**🔋 Battery & Vehicle Limits**")
        capacity_kwh = st.number_input(
            "Battery Capacity (kWh)",
            min_value=1.0,
            max_value=250.0,
            value=40.0,
            step=1.0,
            help="Total usable pack capacity in kilowatt-hours."
        )
        st.caption("Default: 40 kWh")

        nominal_voltage_v = st.number_input(
            "Nominal Voltage (V)",
            min_value=50.0,
            max_value=1000.0,
            value=400.0,
            step=10.0,
            help="Battery pack nominal pack voltage in Volts."
        )
        st.caption("Default: 400 V")

        vehicle_ac_limit = st.number_input(
            "Vehicle On-Board AC Limit (kW)",
            min_value=1.0,
            max_value=43.0,
            value=7.4,
            step=0.1,
            help="Maximum AC power accepted by vehicle onboard charger."
        )
        st.caption("Default: 7.4 kW")

        vehicle_dc_max = st.number_input(
            "Vehicle Max DC Power (kW)",
            min_value=1.0,
            max_value=350.0,
            value=50.0,
            step=1.0,
            help="Maximum DC fast charging power accepted by BMS."
        )
        st.caption("Default: 50 kW")

    with col2:
        st.markdown("**🎯 State of Charge (SOC) & Efficiency**")
        start_soc = st.slider(
            "Start SOC (%)",
            min_value=0,
            max_value=99,
            value=20,
            step=1,
            help="Initial State of Charge."
        )
        st.caption("Default: 20%")

        target_soc = st.slider(
            "Target SOC (%)",
            min_value=1,
            max_value=100,
            value=90,
            step=1,
            help="Target State of Charge (must be greater than Start SOC)."
        )
        st.caption("Default: 90%")

        efficiency_pct = st.number_input(
            "Charger Efficiency (%)",
            min_value=50.0,
            max_value=100.0,
            value=90.0,
            step=1.0,
            help="Wall-to-battery charging efficiency."
        )
        st.caption("Default: 90%")

        taper_pct = st.number_input(
            "Taper Factor above 80% SOC (%)",
            min_value=10.0,
            max_value=100.0,
            value=50.0,
            step=5.0,
            help="Power factor applied above 80% SOC (50% = half power)."
        )
        st.caption("Default: 50% (power reduced by half)")

    with col3:
        st.markdown("**💰 Electricity Tariffs & Chargers**")
        tariff_ac = st.number_input(
            "Home / AC Tariff (Rs/kWh)",
            min_value=0.5,
            max_value=50.0,
            value=8.0,
            step=0.5,
            help="Electricity rate for AC charging sessions."
        )
        st.caption("Default: Rs 8 / kWh")

        tariff_dc = st.number_input(
            "Public DC Tariff (Rs/kWh)",
            min_value=0.5,
            max_value=80.0,
            value=15.0,
            step=0.5,
            help="Electricity rate for DC commercial charging sessions."
        )
        st.caption("Default: Rs 15 / kWh")

        st.markdown("**⚡ Chargers Evaluated:**")
        st.write("• AC 3.3 kW (Portable / Slow)")
        st.write("• AC 7.4 kW (Home Wallbox)")
        st.write("• AC 22.0 kW (Commercial AC)")
        st.write("• DC 30.0 kW (City Fast)")
        st.write("• DC 60.0 kW (Highway Rapid)")

# -----------------------------------------------------------------------------
# 3. INPUT VALIDATION
# -----------------------------------------------------------------------------
if target_soc <= start_soc:
    st.error(f"❌ Input Error: Target SOC ({target_soc}%) must be strictly greater than Start SOC ({start_soc}%).")
    st.stop()

if capacity_kwh <= 0 or nominal_voltage_v <= 0 or efficiency_pct <= 0 or taper_pct <= 0:
    st.error("❌ Input Error: Battery capacity, voltage, efficiency, and taper factor must all be positive numbers.")
    st.stop()

# Convert taper to decimal factor
taper_factor = taper_pct / 100.0

# Evaluate all formulas via pure Python calculator module
eval_res = evaluate_chargers(
    capacity_kwh=capacity_kwh,
    nominal_voltage_v=nominal_voltage_v,
    start_soc=float(start_soc),
    target_soc=float(target_soc),
    efficiency_pct=efficiency_pct,
    tariff_ac=tariff_ac,
    tariff_dc=tariff_dc,
    vehicle_ac_limit=vehicle_ac_limit,
    vehicle_dc_max=vehicle_dc_max,
    taper_factor=taper_factor,
    chargers=DEFAULT_CHARGERS
)

battery_energy = eval_res["battery_energy"]
grid_energy = eval_res["grid_energy"]
chargers_data = eval_res["chargers"]
fastest_charger = eval_res["fastest_charger"]
cheapest_charger = eval_res["cheapest_charger"]

# Map chargers by name for quick lookup
ch_dict = {c["charger"]: c for c in chargers_data}

# -----------------------------------------------------------------------------
# 4. TWO ST.METRIC CARDS
# -----------------------------------------------------------------------------
st.divider()
st.subheader("2. Energy Summary")

m_col1, m_col2 = st.columns(2)
with m_col1:
    st.metric(
        label="Energy into battery (kWh)",
        value=f"{battery_energy:.2f} kWh",
        delta=f"+{target_soc - start_soc}% SOC"
    )
with m_col2:
    st.metric(
        label="Energy drawn from grid (kWh)",
        value=f"{grid_energy:.2f} kWh",
        delta=f"{efficiency_pct:.0f}% Efficiency"
    )

# -----------------------------------------------------------------------------
# 5. CHARGER TABLE (st.dataframe)
# -----------------------------------------------------------------------------
st.divider()
st.subheader("3. Charger Comparison Table")

table_rows = []
for c in chargers_data:
    table_rows.append({
        "Charger": c["charger"],
        "Actual kW": c["actual_kw_str"],
        "Time in h and min": c["time_str"],
        "Cost Rs": f"Rs {c['cost_rounded']}",
        "Tag": c["tag"]
    })

df_chargers = pd.DataFrame(table_rows)
st.dataframe(df_chargers, use_container_width=True, hide_index=True)

# -----------------------------------------------------------------------------
# 6. INFO BOX: FASTEST CHARGER SPECS
# -----------------------------------------------------------------------------
st.divider()
st.subheader("4. Electrical Operating Conditions")

st.info(
    f"Fastest charger: {fastest_charger['charger']} – at {nominal_voltage_v:.0f} volts: "
    f"{fastest_charger['current_a']:.0f} A charging current | {fastest_charger['c_rate']:.2f} C"
)

# -----------------------------------------------------------------------------
# 7. PLOTLY LINE CHART: SOC vs TIME
# -----------------------------------------------------------------------------
st.divider()
st.subheader("5. Charging Trajectory Curve")

fig = go.Figure()

colors = ["#00B4D8", "#00D26A", "#9D4EDD", "#F77F00", "#EF4444"]

for idx, c in enumerate(chargers_data):
    times, socs = generate_soc_curve(
        capacity_kwh=capacity_kwh,
        start_soc=float(start_soc),
        target_soc=float(target_soc),
        actual_kw=c["actual_kw"],
        taper_factor=taper_factor
    )

    fig.add_trace(go.Scatter(
        x=times,
        y=socs,
        mode="lines+markers",
        name=f"{c['charger']} ({c['actual_kw_str']} kW)",
        line=dict(color=colors[idx % len(colors)], width=3),
        marker=dict(size=6)
    ))

# 80% threshold line if target > 80%
if target_soc > 80:
    fig.add_hline(
        y=80,
        line_dash="dot",
        line_color="#F59E0B",
        annotation_text="80% SOC Taper Threshold (Power reduced by 50%)",
        annotation_position="bottom right"
    )

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0E131F",
    plot_bgcolor="#141B2B",
    title="SOC vs Time",
    xaxis_title="Charging Time (Hours)",
    yaxis_title="State of Charge (SOC %)",
    yaxis=dict(range=[max(0, start_soc - 5), min(105, target_soc + 5)]),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=30, r=30, t=60, b=40),
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------------------------------------------------------
# 8. FINAL ANSWER BOX (st.success)
# -----------------------------------------------------------------------------
st.divider()
st.subheader("6. Live Summary & Final Answers")

ac74 = ch_dict.get("AC 7.4 kW", chargers_data[1])
dc30 = ch_dict.get("DC 30 kW", chargers_data[3])

st.success(
    f"{start_soc}% to {target_soc}% on AC 7.4 kW: {ac74['time_h']:.2f} h; "
    f"grid energy: {grid_energy:.2f} kWh; cost: Rs {ac74['cost_rounded']}. "
    f"DC 30 kW: {dc30['time_h']:.2f} h ({int(round(dc30['time_min']))} min). "
    f"Above 80% SOC, power is reduced by half."
)

# -----------------------------------------------------------------------------
# 9. VALIDATION TESTS EXPANDER
# -----------------------------------------------------------------------------
st.divider()
with st.expander("Validation tests"):
    test_results = run_all_validation_tests()
    df_tests = pd.DataFrame(test_results)
    st.dataframe(df_tests, use_container_width=True, hide_index=True)

st.divider()
st.caption("⚡ Project 1 | EV Charging Calculator – Pure Python Implementation | Shivam Yadav")
