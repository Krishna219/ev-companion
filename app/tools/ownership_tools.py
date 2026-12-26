"""LangChain tool wrappers for EV ownership calculations."""

from langchain_core.tools import tool

from app.tools.ownership import estimate_charging_cost, estimate_driving_range, estimate_tco

@tool
def charging_cost_tool(energy_kwh: float, tariff_per_kwh: float) -> dict:
    """Calculate EV charging cost using energy consumed in kWh and electricity tariff in INR per kWh."""

    return estimate_charging_cost(energy_kwh, tariff_per_kwh)


@tool
def driving_range_tool(usable_battery_kwh: float, consumption_kwh_per_100km: float) -> dict:
    """Estimate BEV driving range using usable battery capacity and energy consumption."""

    return estimate_driving_range(usable_battery_kwh, consumption_kwh_per_100km)


@tool
def tco_tool(
    purchase_price: float,
    annual_distance_km: float,
    consumption_kwh_per_100km: float,
    electricity_tariff_per_kwh: float,
    annual_maintenance_cost: float,
    ownership_years: int,
    residual_value: float | None = None,
    annual_depreciation_rate: float | None = None,
) -> dict:
    """Estimate BEV total ownership cost. Supply either residual_value in INR or annual_depreciation_rate as a fraction, such as 0.10 for 10%."""

    return estimate_tco(
        purchase_price=purchase_price,
        annual_distance_km=annual_distance_km,
        consumption_kwh_per_100km=consumption_kwh_per_100km,
        electricity_tariff_per_kwh=electricity_tariff_per_kwh,
        annual_maintenance_cost=annual_maintenance_cost,
        ownership_years=ownership_years,
        residual_value=residual_value,
        annual_depreciation_rate=annual_depreciation_rate,
    )


OWNERSHIP_TOOLS = [
    charging_cost_tool,
    driving_range_tool,
    tco_tool,
]
