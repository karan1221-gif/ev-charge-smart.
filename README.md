# Project 1 | EV Charging Calculator – Time and Charger Selection

> **Interactive Pure Python EV Charging Time & Charger Decision Dashboard**  
> *Author: **Shivam Yadav***

---

## 📖 Overview

**EV Charging Calculator** is a 100% pure Python single-page dashboard built with **Streamlit**, **Pandas**, and **Plotly** (zero HTML, zero CSS, zero `unsafe_allow_html`). It instantly recalculates charging duration, energy drawn, operating currents, C-rates, and financial costs whenever any input parameter changes.

---

## 🗂️ File Architecture

| File | Role |
| :--- | :--- |
| `calculator.py` | Pure calculation engine containing all mathematical formulas, power limits, taper dynamics, and zero Streamlit code. |
| `app.py` | Pure Streamlit UI consuming `calculator.py` and displaying metrics, tables, Plotly curves, and info cards. |
| `tests.py` | Automated validation test suite using plain Python `assert` with hand-calculated expected values. |
| `requirements.txt` | Core dependencies (`streamlit`, `pandas`, `plotly`). |
| `.streamlit/config.toml` | Custom dark blue/green theme styling (`#00D26A` primary, `#0E131F` background). |

---

## 📐 Formulas Implemented

1. **Energy into Battery ($E_{\text{bat}}$):**
   $$E_{\text{bat}} = \text{Capacity} \times \frac{\text{Target SOC} - \text{Start SOC}}{100}$$

2. **Energy Drawn from Grid ($E_{\text{grid}}$):**
   $$E_{\text{grid}} = \frac{E_{\text{bat}}}{\eta_{\text{charger}}}$$

3. **Actual Delivered Power ($P_{\text{actual}}$):**
   $$P_{\text{actual}} = \begin{cases} \min(P_{\text{charger}}, P_{\text{vehicle AC limit}}) & \text{for AC chargers} \\ \min(P_{\text{charger}}, P_{\text{vehicle DC max}}) & \text{for DC chargers} \end{cases}$$

4. **Energy Split at 80% SOC:**
   * $E_{\le 80\%} = \text{Capacity} \times \frac{\min(\text{Target}, 80) - \text{Start}}{100} \quad (\text{0 if Start} \ge 80)$
   * $E_{> 80\%} = \text{Capacity} \times \frac{\text{Target} - \max(\text{Start}, 80)}{100} \quad (\text{0 if Target} \le 80)$

5. **Charging Duration ($T$):**
   $$T = \frac{E_{\le 80\%}}{P_{\text{actual}}} + \frac{E_{> 80\%}}{P_{\text{actual}} \times \text{Taper Factor}}$$

6. **Electrical Current & C-rate:**
   $$I_{\text{charging}} = \frac{P_{\text{actual}} \times 1000}{V_{\text{nominal}}} \quad\quad \text{C-rate} = \frac{I_{\text{charging}}}{\text{Capacity}_{\text{Ah}}} = \frac{P_{\text{actual}}}{\text{Capacity}_{\text{kWh}}}$$

7. **Session Cost:**
   $$\text{Cost (Rs)} = E_{\text{grid}} \times \text{Tariff} \quad (\text{Home AC Tariff for AC; Public DC Tariff for DC})$$

---

## 🎯 Default Inputs & Expected Benchmark

* **Battery Capacity:** 40 kWh
* **Nominal Voltage:** 400 V
* **Start SOC → Target SOC:** 20% → 90%
* **Charger Efficiency:** 90%
* **Tariff (AC / DC):** Rs 8 / kWh and Rs 15 / kWh
* **Vehicle Limits:** AC limit 7.4 kW, DC max 50 kW
* **Taper Factor (>80% SOC):** 50% (power reduced by half)

### Expected Verification Results:
* **Energy into Battery:** 28.00 kWh
* **Energy Drawn from Grid:** 31.11 kWh
* **AC 3.3 kW:** 9.70 h (Rs 249)
* **AC 7.4 kW:** 4.32 h (Rs 249)
* **AC 22 kW:** 4.32 h (limited to 7.4 kW, Rs 249)
* **DC 30 kW:** 1.07 h (64 min, Rs 467)
* **DC 60 kW:** 0.64 h (limited to 50 kW, Rs 467, **Fastest**: 125 A current, 1.25 C rate)

---

## 🚀 Execution & Testing

### 1. Run Validation Test Suite
```bash
python tests.py
```
Runs 6 automated test cases with plain `assert` and verifies hand-calculated benchmarks.

### 2. Launch Streamlit Dashboard
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.
