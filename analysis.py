"""Analysis of electric vehicle adoption in Washington State."""

import os
import pandas as pd
import matplotlib.pyplot as plt

from data_processing import (
    load_data,
    clean_models,
    match_models,
    public_stations,
    load_counties,
    assign_counties,
    compare_counties
)


def county_analysis(ev: pd.DataFrame) -> None:
    """
    Takes an EV registration DataFrame and creates graphs
    showing registration counts and vehicle types by county.
    """
    wa_ev = ev[ev["State"] == "WA"]
    top_counties = wa_ev["County"].value_counts().head(10)

    print("Top 10 counties:")
    print(top_counties)

    top_counties.plot(kind="bar", figsize=(10, 6))

    plt.title("Top 10 Counties by EV Registrations")
    plt.xlabel("County")
    plt.ylabel("Number of Registrations")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("county_registrations.png")
    plt.close()

    county_types = pd.crosstab(
        wa_ev["County"],
        wa_ev["Electric Vehicle Type"]
    )

    county_types = county_types.loc[top_counties.index]

    county_types.plot(kind="bar", figsize=(12, 6))

    plt.title("BEV vs PHEV Registrations by County")
    plt.xlabel("County")
    plt.ylabel("Number of Registrations")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("bev_phev_by_county.png")
    plt.close()


def manufacturer_analysis(ev: pd.DataFrame) -> None:
    """
    Takes an EV registration DataFrame and creates graphs
    showing the most common manufacturers and vehicle models.
    """
    top_makes = ev["Make"].value_counts().head(10)

    print("Top 10 manufacturers:")
    print(top_makes)

    top_makes.plot(kind="bar", figsize=(10, 6))

    plt.title("Top 10 EV Manufacturers")
    plt.xlabel("Manufacturer")
    plt.ylabel("Number of Registrations")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("top_ev_manufacturers.png")
    plt.close()

    top_models = (
        ev.groupby(["Make", "Model"])
        .size()
        .sort_values(ascending=False)
        .head(10)
    )

    print("Top 10 EV models:")
    print(top_models)

    top_models.plot(kind="barh", figsize=(10, 6))

    plt.gca().invert_yaxis()
    plt.title("Top 10 Electric Vehicle Models")
    plt.xlabel("Number of Registrations")
    plt.ylabel("Vehicle Model")
    plt.tight_layout()
    plt.savefig("top_ev_models.png")
    plt.close()


def tax_analysis(ev: pd.DataFrame,
                 tax: pd.DataFrame) -> None:
    """
    Takes EV registrations and potential tax listings.
    Compares matching and non-matching registrations
    and saves a bar chart of the results.
    """
    ev_clean, tax_clean = clean_models(ev, tax)

    matches = match_models(ev_clean, tax_clean)

    matched = len(matches)
    unmatched = len(ev_clean) - matched

    print("Total registrations:", len(ev_clean))
    print("Matching registrations:", matched)
    print("Non-matching registrations:", unmatched)

    if len(ev_clean) > 0:
        percentage = matched / len(ev_clean) * 100
        print("Match percentage:", round(percentage, 2))

    plt.figure(figsize=(8, 6))

    plt.bar(
        ["Exact Match", "No Exact Match"],
        [matched, unmatched],
        color=["seagreen", "steelblue"]
    )

    plt.title("EV Registrations and Potential Tax Exemptions")
    plt.ylabel("Number of Registrations")
    plt.tight_layout()
    plt.savefig("tax_exemption_matches.png")
    plt.close()


def charging_analysis(ev: pd.DataFrame,
                      stations: pd.DataFrame) -> None:
    """
    Takes EV registration and charging station DataFrames.
    Analyzes public charging station availability and its
    relationship with EV registrations across counties.
    """
    public = public_stations(stations)

    print("Public operational stations:", len(public))

    top_cities = public["City"].value_counts().head(10)

    print("Top charging station cities:")
    print(top_cities)

    top_cities.plot(kind="bar", figsize=(10, 6))

    plt.title("Top 10 Cities by Public Charging Stations")
    plt.xlabel("City")
    plt.ylabel("Number of Stations")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("top_charging_cities.png")
    plt.close()

    counties = load_counties()
    assigned = assign_counties(public, counties)

    print("Stations assigned to counties:")
    print(assigned["County"].notnull().sum())

    comparison = compare_counties(ev, assigned)

    print("County comparison:")
    print(comparison)

    correlation = comparison["EV Registrations"].corr(
        comparison["Charging Stations"]
    )

    without_king = comparison[
        comparison["County"] != "King"
    ]

    correlation_no_king = without_king["EV Registrations"].corr(
        without_king["Charging Stations"]
    )

    print("Pearson correlation:", round(correlation, 3))
    print("Without King County:", round(correlation_no_king, 3))

    plt.figure(figsize=(10, 6))

    plt.scatter(
        comparison["EV Registrations"],
        comparison["Charging Stations"],
        color="steelblue"
    )

    plt.title("EV Registrations vs Public Charging Stations")
    plt.xlabel("Number of EV Registrations")
    plt.ylabel("Number of Public Charging Stations")
    plt.tight_layout()
    plt.savefig("ev_charging_correlation.png")
    plt.close()

    top_counties = comparison.sort_values(
        "EV Registrations",
        ascending=False
    ).head(10)

    plt.figure(figsize=(10, 6))

    plt.bar(
        top_counties["County"],
        top_counties["EVs per Station"],
        color="steelblue"
    )

    plt.title("EVs per Public Charging Station")
    plt.xlabel("County")
    plt.ylabel("Registered EVs per Station")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("evs_per_station.png")
    plt.close()

    comparison.to_csv("county_comparison.csv", index=False)


def main() -> None:
    """
    Loads the three datasets and runs the four
    electric vehicle research analyses.
    """
    ev_path = "Electric_Vehicle_Population_Data_20261118.csv"
    stations_path = "alt_fuel_stations (Nov 19 2026).csv"

    tax_path = ""

    for filename in os.listdir("."):
        if filename.startswith("WA_Tax_Exemptions"):
            if filename.endswith(".csv"):
                tax_path = filename

    if tax_path == "":
        print("Tax exemption CSV file not found.")
        return

    ev, tax, stations = load_data(
        ev_path, tax_path, stations_path
    )

    print("Total EV records:", len(ev))
    print(ev["Electric Vehicle Type"].value_counts())

    county_analysis(ev)
    manufacturer_analysis(ev)
    tax_analysis(ev, tax)
    charging_analysis(ev, stations)

    print("Analysis completed successfully.")


if __name__ == "__main__":
    main()
