"""Deterministic ownership calculation tools for EV Companion."""

def estimate_charging_cost(energy_kwh: float, tariff_per_kwh: float) -> dict:
    """Estimate the cost of charging an EV."""

    if energy_kwh < 0:
        raise ValueError("Energy cannot be negative.")

    if tariff_per_kwh < 0:
        raise ValueError("Electricity tariff cannot be negative.")

    cost = energy_kwh * tariff_per_kwh

    return {
        "energy_kwh": energy_kwh,
        "tariff_per_kwh": tariff_per_kwh,
        "charging_cost": round(cost, 2),
        "currency": "INR",
    }


def estimate_driving_range(usable_battery_kwh: float, consumption_kwh_per_100km: float) -> dict:
    """Estimate BEV driving range."""

    if usable_battery_kwh <= 0:
        raise ValueError("Battery capacity must be positive.")

    if consumption_kwh_per_100km <= 0:
        raise ValueError("Energy consumption must be positive.")

    range_km = (usable_battery_kwh / consumption_kwh_per_100km) * 100

    return {
        "usable_battery_kwh": usable_battery_kwh,
        "consumption_kwh_per_100km": consumption_kwh_per_100km,
        "estimated_range_km": round(range_km, 2),
    }


def estimate_tco(
    purchase_price: float,
    annual_distance_km: float,
    consumption_kwh_per_100km: float,
    electricity_tariff_per_kwh: float,
    annual_maintenance_cost: float,
    ownership_years: int,
    residual_value : float | None = None,
    annual_depreciation_rate : float | None = None,
) -> dict:
    """Estimate simplified BEV ownership cost."""

    if purchase_price < 0:
        raise ValueError("Purchase price cannot be negative.")

    if annual_distance_km < 0:
        raise ValueError("Annual distance cannot be negative.")
        
    if consumption_kwh_per_100km <= 0:
        raise ValueError("Energy consumption must be positive.")
        
    if electricity_tariff_per_kwh < 0:
        raise ValueError("Electricity tariff cannot be negative.")

    if annual_maintenance_cost < 0:
        raise ValueError("Maintenance cost cannot be negative.")

    if ownership_years <= 0:
        raise ValueError("Ownership period must be positive.")
        
    # Exactly one depreciation method must be provided.
    if (residual_value is None) == (annual_depreciation_rate is None):
        raise ValueError("Provide either residual_value or annual_depreciation_rate, but not both.")

    # Determine residual value.
    if residual_value is not None:

        if not 0 <= residual_value <= purchase_price:
            raise ValueError("Residual value must be between zero and purchase price.")

        depreciation_method = "user_supplied_residual_value"

    else:

        if not 0 <= annual_depreciation_rate < 1:
            raise ValueError("Annual depreciation rate must be between 0 and 1.")

        residual_value = purchase_price * (1 - annual_depreciation_rate) ** ownership_years

        depreciation_method = "estimated_depreciation_rate"

    # Vehicle depreciation
    depreciation = purchase_price - residual_value

    # Annual electricity consumption
    annual_energy_kwh = (annual_distance_km / 100) * consumption_kwh_per_100km

    annual_charging_cost = estimate_charging_cost(annual_energy_kwh, electricity_tariff_per_kwh)["charging_cost"]

    total_electricity_cost = annual_charging_cost * ownership_years

    total_maintenance_cost = annual_maintenance_cost * ownership_years

    total_cost = depreciation + total_electricity_cost + total_maintenance_cost
    
    return {
        "purchase_price": round(purchase_price, 2),
        "residual_value": round(residual_value, 2),
        "depreciation": round(depreciation, 2),
        "depreciation_method": depreciation_method,
        "ownership_years": ownership_years,
        "total_electricity_cost": round(total_electricity_cost, 2),
        "total_maintenance_cost": round(total_maintenance_cost, 2),        
        "total_ownership_cost": round(total_cost, 2),
        "currency": "INR",
    }
