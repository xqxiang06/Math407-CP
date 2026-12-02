from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd
import shapely

R_EARTH = 6371.0 # earth radius in km
SPHERE_AREA = 4 * np.pi * R_EARTH**2

from sphereSam import sample_sphere

DATA = Path(__file__).parent / "data" / "ne_50m_admin_0_countries.zip"
SHELVES = Path(__file__).parent / "data" / "ne_50m_antarctic_ice_shelves_polys.zip"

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

def estimate_area(region, lat, lon):
    """
    Monte Carlo area estimate of a region (km²), 
    its standard error, and the hit mask.
    """
    # Test each point for whether it's inside the polygon, return T/F
    inside = shapely.contains_xy(region, lon, lat)
    # fraction of points that hit
    p_hat = inside.mean()
    # binomial standard error
    se = np.sqrt(p_hat * (1 - p_hat) / len(lat))
        # the estimated area
    return p_hat * SPHERE_AREA, se * SPHERE_AREA, inside

# map plot of the points colored by hit or miss
COLORS = {"Africa": "tab:orange", "Antarctica": "tab:blue"}

def plot_hits(world, lat, lon, masks, n_plot=20_000, filename="hits_map.png"):
    """
    World map of sampled points, colored by which region (if any) they hit.
    """
    lat, lon = lat[:n_plot], lon[:n_plot]
    masks = {name: m[:n_plot] for name, m in masks.items()}

    miss = np.ones(n_plot, dtype=bool)  # start with "every point missed"
    for m in masks.values():
        miss &= ~m                      # remove points that hit this region

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.scatter(lon[miss], lat[miss], s=0.5, color="lightgray", label="miss")
    for name, m in masks.items():
        ax.scatter(lon[m], lat[m], s=0.5, color=COLORS[name], label=name)
    world.boundary.plot(ax=ax, color="black", linewidth=0.3)

    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    ax.set_aspect("equal")
    ax.set_xlabel("longitude (°)")
    ax.set_ylabel("latitude (°)")
    ax.set_title(f"{n_plot:,} sampled points, colored by region hit")
    ax.legend(markerscale=10, loc="lower left")
    fig.savefig(Path(__file__).parent / filename, dpi=200, bbox_inches="tight")
    plt.show()

# Error Analysis: SE = sqrt(p(1-p) / N)
# rel err = sqrt((1-p) / Np)
def convergence_study(regions, Ns, reps, rng):
    """
    For each N, repeat the area estimate `reps` times.
    Returns, per region, the mean and std dev of the estimates at each N.
    """
    results = {name: {"mean": [], "std": []}
               for name in regions}

    for N in Ns:
        estimates = {name: [] for name in regions}
        for _ in range(reps):
            # fresh points each repetition
            lat, lon = to_lat_lon(*sample_sphere(N, rng))
            for name, region in regions.items():
                area, _, _ = estimate_area(region, lat, lon)
                estimates[name].append(area)

        for name in regions:
            results[name]["mean"].append(np.mean(estimates[name]))
            results[name]["std"].append(np.std(estimates[name], ddof=1))
                                        # dividing by n − 1, unbiased
    return results

def plot_convergence(results, Ns, filename="convergence.png"):
    """
    Log-log plot of observed relative error vs N,
    with the theoretical 1/sqrt(N) line.
    """
    Ns = np.array(Ns)
    fig, ax = plt.subplots(figsize=(7,5))

    for name, r in results.items():
        mean, std = np.array(r["mean"]), np.array(r["std"])
        # best estimate of p: the largest N
        p = mean[-1] / SPHERE_AREA
        # rel err
        theory = np.sqrt((1 - p) / (Ns * p))

        ax.loglog(Ns, std / mean, "o", color=COLORS[name], label=f"{name}, observed")
        ax.loglog(Ns, theory, "--", color=COLORS[name], label=f"{name}, theory")

    ax.set_xlabel("number of points N")
    ax.set_ylabel("relative error (std / mean)")
    ax.set_title("Monte Carlo error shrinks like 1/√N")
    ax.legend()
    ax.grid(True, which="both", alpha=0.3)
    fig.savefig(Path(__file__).parent / filename, dpi=200, bbox_inches="tight")
    plt.show()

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
    shelves = gpd.read_file(SHELVES)
    africa = load_continent(world, "Africa")
    antarctica_land = load_continent(world, "Antarctica")
    antarctica = antarctica_land.union(shelves.union_all())

    # 3. point-in-polygon test & area estimate
    reference = {"Africa": 30.3e6, "Antarctica": 14.2e6} # km² (standard)
    regions = {"Africa": africa, "Antarctica": antarctica}

    masks = {}
    for name, region in regions.items():
        # precomputes an index of the shape's edges, speed up
        shapely.prepare(region)
        area, se, masks[name] = estimate_area(region, lat, lon)
        rel_err = (area - reference[name]) / reference[name]
        print(f"{name:<10} {area / 1e6:6.2f} ± {se / 1e6:.2f} million km²   "
              f"reference {reference[name] / 1e6:.0f}   relative error {rel_err:+.1%}")

    # Keep the old version: land-only polygon without the ice shelves
    shapely.prepare(antarctica_land)
    area, se, _ = estimate_area(antarctica_land, lat, lon)
    print(f"(Antarctica, land only: {area / 1e6:.2f} ± {se / 1e6:.2f} million km²)")
    
    # points should look dense near the equator and sparse toward the poles
    plot_hits(world, lat, lon, masks)

    # 5. convergence study, error analysis
    Ns = [1_000, 10_000, 100_000, 1_000_000]
    results = convergence_study(regions, Ns, reps=10, rng=rng)

    print(f"\n{'N':>9}  {'region':<10} {'mean (M km²)':>12} {'rel. error':>10} {'theory':>8}")
    for name, r in results.items():
        p = r["mean"][-1] / SPHERE_AREA
        for N, mean, std in zip(Ns, r["mean"], r["std"]):
            theory = np.sqrt((1 - p) / (N * p))
            print(f"{N:>9,}  {name:<10} {mean / 1e6:>12.2f} {std / mean:>10.2%} {theory:>8.2%}")

    plot_convergence(results, Ns)
