__all__ = ["check_shapefile"]

def check_shapefile(shp, state, city, geometry_col, district_col):
    # import geopandas lazily so importing this module doesn't fail at import-time
    try:
        import geopandas as gpd
    except Exception as e:
        raise ImportError("geopandas is required to run check_shapefile; please install it in the running environment (e.g. pip install geopandas). Original error: %s" % e)
     
    # shp = geospatial shape object, preloaded (ex. shp = gpd.read_file(shapefile_path))
    # state = state name (string)
    # city = city name (string)
    # geometry_col = name of geometry column (string)
    # district_col = name of district column (string)

    # Ensure we have a GeoDataFrame and handle CRS differences
    if not hasattr(shp, 'crs'):
        raise AssertionError("Input 'shp' does not appear to be a GeoDataFrame with a .crs attribute")
    # If CRS is missing, error out
    if shp.crs is None:
        raise AssertionError("Input GeoDataFrame has no CRS defined")
    # If CRS is not EPSG:4326, attempt to reproject to WGS84 and warn the user
    try:
        crs_str = shp.crs.to_string()
    except Exception:
        crs_str = str(shp.crs)
    if crs_str != "EPSG:4326":
        try:
            shp = shp.to_crs("EPSG:4326")
            print(f"Note: reprojected input GeoDataFrame from {crs_str} to EPSG:4326 for checks")
        except Exception as e:
            raise AssertionError(f"CRS is not WGS84 (EPSG:4326) and automatic reprojection failed: {e}")
        
    assert geometry_col in shp.columns, f"Geometry column '{geometry_col}' not found in shapefile"
    assert district_col in shp.columns, f"District column '{district_col}' not found in shapefile"
    assert shp[geometry_col].notnull().all(), "Some geometries are null"   
    assert shp[geometry_col].geom_type.notnull().all(), f"Column '{geometry_col}' must contain valid geometries"
    assert (shp[district_col].dtype == 'int64') or (shp[district_col].dtype == 'object'), f"District column '{district_col}' must be of type int or string"
    assert shp[district_col].is_unique, f"District identifiers in column '{district_col}' are not unique"
    assert shp[district_col].notnull().all(), f"Some district identifiers in column '{district_col}' are null"
    assert isinstance(state, str), "State name must be a string"
    assert isinstance(city, str), "City name must be a string"

    # Is the spatial data actually in the specified state? (PI: city check)
    master_states = gpd.read_file('data/tl_2025_us_state/tl_2025_us_state.shp')
    state_clean = state.strip().lower()
    master_states['NAME_clean'] = master_states['NAME'].str.strip().str.lower()
    state_boundary = master_states[master_states['NAME_clean'] == state_clean]
    # Check if state exists in master map (maybe unnecessary)
    assert not state_boundary.empty, f"State '{state}' not found in master map"
    # Ensure overlap exists 
    union_geom = shp[geometry_col].unary_union
    state_union = state_boundary.unary_union
    assert union_geom.intersects(state_union), "The union of input geometries does not intersect the specified state boundary"

    print("All checks passed!")