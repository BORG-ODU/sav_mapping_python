# -*- coding: utf-8 -*-
"""
Created on Tue Nov 28 13:31:17 2023

@author: vhill
"""


import os
import sys
from datetime import datetime
from typing import List, Dict, Tuple
import pandas as pd
from bs4 import BeautifulSoup
from noaa_coops import Station


  # -----------------------------
# Helpers
# -----------------------------

def parse_args(argv: List[str]) -> Tuple[str, str, int]:
    """
    Expect: script.py topdir station_id year
    """
    if len(argv) < 4:
        raise SystemExit(
            "Usage: python NOAA_tidalstate_fixed.py <topdir> <station_id> <year>\n"
            "Example: python NOAA_tidalstate_fixed.py /scratch/project/EASMH/2021 8572468 2021"
        )
    topdir = argv[1]
    station_id = str(argv[2])
    year = int(argv[3])
    return topdir, station_id, year


def build_year_dates(year: int) -> Tuple[str, str]:
    """
    Given an integer year, return NOAA CO-OPS begin and end date strings.
    Example: 2024 → ('20240101', '20250101')
    """
    begin_date = f"{year}0101"
    end_date = f"{year}1231"
    return begin_date, end_date


def get_hilo_water_levels(station: Station, begin_date: str, end_date: str) -> Tuple[pd.DataFrame, str]:
    """
    Try to retrieve verified high/low data first.
    If unavailable, fall back to predicted data.
    Returns dataframe and data_type string.
    """
    # --- Try VERIFIED first ---
    try:
        df = station.get_data(
            begin_date=begin_date,
            end_date=end_date,
            product="high_low",
            datum="MLLW",
            units="metric",
            time_zone="gmt",
        )
        if df is not None and not df.empty:
            return df, "verified"
    except Exception as e:
        print(f"Verified data unavailable: {e}")

    # --- Fall back to PREDICTIONS ---
    try:
        df = station.get_data(
            begin_date=begin_date,
            end_date=end_date,
            product="predictions",
            interval="hilo",
            datum="MLLW",
            units="metric",
            time_zone="gmt",
        )
        if df is not None and not df.empty:
            return df, "predicted"
    except Exception as e:
        print(f"Prediction data unavailable: {e}")

    raise RuntimeError("No high/low data available for this station")


def find_metadata_files(dir_images: str, suffixes=("metadata_clip.xml", "metadata.xml")) -> List[str]:
    input_files: List[str] = []
    for root, _, files in os.walk(dir_images):
        for name in files:
            if any(name.endswith(sfx) for sfx in suffixes):
                input_files.append(os.path.abspath(os.path.join(root, name)))
    return input_files


def safe_text(soup: BeautifulSoup, tag: str):
    node = soup.find(tag)
    return None if node is None else node.text


def safe_float(soup: BeautifulSoup, tag: str):
    txt = safe_text(soup, tag)
    if txt is None or txt == "":
        return None
    try:
        return float(txt)
    except Exception:
        return None


# -----------------------------
# Main
# -----------------------------

def main(argv: List[str]) -> int:
    topdir, station_id, year = parse_args(argv)
    print(f"Working directory: {topdir}")
    print(f"NOAA station: {station_id} | Year: {year}")

    # folder where metadata resides
    fld_org = "1_Images"
    dir_images = os.path.abspath(os.path.join(topdir, fld_org))
    if not os.path.isdir(dir_images):
        raise SystemExit(f"Could not find expected images folder: {dir_images}")

    # find metadata files
    input_files = find_metadata_files(dir_images)
    file_count = len(input_files)
    if file_count == 0:
        raise SystemExit(f"No metadata files found under: {dir_images}")

    # Build rows in a list (fast + pandas 2.x compatible)
    rows: List[Dict] = []

    for i, image in enumerate(input_files, start=1):
        print(f"Running loop {i} of {file_count}: {os.path.basename(image)}")

        with open(image, "r") as f:
            data = f.read()
        soup = BeautifulSoup(data, "xml")

        # Required fields
        ID = safe_text(soup, "eop:identifier")
        acq_txt = safe_text(soup, "eop:acquisitionDate")

        if ID is None or acq_txt is None:
            # skip malformed metadata
            continue

        # Robust datetime parsing:
        # - read as UTC if tz info exists; if not, treat as UTC (common for these metadata)
        # - floor to minute (equivalent to replace(second=0))
        acquisition_date = pd.to_datetime(acq_txt, utc=True, errors="coerce")
        if pd.isna(acquisition_date):
            # as a fallback, try python's fromisoformat without forcing utc
            try:
                acquisition_date = pd.to_datetime(datetime.fromisoformat(acq_txt))
            except Exception:
                continue
        acquisition_date = acquisition_date.floor("min")

        # Optional numeric + text fields
        orbit_direction = safe_text(soup, "eop:orbitDirection")
        incidence_angle = safe_float(soup, "eop:incidenceAngle")
        illumination_azimuth_angle = safe_float(soup, "opt:illuminationAzimuthAngle")
        illumination_elevation_angle = safe_float(soup, "opt:illuminationElevationAngle")
        azimuth_angle = safe_float(soup, "ps:azimuthAngle")
        spacecraft_view_angle = safe_float(soup, "ps:spaceCraftViewAngle")

        rows.append(
            dict(
                Filename=ID,
                AcquisitionDate=acquisition_date,
                OrbitDirection=orbit_direction,
                IncidenceAngle=incidence_angle,
                IlluminationAzimuthAngle=illumination_azimuth_angle,
                IlluminationElevationAngle=illumination_elevation_angle,
                AzimuthAngle=azimuth_angle,
                SpacecraftViewAngle=spacecraft_view_angle,
            )
        )

    df = pd.DataFrame.from_records(
        rows,
        columns=[
            "Filename",
            "AcquisitionDate",
            "OrbitDirection",
            "IncidenceAngle",
            "IlluminationAzimuthAngle",
            "IlluminationElevationAngle",
            "AzimuthAngle",
            "SpacecraftViewAngle",
        ],
    )

    if df.empty:
        raise SystemExit("No valid metadata rows were parsed (df is empty).")

    # Make AcquisitionDate tz-naive consistently (NOAA CO-OPS comes back in GMT/UTC)
    # This avoids errors when df timestamps are already naive.
    df["AcquisitionDate"] = pd.to_datetime(df["AcquisitionDate"], utc=True, errors="coerce").dt.tz_convert(None)

    tidal_times = df[["Filename", "AcquisitionDate"]].drop_duplicates(subset=["AcquisitionDate"]).sort_values("AcquisitionDate")

    # NOAA CO-OPS
    begin_date, end_date = build_year_dates(year)
    station = Station(station_id)
    df_water_levels, data_type = get_hilo_water_levels(station, begin_date, end_date)
    print(f"Using {data_type} data")
    print(f"begin_date: {begin_date} | end_date: {end_date}")
    print("df_water_levels columns:", df_water_levels.columns.tolist())
    print(df_water_levels.head())


    # HL series (time index -> level values)
    preferred_cols = ["predicted_wl", "v", "value", "water_level", "wl"]
    wl_col = next((c for c in preferred_cols if c in df_water_levels.columns), None)
    if wl_col is None:
        raise KeyError(f"No water level column found. Columns: {df_water_levels.columns.tolist()}")
    print(f"Using water level column: {wl_col}")
    s_hl = df_water_levels[wl_col].copy()


    s_hl.index = pd.to_datetime(s_hl.index, utc=True, errors="coerce").tz_convert(None)
    s_hl = s_hl[~s_hl.index.duplicated(keep="first")].sort_index()

    # Interpolate ONLY at image times
    img = tidal_times.copy()
    img_idx = pd.DatetimeIndex(img["AcquisitionDate"])
    union_idx = s_hl.index.union(img_idx)
    s_interp = s_hl.reindex(union_idx).interpolate(method="time")

    img["tide_level"] = s_interp.loc[img_idx].to_numpy()

    # Create ImageID
    img["ImageID"] = img["Filename"].str[:8] + "_" + img["Filename"].str[19:23]

    img = img.drop_duplicates(subset=['ImageID'])

    exportfilename = "tidalmetadata.csv"
    exportfilelocation = os.path.join(topdir, exportfilename)
    img.to_csv(exportfilelocation, index=False)
    print(f"Wrote: {exportfilelocation}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
