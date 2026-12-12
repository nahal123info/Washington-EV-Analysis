"""Data processing for Washington electric vehicle analysis."""

import pandas as pd
import geopandas as gpd


def load_data(ev_path: str, tax_path: str,
              stations_path: str) -> tuple[pd.DataFrame,
                                           pd.DataFrame,
                                           pd.DataFrame]:
    """
    Takes three CSV file paths as strings and returns DataFrames
    containing EV registrations, tax listings, and charging stations.
    """
    ev = pd.read_csv(ev_path)
    tax = pd.read_csv(tax_path)
    stations = pd.read_csv(stations_path, low_memory=False)
    return ev, tax, stations


def clean_models(ev: pd.DataFrame,
                 tax: pd.DataFrame) -> tuple[pd.DataFrame,
                                             pd.DataFrame]:
    """
    Takes the EV and tax listing DataFrames and returns cleaned
    copies with standardized manufacturer, model, and fuel types.
    """
    ev = ev.copy()
    tax = tax.copy()

    ev["Make"] = ev["Make"].str.strip().str.upper()
    tax["Make"] = tax["Make"].str.strip().str.upper()

    ev["Model"] = ev["Model"].str.strip().str.upper()
    tax["Vehicle Model Description"] = (
        tax["Vehicle Model Description"].str.strip().str.upper()
    )

    ev["Fuel Type"] = ev["Electric Vehicle Type"].replace({
        "Battery Electric Vehicle (BEV)": "Battery Electric",
        "Plug-in Hybrid Electric Vehicle (PHEV)": "Plug-in Hybrid"
    })

    tax["Fuel Type"] = tax["Alternative Fuel Type"].str.strip()

    return ev, tax


def match_models(ev: pd.DataFrame,
                 tax: pd.DataFrame) -> pd.DataFrame:
    """
    Takes cleaned EV and tax listing DataFrames and returns
    registrations matching manufacturer, model, model year,
    and fuel type. Missing matching values are excluded.
    """
    keys = ["Make", "Model", "Model Year", "Fuel Type"]

    tax = tax.rename(
        columns={"Vehicle Model Description": "Model"}
    )

    tax = tax[keys].dropna().drop_duplicates()
    ev = ev.dropna(subset=keys)

    return ev.merge(tax, on=keys, how="inner")


def public_stations(stations: pd.DataFrame) -> pd.DataFrame:
    """
    Takes a charging station DataFrame and returns only
    operational public electric charging stations in Washington.
    """
    washington = stations["State"] == "WA"
    electric = stations["Fuel Type Code"] == "ELEC"
    operational = stations["Status Code"] == "E"

    public = stations["Groups With Access Code"].str.startswith(
        "Public", na=False
    )

    return stations[
        washington & electric & operational & public
    ].copy()


def load_counties() -> gpd.GeoDataFrame:
    """
    Returns a GeoDataFrame containing Washington county
    boundaries from the WSDOT geographic dataset.
    """
    url = (
        "https://data.wsdot.wa.gov/arcgis/rest/services/"
        "Shared/CountyBoundaries/FeatureServer/0/query"
        "?where=1%3D1&outFields=JURLBL&outSR=4326&f=geojson"
    )

    return gpd.read_file(url)


def assign_counties(stations: pd.DataFrame,
                    counties: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Takes charging station records and county boundaries.
    Returns a GeoDataFrame assigning stations to counties
    based on their geographic coordinates. Unmatched stations
    have missing county values.
    """
    stations_geo = gpd.GeoDataFrame(
        stations,
        geometry=gpd.points_from_xy(
            stations["Longitude"],
            stations["Latitude"]
        ),
        crs="EPSG:4326"
    )

    stations_geo = stations_geo.to_crs(counties.crs)

    stations_by_county = gpd.sjoin(
        stations_geo,
        counties[["JURLBL", "geometry"]],
        how="left",
        predicate="within"
    )

    return stations_by_county.rename(
        columns={"JURLBL": "County"}
    )


def compare_counties(ev: pd.DataFrame,
                     stations: pd.DataFrame) -> pd.DataFrame:
    """
    Takes EV registrations and charging stations with county
    information. Returns registration counts, station counts,
    and EVs per station for each Washington county represented
    in the registration data.

    Counties without stations receive a station count of zero
    and a missing EVs-per-station ratio.
    """
    wa_ev = ev[ev["State"] == "WA"]

    ev_counts = (
        wa_ev.groupby("County")
        .size()
        .reset_index(name="EV Registrations")
    )

    station_counts = (
        stations.groupby("County")
        .size()
        .reset_index(name="Charging Stations")
    )

    comparison = ev_counts.merge(
        station_counts,
        on="County",
        how="left"
    )

    comparison["Charging Stations"] = (
        comparison["Charging Stations"].fillna(0).astype(int)
    )

    comparison["EVs per Station"] = (
        comparison["EV Registrations"] /
        comparison["Charging Stations"].replace(0, float("nan"))
    )

    return comparison
