import pytest

from app.tools.ownership import estimate_charging_cost, estimate_driving_range, estimate_tco

def test_charging_cost():
    result = estimate_charging_cost(50, 8)

    assert result["charging_cost"] == 400

def test_driving_range():
    result = estimate_driving_range(60, 15)

    assert result["estimated_range_km"] == 400

def test_tco_with_known_residual_value():
    result = estimate_tco(
        purchase_price=1_500_000,
        annual_distance_km=12_000,
        consumption_kwh_per_100km=15,
        electricity_tariff_per_kwh=8,
        annual_maintenance_cost=10_000,
        ownership_years=5,
        residual_value=500_000,
    )

    assert result["depreciation"] == 1_000_000
    assert result["total_ownership_cost"] == 1_122_000


def test_tco_with_estimated_depreciation():
    result = estimate_tco(
        purchase_price=1_500_000,
        annual_distance_km=12_000,
        consumption_kwh_per_100km=15,
        electricity_tariff_per_kwh=8,
        annual_maintenance_cost=10_000,
        ownership_years=5,
        annual_depreciation_rate=0.10,
    )

    assert result["residual_value"] == 885735
    assert result["depreciation"] == 614265
    assert result["total_ownership_cost"] == 736265


def test_tco_requires_one_depreciation_method():
    with pytest.raises(ValueError):
        estimate_tco(
            purchase_price=1_500_000,
            annual_distance_km=12_000,
            consumption_kwh_per_100km=15,
            electricity_tariff_per_kwh=8,
            annual_maintenance_cost=10_000,
            ownership_years=5,
        )


def test_tco_rejects_both_depreciation_methods():
    with pytest.raises(ValueError):
        estimate_tco(
            purchase_price=1_500_000,
            annual_distance_km=12_000,
            consumption_kwh_per_100km=15,
            electricity_tariff_per_kwh=8,
            annual_maintenance_cost=10_000,
            ownership_years=5,
            residual_value=500_000,
            annual_depreciation_rate=0.10,
        )

def test_tco_rejects_invalid_residual_value():
    with pytest.raises(ValueError):
        estimate_tco(
            purchase_price=1_500_000,
            annual_distance_km=12_000,
            consumption_kwh_per_100km=15,
            electricity_tariff_per_kwh=8,
            annual_maintenance_cost=10_000,
            ownership_years=5,
            residual_value=1_600_000,
        )

def test_tco_rejects_invalid_annual_depreciation_rate():
    with pytest.raises(ValueError):
        estimate_tco(
            purchase_price=1_500_000,
            annual_distance_km=12_000,
            consumption_kwh_per_100km=15,
            electricity_tariff_per_kwh=8,
            annual_maintenance_cost=10_000,
            ownership_years=5,
            annual_depreciation_rate=-0.2,
        )

def test_invalid_battery_capacity():
    with pytest.raises(ValueError):
        estimate_driving_range(0, 15)


def test_negative_charging_energy():
    with pytest.raises(ValueError):
        estimate_charging_cost(-10, 8)

