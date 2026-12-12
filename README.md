# Electric Vehicle Adoption in Washington State

**Author:** Nahal Ahmed  
**Course:** CSE 163  
**Quarter:** Autumn 2026

## Project Overview

This project explores electric vehicle adoption in Washington State
using vehicle registration, potential tax-exemption eligibility,
and public charging station data.

The goal is to understand patterns in electric vehicle adoption
and examine the relationship between vehicle registrations
and public charging infrastructure.

## Research Questions

1. How are electric vehicle registrations distributed across
   Washington counties, and how do BEVs and PHEVs compare?

2. Which electric vehicle manufacturers and models are the
   most common?

3. How do potentially tax-exempt vehicle models compare
   with registered electric vehicles?

4. What is the relationship between electric vehicle
   registrations and public charging station availability
   across Washington counties?

## Datasets

This project uses three CSV datasets:

- Electric Vehicle Population Data
- WA Tax Exemptions - Potential Eligibility by Make/Model
- Alternative Fuel Stations

Washington county boundaries are retrieved from the
Washington State Department of Transportation using GeoPandas.

### Dataset Setup

All three datasets are included in `datasets.zip`.
Extract the ZIP file before running the analysis:

```bash
unzip datasets.zip
```

Keep the extracted CSV files in the same directory
as the Python files.


## Project Files

- `analysis.py`: Runs the research analyses and generates
  visualizations.
- `data_processing.py`: Loads, cleans, filters, and combines
  the datasets.
- `test_analysis.py`: Tests the data processing functions.
- `requirements.txt`: Lists the required Python libraries.
- `README.md`: Provides project documentation.

## Required Libraries

- pandas
- matplotlib
- geopandas
- numpy
- shapely

## Running the Project

Make sure all three CSV datasets are in the same folder
as the Python files.

Install the required libraries if necessary:

```bash
pip install -r requirements.txt
```

Run the analysis from the project directory:

```bash
python analysis.py
```

An internet connection is required to retrieve the
Washington county boundaries.

The program saves visualizations as PNG files and
the county comparison results as a CSV file.

## Running Tests

To run the data processing tests:

```bash
python test_analysis.py
```

The tests check data cleaning, vehicle matching,
station filtering, spatial joins, and county comparisons.

## Coding Style

To check Python coding style:

```bash
flake8 analysis.py data_processing.py test_analysis.py
```

## Limitations

Matching a vehicle to the potential tax-exemption dataset
does not confirm actual eligibility because vehicle prices
and other eligibility requirements are not included.

Charging station counts represent locations rather than
the total number of charging ports.

The relationship between electric vehicle registrations
and charging stations does not establish causation.
