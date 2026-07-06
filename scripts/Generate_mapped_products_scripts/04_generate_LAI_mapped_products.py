

# ------------------ CONFIG FUNCTIONS ------------------
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.merge import merge
from rasterio.mask import mask
from rasterio.enums import Resampling
from rasterio.warp import reproject, calculate_default_transform, Resampling
from rasterio.transform import from_bounds
from rasterio.coords import BoundingBox
import os
from tkinter import filedialog
import sys

def get_union_bounds_crs(resolution, raster_paths):
    """Determine union bounds and CRS of all rasters."""
    crs = None
    union_bounds = None

    for path in raster_paths:
        with rasterio.open(path) as src:
            bounds = src.bounds
            if union_bounds is None:
                union_bounds = bounds
                crs = src.crs
            else:
                union_bounds = BoundingBox(
                    left=min(union_bounds.left, bounds.left),
                    bottom=min(union_bounds.bottom, bounds.bottom),
                    right=max(union_bounds.right, bounds.right),
                    top=max(union_bounds.top, bounds.top)
                )
    width = int((union_bounds.right - union_bounds.left) / resolution)
    height = int((union_bounds.top - union_bounds.bottom) / resolution)
    transform = from_bounds(*union_bounds, width=width, height=height)
    return union_bounds, crs, transform, width, height

NODATA_VALUE = -9999.0  # global choice

def mean_rasters_to_union_extent(raster_paths, output_path):
    """Compute mean of rasters by reprojecting them to a common union extent."""
    if not raster_paths:
        print("No rasters to process.")
        return

    # Get resolution from first raster
    with rasterio.open(raster_paths[0]) as ref:
        res_x, res_y = ref.res
        resolution = res_x  # assuming square pixels
        dtype = 'float32'

    bounds, crs, transform, width, height = get_union_bounds_crs(resolution, raster_paths)
    #nodata_val = -np.nan  # explicit nodata

    profile = {
        'driver': 'GTiff',
        'height': height,
        'width': width,
        'count': 1,
        'dtype': dtype,
        'crs': crs,
        'transform': transform,
        'nodata': NODATA_VALUE
                }

    sum_array = np.zeros((height, width), dtype=dtype)
    count_array = np.zeros((height, width), dtype=dtype)

    for path in raster_paths:
        with rasterio.open(path) as src:
            data = src.read(1).astype(dtype)
            data[data == src.nodata] = np.nan
            warped = np.full((height, width), np.nan, dtype=dtype)

            reproject(
                source=data,
                destination=warped,
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs=crs,
                resampling=Resampling.nearest
            )

            mask_valid = ~np.isnan(warped)
            sum_array[mask_valid] += warped[mask_valid]
            count_array[mask_valid] += 1

    with np.errstate(invalid="ignore", divide="ignore"):
        mean_array = np.where(count_array > 0, sum_array / count_array, np.nan)

    # Replace NaN with nodata_val
    mean_array_filled = np.where(np.isnan(mean_array), NODATA_VALUE, mean_array)

    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(mean_array, 1)

    print(f"✅ Mean raster saved to {output_path}")

def median_rasters_to_union_extent(raster_paths, output_path):
    """Compute median of rasters by reprojecting them to a common union extent."""
    if not raster_paths:
        print("No rasters to process.")
        return

    # Get resolution from first raster
    with rasterio.open(raster_paths[0]) as ref:
        res_x, res_y = ref.res
        resolution = res_x
        dtype = 'float32'

    bounds, crs, transform, width, height = get_union_bounds_crs(resolution, raster_paths)
    #nodata_val = np.nan  # explicit nodata

    profile = {
        'driver': 'GTiff',
        'height': height,
        'width': width,
        'count': 1,
        'dtype': dtype,
        'crs': crs,
        'transform': transform,
        'nodata': NODATA_VALUE
    }

    # Collect all rasters into a list
    stack = []
    for path in raster_paths:
        with rasterio.open(path) as src:
            data = src.read(1).astype(dtype)
            data[data == src.nodata] = np.nan
            warped = np.full((height, width), np.nan, dtype=dtype)

            reproject(
                source=data,
                destination=warped,
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs=crs,
                resampling=Resampling.nearest
            )
            stack.append(warped)

    # Stack and compute median
    stack_array = np.stack(stack, axis=0)  # shape: (n, height, width)
    median_array = np.nanmedian(stack_array, axis=0)

    # Replace NaN with nodata value
    median_array_filled = np.where(np.isnan(median_array), NODATA_VALUE, median_array)

    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(median_array, 1)

    print(f"✅ Median raster saved to {output_path}")


def group_rasters(folder, suffix, month_map):
    """Return {label: [paths …]} where *label* comes from month_map."""
    rows = []
    for root, _, files in os.walk(folder):
        for f in files:
            if not f.endswith(suffix):
                continue
            dt = pd.to_datetime(f[:8], format='%Y%m%d', errors='coerce')
            if pd.isnull(dt):
                continue
            label = month_map.get(dt.month)      # <-- flexible!
            if label:                            # ignore months not in map
                rows.append((label, os.path.join(root, f)))

    if not rows:
        return {}

    df = pd.DataFrame(rows, columns=["label", "path"])
    return {lbl: grp["path"].tolist() for lbl, grp in df.groupby("label")}


def summarize_lai_and_carbon(mean_raster_path, median_raster_path, label):
    """Return summary stats for LAI & Carbon from both mean and median rasters."""

    def process_raster(path):
        with rasterio.open(path) as src:
            lai = src.read(1).astype("float32")
            if src.nodata is not None:
                lai[lai == src.nodata] = np.nan
            lai[lai <= 0] = np.nan  # mask invalid

            fresh_wt = lai * 500
            dry_wt   = fresh_wt * 0.2
            carbon   = dry_wt * 0.35

            pixel_area = abs(src.res[0] * src.res[1])
            carbon_pixel = carbon * pixel_area

            return {
                "LAI_mean":  float(np.nanmean(lai)),
                "LAI_stdev": float(np.nanstd(lai)),
                "C_mean":    float(np.nanmean(carbon)),
                "C_stdev":   float(np.nanstd(carbon)),
                "C_total":   float(np.nansum(carbon_pixel))
            }

    stats_mean   = process_raster(mean_raster_path)
    stats_median = process_raster(median_raster_path)

    return {
        "label": label,
        # from mean raster
        "mean_LAI":  stats_mean["LAI_mean"],
        "stdev_LAI": stats_mean["LAI_stdev"],
        "mean_C":    stats_mean["C_mean"],
        "stdev_C":   stats_mean["C_stdev"],
        "total_C":   stats_mean["C_total"],
        # from median raster
        "median_LAI":  stats_median["LAI_mean"],
        "stdev_LAI_med": stats_median["LAI_stdev"],
        "median_C":    stats_median["C_mean"],
        "stdev_C_med": stats_median["C_stdev"],
        "total_C_med": stats_median["C_total"]
    }



def run_suite(label, LAI_paths, summary_rows):
    if not LAI_paths:
        print(f"🚫  No data for {label}")
        return

    print(f"\nProcessing {label}…")

    lai_mean_out   = os.path.join(path_LAIfreq, f"{path_site}_{label}_LAImean.tif")
    lai_median_out = os.path.join(path_LAIfreq, f"{path_site}_{label}_LAImedian.tif")

    # make mean & median rasters
    mean_rasters_to_union_extent(LAI_paths, lai_mean_out)
    median_rasters_to_union_extent(LAI_paths, lai_median_out)

    # summarize LAI + Carbon (only from mean raster for consistency)
    stats = summarize_lai_and_carbon(lai_mean_out, lai_median_out, label)
    summary_rows.append(stats)


# ------------------ MAIN SCRIPT ------------------

if len(sys.argv) > 1:
    topdir = sys.argv[1]
else:
    topdir = filedialog.askdirectory(title='Select working directory')

#topdir = filedialog.askdirectory(title='Select working directory')
print('Working directory:', topdir)
path_site=os.path.basename(topdir)
fld_LAI = '7_LAI'
path_LAI = os.path.join(topdir, fld_LAI)
fld_LAIfreq='7b_LAIstats'
path_LAIfreq = os.path.join(topdir, fld_LAIfreq)
os.makedirs(path_LAIfreq, exist_ok=True)

seasons = {
    1: 'Winter', 2: 'Winter', 3: 'Winter',
    4: 'Spring', 5: 'Spring',
    6: 'Summer', 7: 'Summer', 8: 'Summer', 9: 'Summer',
    10: 'Autumn', 11: 'Autumn', 12: 'Winter'
}

growingseasons = {
    1: 'Nongrowing',2: 'Nongrowing',3: 'Nongrowing',4: 'Nongrowing',5: 'Growing',
    6: 'Growing',7: 'Growing',8: 'Growing',9: 'Growing', 10: 'Nongrowing', 
    11: 'Nongrowing', 12: 'Nongrowing'
}

# group rasters
LAI_by_season = group_rasters(path_LAI, "_LAI.tif", seasons)
LAI_by_growth = group_rasters(path_LAI, "_LAI.tif", growingseasons)

# collect all stats
summary_rows = []

# 3a. Four seasons
for s in ["Spring", "Summer", "Autumn", "Winter"]:
    run_suite(s, LAI_by_season.get(s, []), summary_rows)

# 3b. Growing & Nongrowing
for g in ["Growing", "Nongrowing"]:
    run_suite(g, LAI_by_growth.get(g, []), summary_rows)

# Annual
annual_LAI_paths = sum(LAI_by_season.values(), [])
run_suite("Annual", annual_LAI_paths, summary_rows)

# --- save combined summary ---
df_summary = pd.DataFrame(summary_rows)
csv_combined = os.path.join(path_LAIfreq, f"{path_site}_LAI_Carbon_summary.csv")
df_summary.to_csv(csv_combined, index=False)
print(f"\n📊 Combined summary saved to {csv_combined}")


