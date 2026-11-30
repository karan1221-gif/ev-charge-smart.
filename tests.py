"""
tests.py - Validation Tests for EV Charging Calculator
Uses plain Python assert statements with hand-calculated expected values.
Can be run via `python tests.py` or imported into the Streamlit app.
"""

from typing import List, Dict, Any
from calculator import (
    calculate_battery_energy,
    calculate_grid_energy,
    calculate_energy_split,
    get_actual_power,
    calculate_charging_time,
    calculate_current_and_crate,
    evaluate_chargers
)


def run_all_validation_tests() -> List[Dict[str, str]]:
    """
    Runs all 6 comprehensive validation test cases.
    Returns a list of dicts suitable for display in Streamlit or terminal:
    [{"Test Case": ..., "Expected": ..., "Actual": ..., "Status": "PASS"/"FAIL"}]
    """
    records = []

    # -------------------------------------------------------------------------
    # TEST CASE 1: Default Scenario (40 kWh, 400 V, 20% -> 90%)
    # -------------------------------------------------------------------------
    desc_1 = "Case 1: Default (40 kWh, 400 V, 20%→90%, 90% eff, 7.4 kW AC limit, 50 kW DC max)"
    res_1 = evaluate_chargers(
        capacity_kwh=40.0,
        nominal_voltage_v=400.0,
        start_soc=20.0,
        target_soc=90.0,
        efficiency_pct=90.0,
        tariff_ac=8.0,
        tariff_dc=15.0,
        vehicle_ac_limit=7.4,
        vehicle_dc_max=50.0,
        taper_factor=0.50
    )

    # Hand calculations:
    # Energy: 40 * 0.7 = 28.00 kWh
    # Grid: 28.00 / 0.9 = 31.11 kWh
    # Split: 24.00 kWh up to 80%, 4.00 kWh above 80%
    # AC 3.3: 24/3.3 + 4/(3.3*0.5) = 32 / 3.3 = 9.70 h
    # AC 7.4: 32 / 7.4 = 4.32 h, cost = 31.111 * 8 = Rs 249
    # AC 22: limited to 7.4 kW -> 4.32 h
    # DC 30: 32 / 30 = 1.07 h (64 min), cost = 31.111 * 15 = Rs 467
    # DC 60: limited to 50 kW -> 32 / 50 = 0.64 h
    # Fastest: DC 60 kW, current = 50 * 1000 / 400 = 125 A, C-rate = 1.25 C
    try:
        assert round(res_1["battery_energy"], 2) == 28.00, f"Expected 28.00, got {res_1['battery_energy']}"
        assert round(res_1["grid_energy"], 2) == 31.11, f"Expected 31.11, got {res_1['grid_energy']}"

        ch_map = {c["charger"]: c for c in res_1["chargers"]}
        assert round(ch_map["AC 3.3 kW"]["time_h"], 2) == 9.70
        assert round(ch_map["AC 7.4 kW"]["time_h"], 2) == 4.32
        assert round(ch_map["AC 22 kW"]["time_h"], 2) == 4.32
        assert ch_map["AC 22 kW"]["is_limited"] is True
        assert round(ch_map["DC 30 kW"]["time_h"], 2) == 1.07
        assert int(round(ch_map["DC 30 kW"]["time_min"])) == 64
        assert round(ch_map["DC 60 kW"]["time_h"], 2) == 0.64
        assert ch_map["DC 60 kW"]["is_limited"] is True

        assert res_1["fastest_charger"]["charger"] == "DC 60 kW"
        assert round(res_1["fastest_charger"]["current_a"], 1) == 125.0
        assert round(res_1["fastest_charger"]["c_rate"], 2) == 1.25

        assert ch_map["AC 7.4 kW"]["cost_rounded"] == 249
        assert ch_map["DC 30 kW"]["cost_rounded"] == 467

        records.append({
            "Test Case": desc_1,
            "Expected": "Energy: 28.0 kWh, Grid: 31.11 kWh, AC 7.4: 4.32 h (Rs 249), DC 30: 1.07 h (Rs 467), Fastest: 125 A / 1.25 C",
            "Actual": f"Energy: {res_1['battery_energy']:.1f} kWh, Grid: {res_1['grid_energy']:.2f} kWh, AC 7.4: {ch_map['AC 7.4 kW']['time_h']:.2f} h (Rs {ch_map['AC 7.4 kW']['cost_rounded']}), DC 30: {ch_map['DC 30 kW']['time_h']:.2f} h (Rs {ch_map['DC 30 kW']['cost_rounded']}), Fastest: {res_1['fastest_charger']['current_a']:.0f} A / {res_1['fastest_charger']['c_rate']:.2f} C",
            "Status": "PASS"
        })
    except AssertionError as e:
        records.append({
            "Test Case": desc_1,
            "Expected": "Default calculation matching prompt specifications",
            "Actual": str(e),
            "Status": "FAIL"
        })

    # -------------------------------------------------------------------------
    # TEST CASE 2: Below 80% only with no taper (20% -> 70%)
    # -------------------------------------------------------------------------
    desc_2 = "Case 2: Below 80% only with no taper (40 kWh, 20%→70%)"
    try:
        e_bat = calculate_battery_energy(40.0, 20.0, 70.0)
        e_up, e_above = calculate_energy_split(40.0, 20.0, 70.0)
        t_74 = calculate_charging_time(e_up, e_above, 7.4, 0.5)
        t_dc30 = calculate_charging_time(e_up, e_above, 30.0, 0.5)

        # Hand calculations:
        # Energy = 40 * 0.5 = 20.00 kWh
        # e_up = 20.00 kWh, e_above = 0.00 kWh
        # t_74 = 20 / 7.4 = 2.7027... -> 2.70 h
        # t_dc30 = 20 / 30 = 0.666... -> 0.67 h (40 min)
        assert round(e_bat, 2) == 20.00
        assert round(e_up, 2) == 20.00
        assert round(e_above, 2) == 0.00
        assert round(t_74, 2) == 2.70
        assert round(t_dc30, 2) == 0.67

        records.append({
            "Test Case": desc_2,
            "Expected": "Energy: 20.0 kWh, Above 80%: 0.0 kWh, AC 7.4: 2.70 h, DC 30: 0.67 h (40 min)",
            "Actual": f"Energy: {e_bat:.1f} kWh, Above 80%: {e_above:.1f} kWh, AC 7.4: {t_74:.2f} h, DC 30: {t_dc30:.2f} h ({int(round(t_dc30*60))} min)",
            "Status": "PASS"
        })
    except AssertionError as e:
        records.append({
            "Test Case": desc_2,
            "Expected": "Zero taper time for charge below 80%",
            "Actual": str(e),
            "Status": "FAIL"
        })

    # -------------------------------------------------------------------------
    # TEST CASE 3: Starting above 80% (80% -> 95%)
    # -------------------------------------------------------------------------
    desc_3 = "Case 3: Starting above 80% (40 kWh, 80%→95%)"
    try:
        e_bat_3 = calculate_battery_energy(40.0, 80.0, 95.0)
        e_up_3, e_above_3 = calculate_energy_split(40.0, 80.0, 95.0)
        t_74_3 = calculate_charging_time(e_up_3, e_above_3, 7.4, 0.5)
        t_dc30_3 = calculate_charging_time(e_up_3, e_above_3, 30.0, 0.5)

        # Hand calculations:
        # Energy = 40 * 0.15 = 6.00 kWh
        # e_up = 0.00 kWh, e_above = 6.00 kWh
        # t_74 = 6 / (7.4 * 0.5) = 12 / 7.4 = 1.6216... -> 1.62 h
        # t_dc30 = 6 / (30 * 0.5) = 12 / 30 = 0.40 h (24 min)
        assert round(e_bat_3, 2) == 6.00
        assert round(e_up_3, 2) == 0.00
        assert round(e_above_3, 2) == 6.00
        assert round(t_74_3, 2) == 1.62
        assert round(t_dc30_3, 2) == 0.40

        records.append({
            "Test Case": desc_3,
            "Expected": "Energy: 6.0 kWh, Up to 80%: 0.0 kWh, AC 7.4: 1.62 h, DC 30: 0.40 h (24 min)",
            "Actual": f"Energy: {e_bat_3:.1f} kWh, Up to 80%: {e_up_3:.1f} kWh, AC 7.4: {t_74_3:.2f} h, DC 30: {t_dc30_3:.2f} h ({int(round(t_dc30_3*60))} min)",
            "Status": "PASS"
        })
    except AssertionError as e:
        records.append({
            "Test Case": desc_3,
            "Expected": "100% tapered charging when starting at or above 80%",
            "Actual": str(e),
            "Status": "FAIL"
        })

    # -------------------------------------------------------------------------
    # TEST CASE 4: AC 22 kW limited to vehicle AC limit (7.4 kW)
    # -------------------------------------------------------------------------
    desc_4 = "Case 4: AC 22 kW charger with 7.4 kW vehicle AC limit"
    try:
        p_act_4, is_lim_4 = get_actual_power("AC", 22.0, vehicle_ac_limit=7.4, vehicle_dc_max=50.0)
        e_up_4, e_above_4 = calculate_energy_split(40.0, 20.0, 90.0)
        t_22_4 = calculate_charging_time(e_up_4, e_above_4, p_act_4, 0.5)
        t_74_4 = calculate_charging_time(e_up_4, e_above_4, 7.4, 0.5)

        # Hand calculations:
        # p_act = min(22.0, 7.4) = 7.4 kW, is_limited = True
        # t_22 = t_74 = 4.32 h
        assert p_act_4 == 7.4
        assert is_lim_4 is True
        assert round(t_22_4, 2) == 4.32
        assert t_22_4 == t_74_4

        records.append({
            "Test Case": desc_4,
            "Expected": "Actual power: 7.4 kW, is_limited: True, Time: 4.32 h (identical to AC 7.4 kW)",
            "Actual": f"Actual power: {p_act_4:.1f} kW, is_limited: {is_lim_4}, Time: {t_22_4:.2f} h",
            "Status": "PASS"
        })
    except AssertionError as e:
        records.append({
            "Test Case": desc_4,
            "Expected": "AC 22 kW limited strictly to vehicle limit 7.4 kW",
            "Actual": str(e),
            "Status": "FAIL"
        })

    # -------------------------------------------------------------------------
    # TEST CASE 5: DC 60 kW limited to vehicle DC max (50 kW)
    # -------------------------------------------------------------------------
    desc_5 = "Case 5: DC 60 kW charger with 50 kW vehicle DC max limit"
    try:
        p_act_5, is_lim_5 = get_actual_power("DC", 60.0, vehicle_ac_limit=7.4, vehicle_dc_max=50.0)
        e_up_5, e_above_5 = calculate_energy_split(40.0, 20.0, 90.0)
        t_dc60_5 = calculate_charging_time(e_up_5, e_above_5, p_act_5, 0.5)

        # Hand calculations:
        # p_act = min(60.0, 50.0) = 50.0 kW, is_limited = True
        # t = 24 / 50 + 4 / (50 * 0.5) = 32 / 50 = 0.64 h (38.4 min)
        assert p_act_5 == 50.0
        assert is_lim_5 is True
        assert round(t_dc60_5, 2) == 0.64

        records.append({
            "Test Case": desc_5,
            "Expected": "Actual power: 50.0 kW, is_limited: True, Time: 0.64 h (38 min)",
            "Actual": f"Actual power: {p_act_5:.1f} kW, is_limited: {is_lim_5}, Time: {t_dc60_5:.2f} h ({int(round(t_dc60_5*60))} min)",
            "Status": "PASS"
        })
    except AssertionError as e:
        records.append({
            "Test Case": desc_5,
            "Expected": "DC 60 kW limited strictly to vehicle max 50 kW",
            "Actual": str(e),
            "Status": "FAIL"
        })

    # -------------------------------------------------------------------------
    # TEST CASE 6: Different Battery (60 kWh / 350 V, 10% -> 85%)
    # -------------------------------------------------------------------------
    desc_6 = "Case 6: Custom battery (60 kWh, 350 V, 10%→85%, 90% eff)"
    try:
        e_bat_6 = calculate_battery_energy(60.0, 10.0, 85.0)
        e_grid_6 = calculate_grid_energy(e_bat_6, 90.0)
        e_up_6, e_above_6 = calculate_energy_split(60.0, 10.0, 85.0)

        # Actual powers
        p_74, _ = get_actual_power("AC", 7.4, 7.4, 50.0)
        p_dc30, _ = get_actual_power("DC", 30.0, 7.4, 50.0)
        p_dc60, _ = get_actual_power("DC", 60.0, 7.4, 50.0)

        t_74_6 = calculate_charging_time(e_up_6, e_above_6, p_74, 0.5)
        t_dc30_6 = calculate_charging_time(e_up_6, e_above_6, p_dc30, 0.5)
        t_dc60_6 = calculate_charging_time(e_up_6, e_above_6, p_dc60, 0.5)

        cur_dc60, crate_dc60 = calculate_current_and_crate(p_dc60, 350.0, 60.0)

        # Hand calculations:
        # Energy = 60 * 0.75 = 45.00 kWh
        # Grid = 45 / 0.9 = 50.00 kWh
        # e_up = 60 * 0.7 = 42.00 kWh, e_above = 60 * 0.05 = 3.00 kWh
        # t_74 = 42 / 7.4 + 3 / (7.4 * 0.5) = 48 / 7.4 = 6.486... -> 6.49 h
        # t_dc30 = 42 / 30 + 3 / 15 = 48 / 30 = 1.60 h (96 min)
        # t_dc60 = 42 / 50 + 3 / 25 = 48 / 50 = 0.96 h (57.6 min)
        # cur = 50 * 1000 / 350 = 142.857... -> 142.86 A
        # crate = 50 / 60 = 0.833... -> 0.83 C
        assert round(e_bat_6, 2) == 45.00
        assert round(e_grid_6, 2) == 50.00
        assert round(e_up_6, 2) == 42.00
        assert round(e_above_6, 2) == 3.00
        assert round(t_74_6, 2) == 6.49
        assert round(t_dc30_6, 2) == 1.60
        assert round(t_dc60_6, 2) == 0.96
        assert round(cur_dc60, 2) == 142.86
        assert round(crate_dc60, 2) == 0.83

        records.append({
            "Test Case": desc_6,
            "Expected": "Energy: 45.0 kWh, Grid: 50.0 kWh, AC 7.4: 6.49 h, DC 30: 1.60 h, DC 60: 0.96 h (142.86 A / 0.83 C)",
            "Actual": f"Energy: {e_bat_6:.1f} kWh, Grid: {e_grid_6:.2f} kWh, AC 7.4: {t_74_6:.2f} h, DC 30: {t_dc30_6:.2f} h, DC 60: {t_dc60_6:.2f} h ({cur_dc60:.2f} A / {crate_dc60:.2f} C)",
            "Status": "PASS"
        })
    except AssertionError as e:
        records.append({
            "Test Case": desc_6,
            "Expected": "Custom battery parameters calculated accurately",
            "Actual": str(e),
            "Status": "FAIL"
        })

    return records


if __name__ == "__main__":
    print("=" * 75)
    print("RUNNING EV CHARGING CALCULATOR VALIDATION SUITE (plain assert)")
    print("=" * 75)
    test_results = run_all_validation_tests()
    all_passed = True
    for t in test_results:
        status_symbol = "✓ PASS" if t["Status"] == "PASS" else "✗ FAIL"
        print(f"\n[{status_symbol}] {t['Test Case']}")
        print(f"  Expected: {t['Expected']}")
        print(f"  Actual:   {t['Actual']}")
        if t["Status"] != "PASS":
            all_passed = False

    print("\n" + "=" * 75)
    if all_passed:
        print(f"ALL {len(test_results)} VALIDATION TESTS PASSED PERFECTLY!")
    else:
        print("SOME TESTS FAILED!")
        exit(1)
    print("=" * 75)
