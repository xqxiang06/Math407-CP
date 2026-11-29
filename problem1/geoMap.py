from pathlib import Path

import numpy as np
import geopandas as gpd

from sphereSam import sample_sphere

'''
world = gpd.read_file("data/sne_50m_admin_0_countries.zip")
print(world['CONTINENT'].unique())
print(world.crs)
# Output:
# ['Africa' 'Asia' 'South America' 'Europe' 'Oceania'
# 'North America' 'Seven seas (open ocean)' 'Antarctica']
# EPSG:4326 ~ plain longitude/latitude in degrees
'''

DATA = Path(__file__).parent / "data" / "ne_50m_admin_0_countries.zip"

def to_lat_lon(x, y, z):
    '''
    Convert to map coordinates in degrees:
        latitude = arcsin(z), from −90° to 90°
        longitude = θ − 180°, shifted from [0, 360°) to the map range [−180°, 180°)
    '''
    lat = np.degrees(np.arcsin(z)) # in [-90,90]
        # same as sin(90° − φ)
    lon = np.degrees(np.arctan2(y,x)) # in[-180,80]
    return lat, lon

def load_continent(world, name):
    """
    Merge all countries on one continent into a single shape.
    """
    return world.loc[
        world["CONTINENT"] == name, "geometry"
    ].union_all()
    # merge all countries in Africa together

if __name__ == "__main__":
    # 1. Sample and convert
    rng = np.random.default_rng(407)
    x, y, z = sample_sphere(100_000, rng)
    lat, lon = to_lat_lon(x, y, z)

    print(f"latitude range:  {lat.min():.2f} to {lat.max():.2f}")
    print(f"longitude range: {lon.min():.2f} to {lon.max():.2f}")
    print(f"fraction north of equator:  {np.mean(lat > 0):.4f}")
    '''
    A good test of uniformity: sin 30° = 0.5, so this band is −0.5 < z < 0.5,
    which is half the height range from −1 to 1.
    By the hat-box theorem, that's half the area.
    The naive uniform-latitude sampler would give 60/180 = 1/3 instead.
    '''
    print(f"fraction within 30° of it:  {np.mean(np.abs(lat) < 30):.4f}") #0.5

    # 2. load the map
    world = gpd.read_file(DATA)
    africa = load_continent(world, "Africa")
    antarctica = load_continent(world, "Antarctica")

    print(f"Africa:     {africa.geom_type}, bounds {np.round(africa.bounds, 1)}")
    print(f"Antarctica: {antarctica.geom_type}, bounds {np.round(antarctica.bounds, 1)}")
    