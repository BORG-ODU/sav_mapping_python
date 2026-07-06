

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

def sum_rasters_to_union_extent(raster_paths, output_path):
    """Sum rasters by reprojecting them to a common union extent."""
    if not raster_paths:
        print("No rasters to process.")
        return

    # Get resolution from first raster
    with rasterio.open(raster_paths[0]) as ref:
        res_x, res_y = ref.res
        resolution = res_x  # assuming square pixels
        dtype = 'float32'

    bounds, crs, transform, width, height = get_union_bounds_crs(resolution, raster_paths)
    profile = {
        'driver': 'GTiff',
        'height': height,
        'width': width,
        'count': 1,
        'dtype': dtype,
        'crs': crs,
        'transform': transform
    }

    sum_array = np.zeros((height, width), dtype=dtype)

    for path in raster_paths:
        with rasterio.open(path) as src:
            data = src.read(1).astype(dtype)
            data[data == src.nodata] = 0
            warped = np.zeros((height, width), dtype=dtype)

            reproject(
                source=data,
                destination=warped,
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs=crs,
                resampling=Resampling.nearest
            )

            sum_array += warped

    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(sum_array, 1)

    print(f"✅ Summed raster saved to {output_path}")



def calculate_percent_sav(presence_path, imaged_path, output_path):
    """Calculate (presence / imaged) * 100, avoid division by 0."""
    with rasterio.open(presence_path) as src1, rasterio.open(imaged_path) as src2:
        p = src1.read(1).astype('float32')
        i = src2.read(1).astype('float32')

        with np.errstate(divide='ignore', invalid='ignore'):
            result = np.where(i > 0, (p / i) * 100, 0)

        meta = src1.meta.copy()
        meta.update(dtype='float32')

    with rasterio.open(output_path, 'w', **meta) as dst:
        dst.write(result, 1)
    print(f"Saved %SAV raster to {output_path}")


def reclassify_percent_sav(input_path, output_path):
    """Apply reclass rules to percent SAV raster."""
    with rasterio.open(input_path) as src:
        data = src.read(1).astype('float32')
        meta = src.meta.copy()
        meta.update(dtype='int32')

        rc = np.zeros(data.shape, dtype='int32')
        rc[(data > 20) & (data <= 30)] = 2
        rc[(data > 30) & (data <= 40)] = 3
        rc[(data > 40) & (data <= 50)] = 4
        rc[(data > 50) & (data <= 60)] = 5
        rc[(data > 60) & (data <= 70)] = 6
        rc[(data > 70) & (data <= 80)] = 7
        rc[(data > 80) & (data <= 90)] = 8
        rc[(data > 90) & (data <= 100)] = 9

    with rasterio.open(output_path, 'w', **meta) as dst:
        dst.write(rc, 1)
    print(f"Saved reclassified raster to {output_path}")


def export_histogram_csv(binary_path, csv_path):
    """Extract histogram and area from reclassified raster."""
    with rasterio.open(binary_path) as src:
        r = src.read(1).astype(int)

    r[r < 1] = 0
    flat = r.flatten()

    bins = np.arange(11)  # [0-10]
    hist, _ = np.histogram(flat, bins=bins)
    area_km2 = (hist * 9/1_000_000).astype('float64')

    class_labels = bins[:-1]
    hist_data = np.column_stack((bins[:-1], hist, area_km2))
    np.savetxt(csv_path, hist_data, delimiter=',', fmt=['%d', '%d', '%.6f'],
           header='class,count,area_km2', comments='')

    print(f"Saved histogram to {csv_path}")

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


def run_suite(label, pres_paths, img_paths):
    if not pres_paths or not img_paths:
        print(f"🚫  No data for {label}")
        return

    print(f"\nProcessing {label}…")
    pres_out  = os.path.join(path_freq, f"{path_site}_{label}_SAVpresence.tif")
    img_out   = os.path.join(path_freq, f"{path_site}_{label}_imaged.tif")
    pct_out   = os.path.join(path_freq, f"{path_site}_{label}_percentSAV.tif")
    rc_out    = os.path.join(path_freq, f"{path_site}_{label}_reclass.tif")
    csv_out   = os.path.join(path_freq, f"{path_site}_{label}_output_table.csv")

    sum_rasters_to_union_extent(pres_paths, pres_out)
    sum_rasters_to_union_extent(img_paths,  img_out)
    calculate_percent_sav(pres_out, img_out, pct_out)
    reclassify_percent_sav(pct_out, rc_out)
    export_histogram_csv(rc_out, csv_out)

    # store for later plotting
    for c, n, a in np.genfromtxt(csv_out, delimiter=",", skip_header=1):
        combined_histogram_rows.append(
            {"season": label, "class": int(c), "count": int(n), "area_km2": a}
        )

def parse_month_groups(group_string):
    month_map = {}

    if not group_string:
        return month_map

    for group in group_string.split(";"):
        label, months = group.split(":")
        for month in months.split(","):
            month_map[int(month)] = label

    return month_map

# ------------------ MAIN SCRIPT ------------------

if len(sys.argv) >= 6:
    topdir = sys.argv[1]
    calendarseasons_arg = sys.argv[2]
    growingseasons_arg = sys.argv[3]
    zanichelli_arg = sys.argv[4]
    season_order_arg = sys.argv[5]
else:
    topdir = filedialog.askdirectory(title='Select working directory')
    calendarseasons_arg = "Winter:1,2,3,12;Spring:4,5;Summer:6,7,8,9;Autumn:10,11"
    growingseasons_arg = "Nongrowing:1,2,3,9,10,11,12;Growing:4,5,6,7,8"
    zanichelli_arg = "Zanichelli:4,5"
    season_order_arg = "Spring,Summer,Autumn,Winter,Growing,Nongrowing,Zanichelli,Annual"

#topdir = filedialog.askdirectory(title='Select working directory')
print('Working directory:', topdir)
path_site=os.path.basename(topdir)
fld_SAVpresence = '5b_SAV_presence_NonLinearSVM'
fld_imaged = '5c_pixels_imaged_NonLinearSVM'
fld_freq = '5d_SAV_frequency_NonLinearSVM'

path_SAVpresence = os.path.join(topdir, fld_SAVpresence)
path_imaged = os.path.join(topdir, fld_imaged)
path_freq = os.path.join(topdir, fld_freq)
os.makedirs(path_freq, exist_ok=True)
print(path_SAVpresence)

#Read season definitions from command line arguments or defaults
calendarseasons = parse_month_groups(calendarseasons_arg)
growingseasons = parse_month_groups(growingseasons_arg)
zanichelli_season = parse_month_groups(zanichelli_arg)
season_order = season_order_arg.split(",")

combined_histogram_rows = []

# --- 2a: Four‑season split (unchanged) ---------------------------------
presence_by_season = group_rasters(path_SAVpresence, "_SAVpresence.tif", calendarseasons)
imaged_by_season   = group_rasters(path_imaged,     "_validpixels.tif",  calendarseasons)

# --- 2b: Growing vs. nongrowing ----------------------------------------
presence_by_growth = group_rasters(path_SAVpresence, "_SAVpresence.tif", growingseasons)
imaged_by_growth   = group_rasters(path_imaged,     "_validpixels.tif",  growingseasons)

# --- 2c: Zanichelli Season (April and May only)--------------------------
presence_by_zani = group_rasters(path_SAVpresence, "_SAVpresence.tif", zanichelli_season)
imaged_by_zani   = group_rasters(path_imaged,     "_validpixels.tif",  zanichelli_season)



for s in sorted(set(calendarseasons.values())):
    run_suite(s, presence_by_season.get(s, []), imaged_by_season.get(s, []))

for g in sorted(set(growingseasons.values())):
    run_suite(g, presence_by_growth.get(g, []), imaged_by_growth.get(g, []))

for z in sorted(set(zanichelli_season.values())):
    run_suite(z, presence_by_zani.get(z, []), imaged_by_zani.get(z, []))

print("\n✅ All seasons processed.")

    # ------------------ ANNUAL TOTALS ------------------

print("\n📆 Processing annual totals...")

# Gather all presence and imaged rasters regardless of season
annual_presence_paths = sum(presence_by_season.values(), [])
annual_imaged_paths = sum(imaged_by_season.values(), [])
run_suite("Annual", annual_presence_paths, annual_imaged_paths)

print("✅ Annual summary added.")


# Save combined histogram to one CSV
df_combined = pd.DataFrame(combined_histogram_rows)
combined_csv_path = os.path.join(path_freq, 'combined_histograms.csv')
df_combined.to_csv(combined_csv_path, index=False)
print(f"✅ Combined histogram written to {combined_csv_path}")

# Load combined CSV
df = pd.read_csv(combined_csv_path)

# Filter out class = 0 to 5, so only include 50% and above
df_plot = df[df['class'] >=3]

# Pivot data to have one row per season, columns as class bins
pivot_df = df_plot.pivot_table(index='season', columns='class', values='area_km2', aggfunc='sum').fillna(0)

# Sort seasons chronologically

pivot_df = pivot_df.reindex(season_order)

# Plot stacked bar chart
plt.figure(figsize=(10, 6))
bottom = np.zeros(len(pivot_df))

for cls in sorted(pivot_df.columns):
    plt.bar(pivot_df.index, pivot_df[cls], bottom=bottom, label=f'Class {cls}')
    bottom += pivot_df[cls].values

plt.title('Stacked SAV Area by Season and Class')
plt.xlabel('Season')
plt.ylabel('Area (km²)')
plt.legend(title='Class', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()

# Save and show
plot_path = os.path.join(path_freq, 'sav_area_by_season_stacked.png')
plt.savefig(plot_path)
plt.show()
print(f"✅ Stacked bar plot saved to {plot_path}")
