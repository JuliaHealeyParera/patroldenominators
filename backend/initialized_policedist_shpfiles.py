import geopandas as gpd
import pandas as pd
from pathlib import Path

def initialize_police_districts():
    # Set CRS (EPSG:2264 - NC State Plane)
    target_crs = "EPSG:2264"

    # Charlotte
    charlotte_path = Path("data/charlotte_files/CMPD_Police_Divisions.shp")
    charlotte = (
        gpd.read_file(charlotte_path)
        .to_crs(target_crs)
        .loc[:, ["DNAME", "geometry"]]
        .rename(columns={"DNAME": "DISTRICT"})
    )
    charlotte["city"] = "charlotte"

    # Raleigh
    raleigh_path = Path("data/raleigh_files/Raleigh_Police_Districts.shp")
    raleigh = (
        gpd.read_file(raleigh_path)
        .to_crs(target_crs)
        .drop_duplicates(subset=["DISTRICT"])
        .loc[:, ["DISTRICT", "geometry"]]
    )
    raleigh["city"] = "raleigh"

    # Durham
    durham_path = Path("data/durham_files/Police_Districts.shp")
    durham = (
        gpd.read_file(durham_path)
        .to_crs(target_crs)
        .rename(columns={"DISTNUM": "DISTRICT"})
        .drop_duplicates(subset=["DISTRICT"])
        .loc[:, ["DISTRICT", "geometry"]]
    )
    durham["city"] = "durham"

    # Combine all
    curr_policedist = pd.concat([charlotte, raleigh, durham], ignore_index=True)
    curr_policedist = gpd.GeoDataFrame(curr_policedist, geometry="geometry", crs=target_crs)

    # Save combined shapefile
    output_path = Path("data/currpolicedist_files/current_policedistricts.shp")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    curr_policedist.to_file(output_path)

    print(f"Combined police district shapefile saved to {output_path}")

    return curr_policedist
