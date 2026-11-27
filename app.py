"""
=============================================================================
EV Charge Smart - Electric Vehicle Charging Estimation & Selection Assistant
Author: Shivam Yadav
Purpose: College Class Demonstration Project
Description: Streamlit web application for calculating EV charging time,
             recommending chargers for popular Indian EVs, comparing charger
             tiers, estimating charging costs, and educating on battery curves.
=============================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & THEME
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="EV Charge Smart | Shivam Yadav",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern Electric Green & Cyan aesthetics, sleek cards & responsiveness
st.markdown("""
<style>
    /* Global styles */
    .main {
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Header banner styling */
    .ev-hero-box {
        background: linear-gradient(135deg, rgba(0, 210, 106, 0.15) 0%, rgba(0, 180, 216, 0.15) 100%);
        border: 1px solid rgba(0, 210, 106, 0.35);
        border-radius: 14px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }
    
    .ev-badge {
        display: inline-block;
        background: linear-gradient(90deg, #00D26A, #00B4D8);
        color: #0B111E;
        font-weight: 700;
        font-size: 0.78rem;
        padding: 4px 10px;
        border-radius: 20px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }

    /* Metric card styling */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #1A2234, #141B2B);
        border: 1px solid #28364F;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #00D26A;
    }
    div[data-testid="stMetric"] label {
        color: #94A3B8 !important;
        font-size: 0.88rem !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #00D26A !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }

    /* Callout & info cards */
    .ev-info-card {
        background-color: #141B2B;
        border-left: 4px solid #00B4D8;
        border-radius: 8px;
        padding: 16px 20px;
        margin-top: 14px;
        margin-bottom: 14px;
    }
    
    .ev-warning-card {
        background-color: rgba(245, 158, 11, 0.1);
        border-left: 4px solid #F59E0B;
        border-radius: 8px;
        padding: 16px 20px;
        margin-top: 14px;
        margin-bottom: 14px;
    }
    
    .ev-recommendation-card {
        background: linear-gradient(135deg, rgba(0, 210, 106, 0.12) 0%, rgba(14, 19, 31, 0.8) 100%);
        border: 1.5px solid #00D26A;
        border-radius: 14px;
        padding: 24px;
        margin-top: 16px;
        margin-bottom: 16px;
    }

    /* Footer styling */
    .ev-footer {
        text-align: center;
        padding: 24px 0 10px 0;
        color: #64748B;
        font-size: 0.82rem;
        border-top: 1px solid #1E293B;
        margin-top: 40px;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 2. DATA CONSTANTS & DATABASES
# -----------------------------------------------------------------------------
POPULAR_EVS = {
    "Tata Nexon EV Long Range": {
        "battery_kwh": 40.5,
        "max_ac_kw": 7.2,
        "max_dc_kw": 50.0,
        "claimed_range_km": 465,
        "real_world_range_km": 320,
        "efficiency_km_per_kwh": 7.9
    },
    "Tata Tiago EV (24 kWh)": {
        "battery_kwh": 24.0,
        "max_ac_kw": 3.3,
        "max_dc_kw": 25.0,
        "claimed_range_km": 315,
        "real_world_range_km": 210,
        "efficiency_km_per_kwh": 8.7
    },
    "MG ZS EV": {
        "battery_kwh": 50.3,
        "max_ac_kw": 7.4,
        "max_dc_kw": 50.0,
        "claimed_range_km": 461,
        "real_world_range_km": 350,
        "efficiency_km_per_kwh": 7.0
    },
    "Mahindra XUV400 EL Pro": {
        "battery_kwh": 39.4,
        "max_ac_kw": 7.2,
        "max_dc_kw": 50.0,
        "claimed_range_km": 456,
        "real_world_range_km": 310,
        "efficiency_km_per_kwh": 7.8
    },
    "Tata Punch EV Long Range": {
        "battery_kwh": 35.0,
        "max_ac_kw": 7.2,
        "max_dc_kw": 50.0,
        "claimed_range_km": 421,
        "real_world_range_km": 290,
        "efficiency_km_per_kwh": 8.2
    },
    "Hyundai Ioniq 5": {
        "battery_kwh": 72.6,
        "max_ac_kw": 11.0,
        "max_dc_kw": 350.0,
        "claimed_range_km": 631,
        "real_world_range_km": 480,
        "efficiency_km_per_kwh": 6.6
    },
    "Custom Vehicle": {
        "battery_kwh": 40.0,
        "max_ac_kw": 7.4,
        "max_dc_kw": 50.0,
        "claimed_range_km": 400,
        "real_world_range_km": 300,
        "efficiency_km_per_kwh": 7.5
    }
}

CHARGER_SPECS = [
    {
        "category": "Level 1 AC (Portable)",
        "power_kw": 3.3,
        "grid_supply": "1-Phase (230V, 16A)",
        "typical_location": "Home regular 15A socket / Emergency",
        "cost_min": 2500,
        "cost_max": 15000,
        "cost_display": "₹2,500 – ₹15,000",
        "description": "Uses standard home 15A socket. Great for overnight top-ups on small battery EVs or low daily mileage."
    },
    {
        "category": "AC Level 2 Wallbox",
        "power_kw": 7.4,
        "grid_supply": "1-Phase (230V, 32A)",
        "typical_location": "Home dedicated garage / Office parking",
        "cost_min": 35000,
        "cost_max": 65000,
        "cost_display": "₹35,000 – ₹65,000",
        "description": "The sweet spot for home EV ownership in India. Fully charges typical 30-50 kWh EVs overnight in 5-6 hours."
    },
    {
        "category": "AC Commercial Wallbox",
        "power_kw": 22.0,
        "grid_supply": "3-Phase (415V, 32A)",
        "typical_location": "Commercial buildings / Workplace / Malls",
        "cost_min": 65000,
        "cost_max": 130000,
        "cost_display": "₹65,000 – ₹1,30,000",
        "description": "High-power AC. Note: Standard Indian budget EVs cap onboard AC charging at 3.3 or 7.2 kW, so they charge at that cap."
    },
    {
        "category": "DC Fast Charger",
        "power_kw": 30.0,
        "grid_supply": "3-Phase Industrial (415V)",
        "typical_location": "Fleet depots, City hubs, Highway Dhabas",
        "cost_min": 450000,
        "cost_max": 750000,
        "cost_display": "₹4.5 – ₹7.5 Lakhs",
        "description": "Bypasses onboard vehicle converter to feed DC straight into the battery. 20→80% in under 50 minutes."
    },
    {
        "category": "DC Rapid Charger",
        "power_kw": 60.0,
        "grid_supply": "3-Phase Industrial (CCS2)",
        "typical_location": "Highways, Expressways, Petrol pumps",
        "cost_min": 1100000,
        "cost_max": 1800000,
        "cost_display": "₹11 – ₹18 Lakhs",
        "description": "Standard highway corridor rapid charger. Capable of charging a 40 kWh battery to 80% in ~25 minutes."
    },
    {
        "category": "DC Ultra-Fast Charger",
        "power_kw": 120.0,
        "grid_supply": "3-Phase Industrial (CCS2 Dual)",
        "typical_location": "Expressway corridors & High-turnover hubs",
        "cost_min": 2500000,
        "cost_max": 4000000,
        "cost_display": "₹25 – ₹40 Lakhs",
        "description": "Super high power charger. Ideal for premium EVs with 800V architectures and high C-rate acceptance."
    }
]


# -----------------------------------------------------------------------------
# 3. CORE COMPUTATION FUNCTIONS
# -----------------------------------------------------------------------------
def calculate_charging_metrics(battery_kwh: float, current_pct: float, target_pct: float,
                               charger_kw: float, efficiency_pct: float) -> dict:
    """
    Computes charging time using the standard college formula:
    time = (battery_kWh * (target% - current%)/100) / (charger_kW * efficiency)
    Also computes energy added and formatted duration strings.
    """
    if target_pct <= current_pct:
        raise ValueError("Target State of Charge (%) must be strictly greater than Current State of Charge (%).")
    if battery_kwh <= 0 or charger_kw <= 0 or efficiency_pct <= 0:
        raise ValueError("Battery capacity, charger power, and efficiency must all be positive numbers.")

    efficiency_decimal = efficiency_pct / 100.0
    soc_difference = (target_pct - current_pct) / 100.0
    energy_added_kwh = battery_kwh * soc_difference
    effective_power_kw = charger_kw * efficiency_decimal

    # Standard formula time in hours
    time_hours_total = energy_added_kwh / effective_power_kw

    hours = int(time_hours_total)
    minutes = int(round((time_hours_total - hours) * 60))
    if minutes == 60:
        hours += 1
        minutes = 0

    return {
        "energy_added_kwh": energy_added_kwh,
        "effective_power_kw": effective_power_kw,
        "time_hours_total": time_hours_total,
        "hours": hours,
        "minutes": minutes,
        "time_str": f"{hours}h {minutes}m" if hours > 0 else f"{minutes} min"
    }


def generate_charging_curve_data(battery_kwh: float, current_pct: float, target_pct: float,
                                 charger_kw: float, efficiency_pct: float):
    """
    Generates time-series data comparing the linear theoretical formula vs
    realistic Li-ion battery charging profile with post-80% tapering.
    """
    eff = efficiency_pct / 100.0
    base_effective_power = charger_kw * eff

    # Generate 100 points along the charging curve
    soc_points = np.linspace(current_pct, target_pct, 120)
    linear_times = []
    realistic_times = []

    cum_linear_time_min = 0.0
    cum_real_time_min = 0.0

    prev_soc = current_pct
    for soc in soc_points:
        delta_soc = (soc - prev_soc) / 100.0
        energy_slice = battery_kwh * delta_soc

        # Linear theoretical time
        step_linear_hr = energy_slice / base_effective_power if base_effective_power > 0 else 0
        cum_linear_time_min += step_linear_hr * 60.0
        linear_times.append(cum_linear_time_min)

        # Realistic tapering physics:
        # Above 80%, battery management systems transition to Constant Voltage (CV),
        # gradually tapering power from 100% down to ~25% as it approaches 100% SOC.
        if soc <= 80:
            effective_step_kw = base_effective_power
        else:
            # Taper factor decays linearly from 1.0 at 80% to 0.25 at 100%
            taper_factor = max(0.20, 1.0 - 0.75 * ((soc - 80) / 20.0))
            effective_step_kw = base_effective_power * taper_factor

        step_real_hr = energy_slice / effective_step_kw if effective_step_kw > 0 else 0
        cum_real_time_min += step_real_hr * 60.0
        realistic_times.append(cum_real_time_min)

        prev_soc = soc

    df_curve = pd.DataFrame({
        "SOC_Pct": soc_points,
        "Linear_Minutes": linear_times,
        "Realistic_Minutes": realistic_times
    })
    return df_curve


def get_charger_recommendation(vehicle_name: str, vehicle_specs: dict, daily_km: float,
                               location: str, budget_tier: str, dwell_hours: float) -> dict:
    """
    Synthesizes driving habits, vehicle capabilities, and location
    to recommend the optimal charger with practical engineering explanations.
    """
    battery_kwh = vehicle_specs.get("battery_kwh", 40.0)
    max_ac_kw = vehicle_specs.get("max_ac_kw", 7.2)
    claimed_range = vehicle_specs.get("claimed_range_km", 350)
    efficiency = vehicle_specs.get("efficiency_km_per_kwh", 7.5)

    # Daily kWh replenishment required
    daily_energy_needed = daily_km / efficiency

    # Analysis logic
    reasons = []
    pros = []
    warnings = []

    if location == "Highway / En-route" or daily_km >= 180:
        rec_type = "DC Fast Charger (30 kW to 60 kW)"
        rec_kw = 30.0 if vehicle_specs.get("max_dc_kw", 50) <= 30 else 60.0
        charger_class = "Commercial DC Fast"
        reasons.append(f"High daily travel ({daily_km} km) or en-route transit requires rapid energy replenishment.")
        reasons.append("Bypasses vehicle onboard AC charger for high-speed direct battery charging.")
        pros.append(f"Adds {round(daily_energy_needed, 1)} kWh in only ~15 to 30 minutes.")
        pros.append("Crucial for highway inter-city trips and zero overnight dwell time.")
        warnings.append("High capital expenditure and requires industrial 3-phase high-voltage power.")

    elif daily_km <= 35 and dwell_hours >= 8 and (budget_tier in ["Budget (Under ₹15,000)", "Any Budget"]):
        rec_type = "Level 1 / AC Slow (3.3 kW Portable 15A Socket)"
        rec_kw = 3.3
        charger_class = "Level 1 AC (Portable)"
        reasons.append(f"Low daily commute ({daily_km} km) requires only ~{daily_energy_needed:.1f} kWh replenished daily.")
        reasons.append(f"A 3.3 kW portable charger running for {dwell_hours} hours can add ~{3.3 * 0.9 * dwell_hours:.1f} kWh, easily covering your day.")
        pros.append("Lowest installation cost: uses a standard 16A 3-pin power point.")
        pros.append("Safe, gentle on battery chemistry, and needs no electrical panel upgrades.")
        if battery_kwh > 40:
            warnings.append(f"A full 0→100% recharge of your {battery_kwh} kWh battery takes 13+ hours on this charger.")

    else:
        # Default standard recommendation for Indian EV owners
        rec_type = "AC Level 2 Wallbox (7.4 kW)"
        rec_kw = min(7.4, max_ac_kw)
        charger_class = "AC Level 2 Wallbox"
        reasons.append(f"Your daily distance ({daily_km} km) requires ~{daily_energy_needed:.1f} kWh replenishment.")
        reasons.append(f"A dedicated 7.4 kW Wallbox can replenish this in just ~{daily_energy_needed / (7.4 * 0.9):.1f} hours.")
        reasons.append(f"Matches the maximum AC onboard charger rate of {vehicle_name} ({max_ac_kw} kW).")
        pros.append("The gold standard for daily home & workplace charging in India.")
        pros.append("Equipped with safety earthing, surge protection, and smart scheduling for off-peak power.")
        if max_ac_kw < 7.4:
            warnings.append(f"Note: {vehicle_name} has a maximum onboard AC limit of {max_ac_kw} kW. The wallbox will safely throttle to {max_ac_kw} kW.")

    # Check vehicle OBC warning if user has 22kW interest
    if max_ac_kw <= 7.4:
        obc_note = f"Vehicle On-Board Charger (OBC) Cap: {vehicle_name} accepts at most {max_ac_kw} kW on AC. Installing an expensive 22 kW AC charger will not charge this vehicle faster than {max_ac_kw} kW."
    else:
        obc_note = f"Vehicle supports up to {max_ac_kw} kW AC charging."

    return {
        "title": rec_type,
        "power_kw": rec_kw,
        "class": charger_class,
        "daily_energy_needed": daily_energy_needed,
        "reasons": reasons,
        "pros": pros,
        "warnings": warnings,
        "obc_note": obc_note
    }


# -----------------------------------------------------------------------------
# 4. PAGE RENDERERS
# -----------------------------------------------------------------------------
def render_home_page():
    """Page 1: Home – Overview, why charger selection matters, and key stats."""
    st.markdown("""
    <div class="ev-hero-box">
        <span class="ev-badge">College Demonstration Project</span>
        <h1 style="color: #00D26A; margin: 0; font-size: 2.4rem;">⚡ EV Charge Smart</h1>
        <p style="color: #94A3B8; font-size: 1.15rem; margin-top: 8px; margin-bottom: 0;">
            Intelligent EV Charging Estimation & Charger Decision Framework
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Typical EV Running Cost", value="₹1.20 / km", delta="-82% vs Petrol")
    with col2:
        st.metric(label="Charging Sweet Spot", value="20% → 80%", delta="Protects Cell Life")
    with col3:
        st.metric(label="Grid-to-Battery Efficiency", value="88% – 92%", delta="Nominal 90%")
    with col4:
        st.metric(label="Average Daily Commute", value="30 – 50 km", delta="Home AC Friendly")

    st.markdown("---")

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("🎯 Why Charger Selection Matters")
        st.write("""
        Electric Vehicles (EVs) are transforming Indian roads, but many first-time buyers face 
        **charging anxiety** and confusion over different charging speeds, power supplies, and costs.
        
        Choosing the right charger is critical because:
        """)

        st.markdown("""
        * **Vehicle On-Board Charger (OBC) Limitations:** An EV with a 7.2 kW internal AC converter cannot charge at 22 kW even when plugged into a 22 kW AC station. Understanding this prevents overspending on unusable hardware.
        * **Home Electrical Infrastructure:** AC Slow (3.3 kW) needs a standard 16A circuit, while AC 7.4 kW requires dedicated 32A wiring and MCB breakers. DC fast chargers require commercial 3-phase high voltage.
        * **Battery Degradation & Tapering:** Lithium-ion cells heat up and degrade under continuous high DC power. Smart owners use AC chargers for daily overnight needs and reserve DC fast chargers for highway journeys.
        * **Massive Cost Differences:** Running on home electricity costs ₹6–8/kWh (~₹1.1/km), whereas public commercial DC fast stations cost ₹18–25/kWh (~₹2.8/km).
        """)

    with col_right:
        st.subheader("⚡ The Charging Hierarchy")
        st.markdown("""
        <div class="ev-info-card">
            <strong style="color: #00D26A;">1. AC Level 1 (3.3 kW / 15A Socket)</strong><br>
            <span style="font-size: 0.88rem; color: #94A3B8;">Adds ~20-25 km range/hr. Plugs into normal 16A wall socket. Ideal for light daily commutes.</span>
        </div>
        <div class="ev-info-card" style="border-left-color: #00D26A;">
            <strong style="color: #00B4D8;">2. AC Level 2 Wallbox (7.4 kW)</strong><br>
            <span style="font-size: 0.88rem; color: #94A3B8;">Adds ~45-55 km range/hr. The recommended home and office benchmark for 30-50 kWh EVs.</span>
        </div>
        <div class="ev-info-card" style="border-left-color: #F59E0B;">
            <strong style="color: #F59E0B;">3. DC Fast Chargers (30 kW - 120 kW)</strong><br>
            <span style="font-size: 0.88rem; color: #94A3B8;">Adds 150-400+ km range/hr. Bypasses onboard converter. Built for highway pit stops (20→80% in 30-50m).</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("🧭 Guided Exploration")
    st.write("Use the **sidebar navigation** to explore all application modules:")
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.info("**1. Calculator:** Calculate exact charging time with the standard college formula and interactive curve.")
    with c2:
        st.info("**2. Selection Guide:** Personalized charger recommendation for popular Indian EVs based on your driving.")
    with c3:
        st.info("**3. Comparison:** Benchmark all 6 charger types on speed, electrical supply, and setup cost.")
    with c4:
        st.info("**4. Cost Estimator:** Calculate cost per charge, cost per km, and lifetime savings vs petrol/diesel.")


def render_calculator_page():
    """Page 2: Charging Time Calculator – Inputs, standard formula, metrics, and curve."""
    st.subheader("⏱️ EV Charging Time Calculator")
    st.caption("Calculate exact charging duration, energy added, and visualize the lithium-ion charging profile.")

    # Input section
    col_input1, col_input2 = st.columns(2)

    with col_input1:
        st.markdown("##### 🔋 Battery & State of Charge")
        battery_kwh = st.number_input(
            "Battery Capacity (kWh)",
            min_value=5.0,
            max_value=200.0,
            value=40.5,
            step=0.5,
            help="Total usable battery pack capacity (e.g. 40.5 kWh for Tata Nexon EV LR, 24 kWh for Tiago EV)"
        )

        col_soc1, col_soc2 = st.columns(2)
        with col_soc1:
            current_pct = st.slider(
                "Current Charge (%)",
                min_value=0,
                max_value=99,
                value=20,
                step=1,
                help="Initial battery State of Charge (SOC)"
            )
        with col_soc2:
            target_pct = st.slider(
                "Target Charge (%)",
                min_value=1,
                max_value=100,
                value=80,
                step=1,
                help="Desired battery State of Charge (80% recommended for daily use)"
            )

    with col_input2:
        st.markdown("##### ⚡ Charger & Efficiency")
        charger_kw = st.number_input(
            "Charger Power (kW)",
            min_value=1.0,
            max_value=350.0,
            value=7.4,
            step=0.1,
            help="Rated power output of the EV charger (e.g., 3.3 kW portable, 7.4 kW Wallbox, 30/50 kW DC Fast)"
        )

        efficiency_pct = st.slider(
            "Charging Efficiency (%)",
            min_value=70,
            max_value=98,
            value=90,
            step=1,
            help="Efficiency factor accounts for AC-to-DC conversion, heat, and BMS auxiliary power. Standard default is 90%."
        )

    # Input Validation
    if target_pct <= current_pct:
        st.error(f"❌ **Input Validation Error:** Target Charge ({target_pct}%) must be strictly higher than Current Charge ({current_pct}%). Please adjust the sliders above.")
        return

    # Core calculation
    metrics = calculate_charging_metrics(battery_kwh, current_pct, target_pct, charger_kw, efficiency_pct)
    
    # Range estimate assuming average Indian EV efficiency of 7.5 km/kWh
    est_range_added = metrics["energy_added_kwh"] * 7.5

    st.markdown("---")
    st.markdown("### 📊 Calculation Results")

    # Metric Cards
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric(
            label="Estimated Charging Time",
            value=metrics["time_str"],
            delta=f"{metrics['time_hours_total']:.2f} Total Hours"
        )
    with m2:
        st.metric(
            label="Energy Added",
            value=f"{metrics['energy_added_kwh']:.2f} kWh",
            delta=f"+{target_pct - current_pct}% SOC"
        )
    with m3:
        st.metric(
            label="Effective Power",
            value=f"{metrics['effective_power_kw']:.2f} kW",
            delta=f"{efficiency_pct}% Efficiency Applied"
        )
    with m4:
        st.metric(
            label="Est. Range Added",
            value=f"~{int(est_range_added)} km",
            delta="@ 7.5 km/kWh Efficiency"
        )

    # Important Note on 80% charging slowdown as requested
    st.markdown("""
    <div class="ev-warning-card">
        <strong style="color: #F59E0B;">⚠️ Important Technical Note: Charging Slowdown Above 80%</strong><br>
        <span style="font-size: 0.92rem; color: #CBD5E1;">
            The standard formula assumes a uniform charging rate. In real-world lithium-ion EV batteries, charging speeds 
            <strong>taper down significantly after reaching 80% State of Charge (SOC)</strong>. The Battery Management System (BMS) 
            switches from Constant Current (CC) to Constant Voltage (CV) mode to prevent cell overheating and lithium plating. 
            Charging from 80% to 100% can often take as long as charging from 20% to 80%!
        </span>
    </div>
    """, unsafe_allow_html=True)

    # Interactive Charging Curve Chart using Plotly
    st.markdown("#### 📈 State of Charge (SOC) vs. Charging Time")
    
    df_curve = generate_charging_curve_data(battery_kwh, current_pct, target_pct, charger_kw, efficiency_pct)

    fig = go.Figure()

    # Linear formula line
    fig.add_trace(go.Scatter(
        x=df_curve["Linear_Minutes"],
        y=df_curve["SOC_Pct"],
        mode="lines",
        name="Theoretical Linear (Formula)",
        line=dict(color="#00B4D8", width=3, dash="dash")
    ))

    # Realistic battery taper curve
    fig.add_trace(go.Scatter(
        x=df_curve["Realistic_Minutes"],
        y=df_curve["SOC_Pct"],
        mode="lines",
        name="Realistic Profile (With 80% Taper)",
        line=dict(color="#00D26A", width=3.5)
    ))

    # 80% threshold line if applicable
    if target_pct > 80:
        fig.add_hline(
            y=80,
            line_dash="dot",
            line_color="#F59E0B",
            annotation_text="80% SOC Tapering Threshold (BMS throttles power)",
            annotation_position="bottom right"
        )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E131F",
        plot_bgcolor="#141B2B",
        title=f"Charging Progress: {current_pct}% → {target_pct}% ({battery_kwh} kWh Battery @ {charger_kw} kW)",
        xaxis_title="Elapsed Time (Minutes)",
        yaxis_title="Battery State of Charge (%)",
        yaxis=dict(range=[max(0, current_pct - 5), min(105, target_pct + 5)]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=30, r=30, t=60, b=40),
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Formula breakdown box
    with st.expander("📐 View Formula & Mathematical Steps"):
        st.latex(r"""
        \text{Time (hours)} = \frac{\text{Battery Capacity (kWh)} \times \left(\frac{\text{Target\%} - \text{Current\%}}{100}\right)}{\text{Charger Power (kW)} \times \left(\frac{\text{Efficiency\%}}{100}\right)}
        """)
        st.write(f"""
        **Step-by-step substitution for your inputs:**
        1. **SOC Delta:** ({target_pct}% - {current_pct}%) / 100 = **{(target_pct - current_pct)/100:.2f}**
        2. **Energy Required:** {battery_kwh} kWh × {(target_pct - current_pct)/100:.2f} = **{metrics['energy_added_kwh']:.2f} kWh**
        3. **Effective Power Delivered:** {charger_kw} kW × ({efficiency_pct}/100) = **{metrics['effective_power_kw']:.2f} kW**
        4. **Calculated Time:** {metrics['energy_added_kwh']:.2f} kWh ÷ {metrics['effective_power_kw']:.2f} kW = **{metrics['time_hours_total']:.2f} hours** ({metrics['time_str']})
        """)


def render_selection_guide_page():
    """Page 3: Charger Selection Guide – Vehicle selection, usage profile, and tailored recommendations."""
    st.subheader("🧭 Charger Selection Guide")
    st.caption("Find the ideal charger for your specific EV model, daily commute, and charging environment.")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("##### 🚗 1. Select Your Electric Vehicle")
        selected_vehicle_name = st.selectbox(
            "Choose Vehicle Model",
            options=list(POPULAR_EVS.keys()),
            index=0,
            help="Preset specs for popular electric cars in India"
        )
        v_specs = POPULAR_EVS[selected_vehicle_name].copy()

        # Custom EV configuration if chosen
        if selected_vehicle_name == "Custom Vehicle":
            c_col1, c_col2 = st.columns(2)
            with c_col1:
                v_specs["battery_kwh"] = st.number_input("Custom Battery (kWh)", 10.0, 150.0, 40.0, 1.0)
                v_specs["max_ac_kw"] = st.number_input("Max AC Accept Rate (kW)", 2.0, 22.0, 7.4, 0.1)
            with c_col2:
                v_specs["max_dc_kw"] = st.number_input("Max DC Accept Rate (kW)", 15.0, 350.0, 50.0, 5.0)
                v_specs["claimed_range_km"] = st.number_input("Real Range (km)", 50, 800, 320, 10)
                v_specs["efficiency_km_per_kwh"] = v_specs["claimed_range_km"] / v_specs["battery_kwh"]

        # Display specs badge
        est_range_val = v_specs.get("real_world_range_km", v_specs.get("claimed_range_km", 300))
        st.markdown(f"""
        <div class="ev-info-card">
            <strong>Vehicle Specifications:</strong><br>
            • Battery Pack: <code>{v_specs['battery_kwh']} kWh</code><br>
            • Max Onboard AC Limit: <code>{v_specs['max_ac_kw']} kW</code><br>
            • Max DC Fast Limit: <code>{v_specs['max_dc_kw']} kW</code><br>
            • Estimated Range: <code>~{est_range_val} km</code>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("##### 📍 2. Driving & Charging Habits")
        daily_km = st.slider(
            "Average Daily Driving (km)",
            min_value=10,
            max_value=250,
            value=45,
            step=5,
            help="Typical daily commute in city and highway"
        )

        charge_location = st.selectbox(
            "Primary Charging Location",
            options=["Home (Dedicated parking/garage)", "Office / Workplace", "Highway / En-route", "Apartment / Shared Parking"],
            index=0
        )

        budget_tier = st.selectbox(
            "Budget Preference",
            options=["Budget (Under ₹15,000)", "Mid-Range / Wallbox (₹25,000 – ₹65,000)", "Commercial / High Speed (₹3,00,000+)", "Any Budget"],
            index=1
        )

        dwell_hours = st.slider(
            "Typical Available Parking / Charging Dwell Time (Hours)",
            min_value=1.0,
            max_value=14.0,
            value=8.0,
            step=0.5,
            help="Hours the car stays parked where charging is available (e.g. 8-10 hours overnight at home)"
        )

    st.markdown("---")

    # Generate recommendation
    rec = get_charger_recommendation(selected_vehicle_name, v_specs, daily_km, charge_location, budget_tier, dwell_hours)

    st.markdown("### 🏆 Recommended Charger")
    
    st.markdown(f"""
    <div class="ev-recommendation-card">
        <span class="ev-badge">Optimal Recommendation</span>
        <h2 style="color: #00D26A; margin: 4px 0 12px 0;">{rec['title']}</h2>
        <p style="font-size: 1.05rem; color: #E2E8F0;">
            Based on your daily commute of <strong>{daily_km} km</strong> and <strong>{dwell_hours} hours</strong> of available parking, 
            your vehicle requires approximately <strong>{rec['daily_energy_needed']:.1f} kWh</strong> of energy replenishment per day.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c_rec1, c_rec2 = st.columns(2)

    with c_rec1:
        st.markdown("#### ✅ Why This Charger Fits You")
        for reason in rec["reasons"]:
            st.markdown(f"- {reason}")
        for pro in rec["pros"]:
            st.markdown(f"- ✨ **Advantage:** {pro}")

    with c_rec2:
        st.markdown("#### ⚙️ Technical & Compatibility Checks")
        st.info(f"💡 **{rec['obc_note']}**")
        if rec["warnings"]:
            for warn in rec["warnings"]:
                st.warning(f"⚠️ {warn}")

    # Charging time comparison for this specific vehicle across all tiers
    st.markdown("---")
    st.markdown(f"#### ⏱️ How Long Will {selected_vehicle_name} Take on Different Chargers?")
    st.caption(f"Time to charge from 20% to 80% ({v_specs['battery_kwh'] * 0.6:.1f} kWh added)")

    times_data = []
    for ch in CHARGER_SPECS:
        # Effective charger rate is capped by vehicle's OBC for AC chargers, and DC max for DC chargers
        if "AC" in ch["category"]:
            effective_kw = min(ch["power_kw"], v_specs["max_ac_kw"])
        else:
            effective_kw = min(ch["power_kw"], v_specs["max_dc_kw"])

        m = calculate_charging_metrics(v_specs["battery_kwh"], 20, 80, effective_kw, 90)
        times_data.append({
            "Charger Type": ch["category"],
            "Rated Power (kW)": ch["power_kw"],
            "Effective Power on this EV (kW)": effective_kw,
            "20%→80% Time": m["time_str"],
            "Hours": round(m["time_hours_total"], 2)
        })

    df_times = pd.DataFrame(times_data)
    st.dataframe(df_times, use_container_width=True, hide_index=True)


def render_comparison_page():
    """Page 4: Charger Comparison – Comparative table and interactive Plotly charts."""
    st.subheader("⚡ Comprehensive Charger Comparison")
    st.caption("Compare all 6 key charger classifications across power, charging speed, installation requirements, and cost in India.")

    ref_battery_kwh = st.slider(
        "Reference Battery Pack Capacity (kWh) for Benchmark",
        min_value=20.0,
        max_value=100.0,
        value=40.0,
        step=5.0,
        help="Standard reference pack (40 kWh represents typical mid-size electric cars in India like Tata Nexon EV and Mahindra XUV400)"
    )

    # Compute comparative data
    comp_rows = []
    for item in CHARGER_SPECS:
        # 20% to 80% on reference battery
        m = calculate_charging_metrics(ref_battery_kwh, 20, 80, item["power_kw"], 90)
        # Range added per hour (assuming 7.5 km/kWh @ 90% efficiency)
        km_per_hr = item["power_kw"] * 0.9 * 7.5

        comp_rows.append({
            "Charger Classification": item["category"],
            "Power (kW)": item["power_kw"],
            "Time 20→80%": m["time_str"],
            "Hours (20→80%)": round(m["time_hours_total"], 2),
            "Range Added / Hr": f"~{int(km_per_hr)} km/h",
            "Electrical Supply Required": item["grid_supply"],
            "Approx. Cost (₹)": item["cost_display"],
            "Avg Cost (₹)": (item["cost_min"] + item["cost_max"]) / 2,
            "Typical Application": item["typical_location"]
        })

    df_comp = pd.DataFrame(comp_rows)

    # Display styled summary table
    st.markdown("#### 📋 Technical Specification Table")
    display_table = df_comp[[
        "Charger Classification", "Power (kW)", "Time 20→80%", "Range Added / Hr",
        "Electrical Supply Required", "Approx. Cost (₹)", "Typical Application"
    ]]
    st.dataframe(display_table, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("#### 📊 Visual Benchmarks")

    tab1, tab2 = st.tabs(["⏱️ Charging Time Comparison", "⚡ Power vs. Cost Comparison"])

    with tab1:
        # Bar chart for charging times
        fig_time = px.bar(
            df_comp,
            x="Charger Classification",
            y="Hours (20→80%)",
            color="Hours (20→80%)",
            color_continuous_scale="Viridis_r",
            text="Time 20→80%",
            title=f"Time to Charge 20% → 80% on a {ref_battery_kwh} kWh Battery Pack (Hours)"
        )
        fig_time.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E131F",
            plot_bgcolor="#141B2B",
            xaxis_title="Charger Type",
            yaxis_title="Duration (Hours)",
            coloraxis_showscale=False
        )
        fig_time.update_traces(textposition="outside")
        st.plotly_chart(fig_time, use_container_width=True)

    with tab2:
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            fig_power = px.bar(
                df_comp,
                x="Charger Classification",
                y="Power (kW)",
                color="Power (kW)",
                color_continuous_scale="Teal",
                title="Rated Power Output (kW)"
            )
            fig_power.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0E131F",
                plot_bgcolor="#141B2B",
                coloraxis_showscale=False
            )
            st.plotly_chart(fig_power, use_container_width=True)

        with col_c2:
            fig_cost = px.scatter(
                df_comp,
                x="Power (kW)",
                y="Avg Cost (₹)",
                size="Power (kW)",
                color="Charger Classification",
                text="Charger Classification",
                title="Power Output vs. Equipment Cost (₹)"
            )
            fig_cost.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0E131F",
                plot_bgcolor="#141B2B",
                yaxis_type="log",
                yaxis_title="Approx Cost (₹, Log Scale)"
            )
            fig_cost.update_traces(textposition="top center")
            st.plotly_chart(fig_cost, use_container_width=True)


def render_cost_estimator_page():
    """Page 5: Cost Estimator – Electricity rates, cost per charge, cost per km, and petrol comparison."""
    st.subheader("💰 EV Charging Cost & Savings Estimator")
    st.caption("Calculate running cost per charge and per kilometer, and compare your financial savings against petrol/diesel cars.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("##### ⚡ Electricity & EV Parameters")
        battery_kwh = st.number_input("EV Battery Capacity (kWh)", 10.0, 150.0, 40.5, 0.5)

        tariff_preset = st.selectbox(
            "Electricity Tariff Category (₹/kWh)",
            options=[
                "Domestic Standard Slab (₹ 7.50 / kWh)",
                "Domestic Off-Peak / Night (₹ 5.50 / kWh)",
                "Commercial / Public AC (₹ 12.00 / kWh)",
                "Public DC Fast Charger (₹ 18.50 / kWh)",
                "Custom Rate"
            ],
            index=0
        )

        if tariff_preset == "Custom Rate":
            tariff_rate = st.number_input("Enter Electricity Rate (₹/kWh)", 1.0, 50.0, 8.0, 0.5)
        else:
            # Extract number from string
            tariff_rate = float(tariff_preset.split("₹ ")[1].split(" /")[0])

        efficiency_km_per_kwh = st.slider(
            "EV Real-world Efficiency (km per kWh)",
            min_value=4.0,
            max_value=11.0,
            value=7.5,
            step=0.1,
            help="Higher is more efficient. Indian city EVs typically achieve 7.0 - 8.5 km/kWh."
        )

        daily_commute_km = st.slider("Daily Driving Distance (km)", 10, 200, 40, 5)

    with col2:
        st.markdown("##### ⛽ Comparison Vehicle (ICE Petrol Car)")
        petrol_price = st.number_input("Petrol Price in India (₹/Litre)", 85.0, 125.0, 102.0, 0.5)
        petrol_mileage = st.number_input("Petrol Car Mileage (km/Litre)", 8.0, 28.0, 14.5, 0.5)
        charging_loss_pct = st.slider("Grid-to-Battery Charging Loss (%)", 5, 25, 10, 1,
                                       help="10% charging loss implies 90% charging efficiency.")

    # Calculations
    charging_efficiency = (100 - charging_loss_pct) / 100.0
    
    # Energy drawn from grid to fill battery 0 to 100%
    grid_energy_full_kwh = battery_kwh / charging_efficiency
    cost_full_charge = grid_energy_full_kwh * tariff_rate

    # Cost for 20% to 80% daily top-up (60% SOC)
    grid_energy_60pct_kwh = (battery_kwh * 0.60) / charging_efficiency
    cost_20_80_charge = grid_energy_60pct_kwh * tariff_rate

    # Cost per km
    # Energy from grid per km = (1 / efficiency_km_per_kwh) / charging_efficiency
    grid_kwh_per_km = (1.0 / efficiency_km_per_kwh) / charging_efficiency
    ev_cost_per_km = grid_kwh_per_km * tariff_rate

    # Petrol cost per km
    petrol_cost_per_km = petrol_price / petrol_mileage

    # Monthly and annual analysis (assuming 30 days/month, 365 days/year)
    monthly_km = daily_commute_km * 30
    annual_km = daily_commute_km * 365

    monthly_ev_cost = ev_cost_per_km * monthly_km
    monthly_petrol_cost = petrol_cost_per_km * monthly_km
    monthly_savings = monthly_petrol_cost - monthly_ev_cost
    annual_savings = monthly_savings * 12

    # CO2 calculation (approx 0.82 kg CO2/kWh grid emission in India vs 2.31 kg CO2/Litre of petrol burned)
    annual_petrol_co2_kg = (annual_km / petrol_mileage) * 2.31
    annual_ev_co2_kg = (annual_km * grid_kwh_per_km) * 0.82
    annual_co2_saved_kg = max(0.0, annual_petrol_co2_kg - annual_ev_co2_kg)

    st.markdown("---")
    st.markdown("### 📊 Cost Breakdown & Savings Summary")

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric(
            label="EV Running Cost / km",
            value=f"₹ {ev_cost_per_km:.2f}",
            delta=f"-₹ {petrol_cost_per_km - ev_cost_per_km:.2f} vs Petrol"
        )
    with m2:
        st.metric(
            label="Cost for Full Charge (0→100%)",
            value=f"₹ {cost_full_charge:.1f}",
            delta=f"{grid_energy_full_kwh:.1f} kWh drawn"
        )
    with m3:
        st.metric(
            label="Monthly Fuel Savings",
            value=f"₹ {int(monthly_savings):,}",
            delta=f"On {monthly_km} km/month"
        )
    with m4:
        st.metric(
            label="Annual Net Savings",
            value=f"₹ {int(annual_savings):,}",
            delta=f"~{int(annual_co2_saved_kg)} kg CO₂ Saved/yr"
        )

    st.markdown("---")

    # Comparison Chart
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.markdown("#### 📈 Running Cost per Kilometer")
        df_per_km = pd.DataFrame({
            "Vehicle Type": ["Electric Vehicle (EV)", "Petrol Car"],
            "Cost (₹/km)": [round(ev_cost_per_km, 2), round(petrol_cost_per_km, 2)]
        })
        fig_km = px.bar(
            df_per_km,
            x="Vehicle Type",
            y="Cost (₹/km)",
            color="Vehicle Type",
            color_discrete_map={"Electric Vehicle (EV)": "#00D26A", "Petrol Car": "#EF4444"},
            text="Cost (₹/km)"
        )
        fig_km.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E131F",
            plot_bgcolor="#141B2B",
            showlegend=False
        )
        fig_km.update_traces(texttemplate="₹ %{text:.2f}", textposition="outside")
        st.plotly_chart(fig_km, use_container_width=True)

    with col_chart2:
        st.markdown("#### 💵 Annual Fuel Expense Comparison")
        df_annual = pd.DataFrame({
            "Category": ["Electric Vehicle", "Petrol Car"],
            "Annual Fuel Expense (₹)": [int(ev_cost_per_km * annual_km), int(petrol_cost_per_km * annual_km)]
        })
        fig_ann = px.bar(
            df_annual,
            x="Category",
            y="Annual Fuel Expense (₹)",
            color="Category",
            color_discrete_map={"Electric Vehicle": "#00D26A", "Petrol Car": "#EF4444"},
            text="Annual Fuel Expense (₹)"
        )
        fig_ann.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E131F",
            plot_bgcolor="#141B2B",
            showlegend=False
        )
        fig_ann.update_traces(texttemplate="₹ %{text:,}", textposition="outside")
        st.plotly_chart(fig_ann, use_container_width=True)


def render_about_page():
    """Page 6: About – Project purpose, formulas, technical assumptions, and student credentials."""
    st.subheader("ℹ️ About EV Charge Smart")
    st.caption("College Class Demonstration Project on Sustainable Mobility and Smart EV Infrastructure.")

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("""
        ### 🎓 Project Purpose
        **EV Charge Smart** was developed as an educational, interactive engineering tool to demonstrate:
        1. How charging physics, electrical power ratings, and charging efficiency govern EV recharge times.
        2. How to choose the right charger without overpaying for hardware unusable by a vehicle's onboard converter (OBC).
        3. The critical difference between AC slow/fast home charging and commercial DC fast charging.
        4. The economic benefits and environmental impact of transitioning from fossil fuel cars to electric mobility in India.
        """)

        st.markdown("### 📐 Mathematical Formulas Used")
        
        st.markdown("**1. Charging Time Formula:**")
        st.latex(r"""
        T_{\text{hours}} = \frac{E_{\text{added}}}{P_{\text{eff}}} = \frac{\text{Battery Capacity (kWh)} \times \left(\frac{\text{Target\%} - \text{Current\%}}{100}\right)}{\text{Charger Power (kW)} \times \left(\frac{\text{Efficiency\%}}{100}\right)}
        """)

        st.markdown("**2. Energy Drawn from Electric Grid:**")
        st.latex(r"""
        E_{\text{grid}} = \frac{E_{\text{added}}}{\eta_{\text{charging}}} = \frac{\text{Battery Capacity} \times \Delta\text{SOC}}{\eta}
        """)

        st.markdown("**3. Cost of Charging:**")
        st.latex(r"""
        \text{Cost (₹)} = E_{\text{grid}} \times \text{Tariff Rate (₹/kWh)}
        """)

        st.markdown("**4. Running Cost per Kilometer:**")
        st.latex(r"""
        \text{Cost}_{\text{per km}} = \frac{\text{Tariff Rate (₹/kWh)}}{\text{Vehicle Efficiency (km/kWh)} \times \eta}
        """)

        st.markdown("**5. Realistic Lithium-Ion 80% Taper Model:**")
        st.write("""
        Lithium-ion cells employ a **Constant Current / Constant Voltage (CC/CV)** charging profile. Up to 80% SOC, 
        current is constant and charging proceeds at peak speed. Above 80%, voltage reaches maximum threshold (~4.2V/cell), 
        and the BMS actively reduces current to avoid thermal runaway and dendrite formation.
        """)

    with col2:
        st.markdown("""
        <div class="ev-hero-box" style="margin-top: 10px;">
            <span class="ev-badge">Student Author</span>
            <h2 style="color: #00D26A; margin: 4px 0;">Shivam Yadav</h2>
            <p style="color: #94A3B8; margin-bottom: 8px;">College Engineering & Technology Demo</p>
            <hr style="border-color: #28364F; margin: 12px 0;">
            <p style="font-size: 0.9rem; color: #CBD5E1; margin: 0;">
                <strong>Project:</strong> EV Charge Smart<br>
                <strong>Domain:</strong> Clean Energy & EV Systems<br>
                <strong>Framework:</strong> Python + Streamlit + Plotly<br>
                <strong>Deployment:</strong> Streamlit Community Cloud
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### 🔬 Technical Assumptions")
        st.markdown("""
        * **Default Efficiency:** 90% default charging efficiency accounts for AC-to-DC rectification losses, battery internal resistance heat, and onboard cooling fans.
        * **Grid Standards:** Indian residential single-phase is assumed at 230V / 16A (3.3 kW) or 32A (7.4 kW); industrial 3-phase is 415V.
        * **Indian EV Specs:** Battery sizes and onboard charger limits match ARAI-homologated vehicle specifications (Tata Motors, MG India, Mahindra).
        * **Tariff Rates:** Based on average Indian state electricity DISCOM domestic and commercial EV charging slabs.
        """)


# -----------------------------------------------------------------------------
# 5. MAIN NAVIGATION CONTROLLER
# -----------------------------------------------------------------------------
def main():
    # Sidebar navigation
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 10px 0 20px 0;">
        <h2 style="color: #00D26A; margin: 0;">⚡ EV Charge Smart</h2>
        <span style="color: #94A3B8; font-size: 0.82rem;">EV Charging Estimation Assistant</span>
    </div>
    """, unsafe_allow_html=True)

    page = st.sidebar.radio(
        "Navigation",
        options=[
            "🏠 Home",
            "⏱️ Charging Time Calculator",
            "🧭 Charger Selection Guide",
            "⚡ Charger Comparison",
            "💰 Cost Estimator",
            "ℹ️ About"
        ],
        index=0
    )

    st.sidebar.markdown("---")
    
    # College Demo Presets in sidebar for easy live switching
    st.sidebar.markdown("##### 💡 Live Demo Presets")
    demo_choice = st.sidebar.selectbox(
        "Load Vehicle Preset",
        options=["None (Default)", "Tata Nexon EV (40.5 kWh)", "Tata Tiago EV (24 kWh)", "MG ZS EV (50.3 kWh)"],
        index=0
    )
    if demo_choice != "None (Default)":
        st.sidebar.info(f"Selected {demo_choice}. You can review its parameters across all pages.")

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="font-size: 0.78rem; color: #64748B; text-align: center;">
        Created for College Demo<br>
        <strong>Student: Shivam Yadav</strong><br>
        Python • Streamlit • Plotly
    </div>
    """, unsafe_allow_html=True)

    # Route pages
    if page == "🏠 Home":
        render_home_page()
    elif page == "⏱️ Charging Time Calculator":
        render_calculator_page()
    elif page == "🧭 Charger Selection Guide":
        render_selection_guide_page()
    elif page == "⚡ Charger Comparison":
        render_comparison_page()
    elif page == "💰 Cost Estimator":
        render_cost_estimator_page()
    elif page == "ℹ️ About":
        render_about_page()

    # Footer
    st.markdown("""
    <div class="ev-footer">
        ⚡ <strong>EV Charge Smart</strong> — College Demonstration Project by <strong>Shivam Yadav</strong> | Powered by Streamlit & Python
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
