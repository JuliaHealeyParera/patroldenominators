import geopandas as gpd
from geofile_check import check_shapefile

# Example of file read-in and check (Charlotte files are in data folder for testing purposes): 
char = gpd.read_file('charlotte_files/CMPD_Police_Divisions.shp')
check_shapefile(char, state="North Carolina", city="Charlotte", geometry_col="geometry", district_col="DNAME")