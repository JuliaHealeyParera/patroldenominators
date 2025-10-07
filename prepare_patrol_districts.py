import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import re
from pathlib import Path

def prepare_patrol_districts(data_dir="data/patrol_districts/"):
    target_crs = "EPSG:2264"
    base_path = Path(data_dir)

    # 1. Find all GeoJSON files
    geojson_files = list(base_path.rglob("*.geojson"))
    patrol_data = []

    # 2. Loop through files and load them
    for file in geojson_files:
        try:
            gdf = gpd.read_file(file)
            gdf = gdf.to_crs(target_crs)
            
            # Extract city name (like 'charlotte', 'raleigh', etc.)
            match = re.search(r"([a-z]+)(?=\s*patrol districts)", file.name, re.IGNORECASE)
            lea_name = match.group(1).title() if match else "Unknown"
            
            gdf["lea_name"] = lea_name
            gdf["source_file"] = file.name
            
            patrol_data.append(gdf)
        except Exception as e:
            print(f"⚠️ Error reading {file}: {e}")

    # 3. Combine into one GeoDataFrame
    if patrol_data:
        patrol_districts = pd.concat(patrol_data, ignore_index=True)
        patrol_districts = gpd.GeoDataFrame(patrol_districts, geometry="geometry", crs=target_crs)
    else:
        raise ValueError("No GeoJSON files found in data/patrol_districts/")

    # 4. Check counts per city
    print(patrol_districts["lea_name"].value_counts())

    # 5. Plot
    plot_patrol_districts(patrol_districts)

    return patrol_districts


def plot_patrol_districts(patrol_gdf):
    """Creates a faceted plot of patrol districts by city"""
    cities = patrol_gdf["lea_name"].unique()
    n = len(cities)
    fig, axes = plt.subplots(1, n, figsize=(6 * n, 6))
    
    if n == 1:
        axes = [axes]

    for ax, city in zip(axes, cities):
        patrol_gdf[patrol_gdf["lea_name"] == city].plot(ax=ax, color="skyblue", edgecolor="black")
        ax.set_title(city, fontsize=14)
        ax.axis("off")

    plt.tight_layout()
    plt.show()


def get_patrol_plot(patrol_gdf, city_name):
    """Plots only one city's patrol districts."""
    city_data = patrol_gdf[patrol_gdf["lea_name"].str.lower() == city_name.lower()]
    if city_data.empty:
        print(f"No data found for {city_name}")
        return

    ax = city_data.plot(color="lightblue", edgecolor="black", figsize=(6, 6))
    ax.set_title(city_name.title())
    plt.axis("off")
    plt.show()


# if we want to save the combined patrol districts shapefile:
# output_path = Path("data/patrol_districts/combined_patrol_districts.shp")
# patrol_districts.to_file(output_path)
# print(f"Saved combined patrol districts to {output_path}")
