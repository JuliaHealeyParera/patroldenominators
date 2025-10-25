import geopandas as gpd
import pandas as pd
import numpy as np
from shapely.geometry import Polygon

def bg_dist_subset(census_gdf, police_gdf):
    # Keep only census geometries that intersect the union of all police districts
    police_union = police_gdf.unary_union
    mask = census_gdf.intersects(police_union)
    subset = census_gdf[mask].copy()

    # Add column for full census block area
    subset["bg_full_area"] = subset.geometry.area

    return subset

def pivot_long_tidy(subset_gdf):
    # Convert wide demographic columns to long
    demo_cols = ["Total", "nHWhite", "nHBlack", "nHAsian", "Hispan"]  # adjust names as needed
    long_df = subset_gdf.melt(
        id_vars=[col for col in subset_gdf.columns if col not in demo_cols],
        value_vars=demo_cols,
        var_name="Group",
        value_name="Count"
    )

    # Add area column
    long_df["area"] = long_df.geometry.area

    return long_df

def bgtbl_to_bgsf(bg_gdf, police_gdf):
    # Spatial intersection between census block groups and police districts
    intersections = gpd.overlay(bg_gdf, police_gdf, how="intersection")

    # Compute intersection areas
    intersections["intersection_area"] = intersections.geometry.area
    intersections["bg_perc_area"] = intersections["intersection_area"] / intersections["bg_full_area"]
    
    # Assume police districts also have total area column (add if missing)
    if "policedist_full_area" not in intersections.columns:
        police_gdf["policedist_full_area"] = police_gdf.geometry.area
        intersections = intersections.merge(
            police_gdf[["DISTRICT", "policedist_full_area"]],
            on="DISTRICT", how="left"
        )

    intersections["police_perc_area"] = intersections["intersection_area"] / intersections["policedist_full_area"]

    # Scale demographic columns by intersection area
    demo_cols = [col for col in intersections.columns if any(x in col for x in ["Total", "nH", "Hispan"])]
    for col in demo_cols:
        intersections[col] = intersections[col] * intersections["bg_perc_area"]

    return intersections

def bgsf_to_poldistsf(bg_sf):
    demo_cols = [col for col in bg_sf.columns if any(x in col for x in ["Total", "nH", "Hispan"])]

    # Aggregate by district
    policedist_sf = (
        bg_sf.groupby("DISTRICT")[demo_cols]
        .sum()
        .reset_index()
    )

    # Compute percentages
    for col in demo_cols:
        if col != "Total":
            policedist_sf[f"{col}_perc"] = policedist_sf[col] / policedist_sf["Total"]

    # Round numeric columns
    for col in policedist_sf.columns:
        if any(x in col for x in ["nH", "Hispan"]):
            policedist_sf[col] = policedist_sf[col].round(3)

    return policedist_sf

def all_bg_overlapping_dist(bg_sf, bg_subset):
    bg_df = pd.DataFrame(bg_sf.drop(columns="geometry"))
    overlap = bg_subset.merge(bg_df, on="GEOID", how="right")
    return overlap

# Important to Note:
# The coordinate reference systems (CRS) of the input GeoDataFrames 
# must match for spatial operations to work correctly. Like so:
# census_gdf = census_gdf.to_crs(police_gdf.crs)