"""Tests for Washington electric vehicle data processing."""

import math
import pandas as pd
import geopandas as gpd
from shapely.geometry import Polygon

from data_processing import (
    clean_models,
    match_models,
    public_stations,
    assign_counties,
    compare_counties
)


def test_clean_models() -> None:
    """Tests manufacturer, model, and fuel type cleaning."""
    ev = pd.DataFrame({
        "Make": [" nissan "],
        "Model": [" leaf "],
        "Electric Vehicle Type": [
            "Battery Electric Vehicle (BEV)"
        ]
    })

    tax = pd.DataFrame({
        "Make": ["Nissan"],
        "Vehicle Model Description": ["Leaf"],
        "Alternative Fuel Type": ["Battery Electric"]
    })

    ev_clean, tax_clean = clean_models(ev, tax)

    assert ev_clean["Make"].iloc[0] == "NISSAN"
    assert ev_clean["Model"].iloc[0] == "LEAF"
    assert tax_clean["Make"].iloc[0] == "NISSAN"
    assert tax_clean["Vehicle Model Description"].iloc[0] == "LEAF"
    assert ev_clean["Fuel Type"].iloc[0] == "Battery Electric"

    # Check that the original data was not changed.
    assert ev["Make"].iloc[0] == " nissan "


def test_match_models() -> None:
    """Tests matching vehicles by make, model, year, and fuel."""
    ev = pd.DataFrame({
        "Make": ["NISSAN", "TESLA", "NISSAN"],
        "Model": ["LEAF", "MODEL Y", "LEAF"],
        "Model Year": [2022, 2023, 2022],
        "Fuel Type": [
            "Battery Electric",
            "Battery Electric",
            "Plug-in Hybrid"
        ]
    })

    tax = pd.DataFrame({
        "Make": ["NISSAN"],
        "Vehicle Model Description": ["LEAF"],
        "Model Year": [2022],
        "Fuel Type": ["Battery Electric"]
    })

    matches = match_models(ev, tax)

    assert len(matches) == 1
    assert matches["Make"].iloc[0] == "NISSAN"
    assert matches["Model"].iloc[0] == "LEAF"


def test_public_stations() -> None:
    """Tests filtering public operational Washington stations."""
    stations = pd.DataFrame({
        "State": ["WA", "WA", "OR", "WA", "WA"],
        "Fuel Type Code": ["ELEC", "ELEC", "ELEC", "ELEC", "CNG"],
        "Status Code": ["E", "E", "E", "T", "E"],
        "Groups With Access Code": [
            "Public",
            "Private",
            "Public",
            "Public",
            "Public"
        ]
    })

    result = public_stations(stations)

    assert len(result) == 1
    assert result["State"].iloc[0] == "WA"
    assert result["Status Code"].iloc[0] == "E"
    assert result["Fuel Type Code"].iloc[0] == "ELEC"


def test_assign_counties() -> None:
    """Tests geographic matching using a sample county boundary."""
    boundary = Polygon([
        (-123, 47),
        (-122, 47),
        (-122, 48),
        (-123, 48)
    ])

    counties = gpd.GeoDataFrame(
        {"JURLBL": ["Test County"]},
        geometry=[boundary],
        crs="EPSG:4326"
    )

    stations = pd.DataFrame({
        "Longitude": [-122.5, -120.0],
        "Latitude": [47.5, 45.0]
    })

    result = assign_counties(stations, counties)

    assert len(result) == 2
    assert result["County"].iloc[0] == "Test County"
    assert pd.isnull(result["County"].iloc[1])


def test_compare_counties() -> None:
    """Tests county counts, station ratios, and missing values."""
    ev = pd.DataFrame({
        "County": ["King", "King", "Pierce", "Kitsap"],
        "State": ["WA", "WA", "WA", "WA"]
    })

    stations = pd.DataFrame({
        "County": ["King", "Pierce"]
    })

    result = compare_counties(ev, stations)

    king = result[result["County"] == "King"]
    pierce = result[result["County"] == "Pierce"]
    kitsap = result[result["County"] == "Kitsap"]

    assert len(result) == 3

    assert king["EV Registrations"].iloc[0] == 2
    assert king["Charging Stations"].iloc[0] == 1
    assert math.isclose(king["EVs per Station"].iloc[0], 2.0)

    assert pierce["EV Registrations"].iloc[0] == 1
    assert pierce["Charging Stations"].iloc[0] == 1

    assert kitsap["Charging Stations"].iloc[0] == 0
    assert pd.isnull(kitsap["EVs per Station"].iloc[0])


def main() -> None:
    """Runs all data processing tests."""
    test_clean_models()
    test_match_models()
    test_public_stations()
    test_assign_counties()
    test_compare_counties()

    print("All tests passed!")


if __name__ == "__main__":
    main()
