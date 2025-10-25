import geopandas as gpd
import pandas as pd
from pathlib import Path

# Load current shapefile
data_dir = Path("data/currpolicedist_files")
current_policedistricts = gpd.read_file(data_dir / "current_policedistricts.shp")

def append_shp(file_name, city_name, district_var, geometry_var):
    global current_policedistricts  # to modify the loaded GeoDataFrame
    
    # Read and standardize new shapefile
    temp_sf = (
        gpd.read_file(file_name)
        .to_crs(epsg=2264)  # transform CRS
        [[district_var, geometry_var]]  # select relevant columns
        .rename(columns={district_var: "DISTRICT", geometry_var: "geometry"})
    )

    temp_sf["city"] = city_name
    temp_sf = gpd.GeoDataFrame(temp_sf, geometry="geometry", crs=2264)
    
    # Append and save updated shapefile
    updated_policedist = gpd.GeoDataFrame(
        pd.concat([current_policedistricts, temp_sf], ignore_index=True),
        crs=current_policedistricts.crs
    )

    # Write to disk
    updated_policedist.to_file(data_dir / "current_policedistricts.shp")

    # Update the global variable
    current_policedistricts = updated_policedist
