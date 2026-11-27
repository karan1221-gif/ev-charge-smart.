# ⚡ EV Charge Smart

> **Intelligent EV Charging Estimation & Decision Assistant**  
> *Developed for College Demonstration by **Shivam Yadav***

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📖 Overview

**EV Charge Smart** is an interactive, modern web application built with **Streamlit**, **Pandas**, and **Plotly**. Designed specifically for engineering and college presentations, it demystifies electric vehicle (EV) charging physics, compares charging infrastructure across Indian grid conditions, estimates charging time and energy consumption, and calculates financial and environmental savings against fossil fuel vehicles.

---

## 🌟 Key Features & Pages

The application features sidebar navigation with 6 distinct modules:

### 1. 🏠 Home
* Executive summary on why charger selection matters.
* High-impact metrics: running cost per km, grid efficiency, charging sweet spot (20% → 80%), and average commute stats.
* The EV Charging Hierarchy (Level 1 AC, Level 2 Wallbox, DC Fast Chargers).
* Guided presentation roadmap for live demos.

### 2. ⏱️ Charging Time Calculator
* **Inputs:**
  * Battery Pack Capacity (kWh)
  * Current State of Charge (%)
  * Target State of Charge (%)
  * Charger Power Output (kW)
  * Charging Efficiency (% default: 90%)
* **Input Validation:** Strict checks ensuring target SOC is higher than current SOC and values are positive.
* **Results:**
  * Total duration formatted in hours and minutes.
  * Net energy added in kWh.
  * Effective power delivered to the battery cells.
  * Estimated real-world range added (km).
* **Battery Physics Visualization:** Interactive Plotly graph comparing the **linear theoretical model** against the **realistic Li-ion BMS curve** (highlighting the crucial post-80% Constant Voltage tapering phase).

### 3. 🧭 Charger Selection Guide
* Built-in profiles for top-selling Indian electric vehicles:
  * **Tata Nexon EV Long Range** (40.5 kWh, 7.2 kW AC, 50 kW DC)
  * **Tata Tiago EV** (24 kWh, 3.3 kW AC, 25 kW DC)
  * **MG ZS EV** (50.3 kWh, 7.4 kW AC, 50 kW DC)
  * **Mahindra XUV400 EL Pro** (39.4 kWh, 7.2 kW AC, 50 kW DC)
  * **Tata Punch EV Long Range** (35 kWh, 7.2 kW AC, 50 kW DC)
  * **Hyundai Ioniq 5** (72.6 kWh, 11 kW AC, 350 kW DC)
  * **Custom EV** option with editable battery size and accept rates.
* **Input Parameters:** Daily travel distance (km), charging location (Home, Office, Highway, Apartment), budget preference, and parking dwell time.
* **Intelligent Recommendation Engine:** Recommends the optimal charger tier (Level 1, Level 2 Wallbox, or DC Fast) with engineering justifications, daily kWh requirement calculation, and onboard charger (OBC) compatibility warnings.

### 4. ⚡ Charger Comparison
* Side-by-side benchmark of 6 charger categories:
  1. **Level 1 AC (Portable / 15A Socket)** — 3.3 kW
  2. **AC Level 2 Wallbox** — 7.4 kW
  3. **AC Commercial Wallbox** — 22.0 kW
  4. **DC Fast Charger** — 30.0 kW
  5. **DC Rapid Charger** — 60.0 kW
  6. **DC Ultra-Fast Charger** — 120.0 kW
* Benchmarked on:
  * Power (kW)
  * Charging duration for 20% → 80% on a selectable battery pack (default 40 kWh)
  * Power supply / grid type (1-Phase 16A, 1-Phase 32A, 3-Phase 415V)
  * Typical use cases and Indian rupee cost ranges.
* Visual Plotly charts: duration comparisons and equipment cost scaling.

### 5. 💰 Cost & Savings Estimator
* Calculates cost per charge (0→100% and 20→80%) and cost per kilometer.
* Preset electricity tariffs in India:
  * Domestic standard slab (₹ 7.50 / kWh)
  * Domestic off-peak / night slab (₹ 5.50 / kWh)
  * Commercial / Public AC (₹ 12.00 / kWh)
  * Public DC Fast station (₹ 18.50 / kWh)
  * Custom tariff rates.
* Financial savings vs petrol / diesel cars with monthly and annual projections.
* Environmental impact: metric kilograms of $CO_2$ emissions avoided per year.

### 6. ℹ️ About
* Project purpose and academic context.
* Student author credentials: **Shivam Yadav**.
* LaTeX mathematical formulations of all equations.
* Technical assumptions and standard references.

---

## 📐 Mathematical Formulation

### 1. Charging Duration Formula
$$\text{Time (hours)} = \frac{\text{Battery (kWh)} \times \left(\frac{\text{Target\%} - \text{Current\%}}{100}\right)}{\text{Charger (kW)} \times \left(\frac{\text{Efficiency\%}}{100}\right)}$$

### 2. Energy Required from Grid
$$E_{\text{grid}} = \frac{E_{\text{added}}}{\eta_{\text{charging}}}$$

### 3. Total Cost per Session
$$\text{Cost (₹)} = E_{\text{grid}} \times \text{Tariff Rate (₹/kWh)}$$

### 4. Running Cost per Kilometer
$$\text{Cost}_{\text{km}} = \frac{\text{Tariff Rate}}{\text{Efficiency (km/kWh)} \times \eta_{\text{charging}}}$$

---

## 🚀 Local Installation & Quickstart

### Prerequisites
* Python 3.9, 3.10, 3.11, or 3.12 installed
* Git

### Step-by-Step Setup

1. **Clone or navigate to the project directory:**
   ```bash
   cd ev-charge-smart
   ```

2. **Create and activate a virtual environment (recommended):**
   * On Windows:
     ```powershell
     python -m venv .venv
     .venv\Scripts\activate
     ```
   * On macOS / Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Streamlit application:**
   ```bash
   streamlit run app.py
   ```

5. **Open in your browser:**
   The application will automatically launch at `http://localhost:8501`.

---

## ☁️ Deployment on Streamlit Community Cloud (Free)

This repository is pre-configured for one-click deployment on **Streamlit Community Cloud**:

1. Push this folder to a new public GitHub repository:
   ```bash
   git init
   git add .
   git commit -m "Initial commit of EV Charge Smart"
   git branch -M main
   git remote add origin https://github.com/<your-username>/ev-charge-smart.git
   git push -u origin main
   ```
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Click **New app**.
4. Select your repository: `<your-username>/ev-charge-smart`.
5. Set branch to `main` and main file path to `app.py`.
6. Click **Deploy!** Your app will be live with a shareable URL in minutes.

---

## 🗂️ Project Structure

```
ev-charge-smart/
├── .streamlit/
│   └── config.toml          # Custom dark EV green/blue theme styling
├── .gitignore               # Ignored files (virtualenv, cache, OS files)
├── requirements.txt         # Production dependencies (streamlit, pandas, plotly, numpy)
├── README.md                # Project documentation & deployment guide
└── app.py                   # Complete multi-page application source code
```

---

## 👨‍🎓 Project Credits

* **Author:** Shivam Yadav
* **Course / Context:** College Class Demonstration Project
* **Technology Stack:** Python 3, Streamlit, Pandas, Plotly Express & Graph Objects
