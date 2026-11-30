"""
calculator.py - Pure Python EV Charging Calculations Module
No Streamlit dependencies. All formulas and validation functions.
"""

from typing import Dict, List, Tuple, Any

DEFAULT_CHARGERS: List[Dict[str, Any]] = [
    {"name": "AC 3.3 kW", "type": "AC", "rated_kw": 3.3},
    {"name": "AC 7.4 kW", "type": "AC", "rated_kw": 7.4},
    {"name": "AC 22 kW", "type": "AC", "rated_kw": 22.0},
    {"name": "DC 30 kW", "type": "DC", "rated_kw": 30.0},
    {"name": "DC 60 kW", "type": "DC", "rated_kw": 60.0},
]


def calculate_battery_energy(capacity_kwh: float, start_soc: float, target_soc: float) -> float:
    """
    Energy into battery = capacity x (target - start)/100
    """
    if target_soc <= start_soc:
        raise ValueError("Target SOC must be greater than Start SOC.")
    if capacity_kwh <= 0:
        raise ValueError("Battery capacity must be greater than zero.")
    return capacity_kwh * (target_soc - start_soc) / 100.0


def calculate_grid_energy(battery_energy_kwh: float, efficiency_pct: float) -> float:
    """
    Energy from grid = battery energy / efficiency
    """
    if efficiency_pct <= 0:
        raise ValueError("Charger efficiency must be greater than zero.")
    return battery_energy_kwh / (efficiency_pct / 100.0)


def calculate_energy_split(capacity_kwh: float, start_soc: float, target_soc: float) -> Tuple[float, float]:
    """
    Energy up to 80% = capacity x (min(target,80) - start)/100 (0 if start >= 80)
    Energy above 80% = capacity x (target - max(start,80))/100 (0 if target <= 80)
    """
    if target_soc <= start_soc:
        raise ValueError("Target SOC must be greater than Start SOC.")
    if capacity_kwh <= 0:
        raise ValueError("Battery capacity must be greater than zero.")

    # Energy up to 80%
    if start_soc >= 80.0:
        energy_up_to_80 = 0.0
    else:
        energy_up_to_80 = capacity_kwh * (min(target_soc, 80.0) - start_soc) / 100.0

    # Energy above 80%
    if target_soc <= 80.0:
        energy_above_80 = 0.0
    else:
        energy_above_80 = capacity_kwh * (target_soc - max(start_soc, 80.0)) / 100.0

    return energy_up_to_80, energy_above_80


def get_actual_power(charger_type: str, rated_kw: float, vehicle_ac_limit: float, vehicle_dc_max: float) -> Tuple[float, bool]:
    """
    Actual power = min(charger kW, vehicle AC limit) for AC;
                   min(charger kW, vehicle DC max) for DC
    Returns (actual_kw, is_limited)
    """
    if charger_type == "AC":
        actual_kw = min(rated_kw, vehicle_ac_limit)
        is_limited = rated_kw > vehicle_ac_limit
    else:
        actual_kw = min(rated_kw, vehicle_dc_max)
        is_limited = rated_kw > vehicle_dc_max
    return actual_kw, is_limited


def calculate_charging_time(
    energy_up_to_80: float,
    energy_above_80: float,
    actual_kw: float,
    taper_factor: float
) -> float:
    """
    Time (h) = energy_up_to_80 / power + energy_above_80 / (power x taper)
    """
    if actual_kw <= 0:
        raise ValueError("Actual power must be positive.")
    if taper_factor <= 0:
        raise ValueError("Taper factor must be positive.")

    time_before_80 = energy_up_to_80 / actual_kw if energy_up_to_80 > 0 else 0.0
    time_after_80 = energy_above_80 / (actual_kw * taper_factor) if energy_above_80 > 0 else 0.0
    return time_before_80 + time_after_80


def calculate_current_and_crate(actual_kw: float, nominal_voltage_v: float, capacity_kwh: float) -> Tuple[float, float]:
    """
    Current (A) = power x 1000 / voltage
    C-rate = current / (capacity x 1000 / voltage) = power / capacity
    """
    if nominal_voltage_v <= 0:
        raise ValueError("Nominal voltage must be positive.")
    if capacity_kwh <= 0:
        raise ValueError("Battery capacity must be positive.")

    current_a = actual_kw * 1000.0 / nominal_voltage_v
    battery_ah = capacity_kwh * 1000.0 / nominal_voltage_v
    c_rate = current_a / battery_ah
    return current_a, c_rate


def evaluate_chargers(
    capacity_kwh: float,
    nominal_voltage_v: float,
    start_soc: float,
    target_soc: float,
    efficiency_pct: float,
    tariff_ac: float,
    tariff_dc: float,
    vehicle_ac_limit: float,
    vehicle_dc_max: float,
    taper_factor: float,
    chargers: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Calculates table of charger results, fastest charger, and cheapest charger.
    """
    if chargers is None:
        chargers = DEFAULT_CHARGERS

    battery_energy = calculate_battery_energy(capacity_kwh, start_soc, target_soc)
    grid_energy = calculate_grid_energy(battery_energy, efficiency_pct)
    energy_up_to_80, energy_above_80 = calculate_energy_split(capacity_kwh, start_soc, target_soc)

    results = []
    min_time = float("inf")
    min_cost = float("inf")
    fastest_index = 0
    cheapest_index = 0

    for idx, ch in enumerate(chargers):
        name = ch["name"]
        ctype = ch["type"]
        rated_kw = ch["rated_kw"]

        actual_kw, is_limited = get_actual_power(ctype, rated_kw, vehicle_ac_limit, vehicle_dc_max)
        time_h = calculate_charging_time(energy_up_to_80, energy_above_80, actual_kw, taper_factor)
        time_min = time_h * 60.0

        tariff = tariff_ac if ctype == "AC" else tariff_dc
        cost_rs = grid_energy * tariff

        current_a, c_rate = calculate_current_and_crate(actual_kw, nominal_voltage_v, capacity_kwh)

        # Track fastest (min time) and cheapest (min cost, pick first on tie)
        if time_h < min_time:
            min_time = time_h
            fastest_index = idx

        if cost_rs < min_cost:
            min_cost = cost_rs
            cheapest_index = idx

        actual_kw_str = f"{actual_kw:.1f} (limited)" if is_limited else f"{actual_kw:.1f}"

        results.append({
            "charger": name,
            "type": ctype,
            "rated_kw": rated_kw,
            "actual_kw": actual_kw,
            "actual_kw_str": actual_kw_str,
            "is_limited": is_limited,
            "time_h": time_h,
            "time_min": time_min,
            "time_str": f"{time_h:.2f} h ({int(round(time_min))} min)",
            "cost_rs": cost_rs,
            "cost_rounded": int(round(cost_rs)),
            "current_a": current_a,
            "c_rate": c_rate,
            "tag": ""
        })

    # Assign tags
    for idx, r in enumerate(results):
        tags = []
        if idx == fastest_index:
            tags.append("FASTEST")
        if idx == cheapest_index:
            tags.append("CHEAPEST")
        r["tag"] = " / ".join(tags)

    fastest_charger = results[fastest_index]
    cheapest_charger = results[cheapest_index]

    return {
        "battery_energy": battery_energy,
        "grid_energy": grid_energy,
        "energy_up_to_80": energy_up_to_80,
        "energy_above_80": energy_above_80,
        "chargers": results,
        "fastest_charger": fastest_charger,
        "cheapest_charger": cheapest_charger
    }


def generate_soc_curve(
    capacity_kwh: float,
    start_soc: float,
    target_soc: float,
    actual_kw: float,
    taper_factor: float
) -> Tuple[List[float], List[float]]:
    """
    Generates (time_hours_list, soc_list) for plotting SOC vs Time.
    Starts at (0, start_soc), bends flatter at 80% if crossed, and ends at target_soc.
    """
    times = [0.0]
    socs = [start_soc]

    if start_soc < 80.0 and target_soc > 80.0:
        # Phase 1: start_soc to 80%
        e_p1 = capacity_kwh * (80.0 - start_soc) / 100.0
        t_80 = e_p1 / actual_kw
        times.append(t_80)
        socs.append(80.0)

        # Phase 2: 80% to target_soc
        e_p2 = capacity_kwh * (target_soc - 80.0) / 100.0
        t_total = t_80 + e_p2 / (actual_kw * taper_factor)
        times.append(t_total)
        socs.append(target_soc)
    else:
        # Single phase
        if target_soc <= 80.0:
            e_total = capacity_kwh * (target_soc - start_soc) / 100.0
            t_total = e_total / actual_kw
        else:
            e_total = capacity_kwh * (target_soc - start_soc) / 100.0
            t_total = e_total / (actual_kw * taper_factor)
        times.append(t_total)
        socs.append(target_soc)

    return times, socs
