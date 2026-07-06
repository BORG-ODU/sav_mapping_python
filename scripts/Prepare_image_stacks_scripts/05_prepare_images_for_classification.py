# Written by Victoria Hill (vhill@odu.edu), adapted for in-memory processing
# This script processes Planet mosaics, composites them with DEM and shoreline data,
# and generates normalized indices and bands — all in memory.

import os
import numpy as np
import sys
import rasterio
from rasterio.io import MemoryFile
from rasterio.warp import calculate_default_transform, reproject, Resampling
from tkinter import filedialog
import matplotlib.pyplot as plt

# -------------------------- Helper Functions --------------------------

def reproject_raster_in_memory(src_path, ref_raster_path):
    """Reprojects a raster to match the spatial extent and projection of a reference raster."""
    with rasterio.open(ref_raster_path) as ref:
        ref_meta = ref.meta.copy()
        ref_transform = ref.transform
        ref_crs = ref.crs
        ref_shape = ref.shape

    with rasterio.open(src_path) as src:
        transform, width, height = calculate_default_transform(
            src.crs, ref_crs, ref_shape[1], ref_shape[0], *src.bounds
        )
        kwargs = src.meta.copy()
        kwargs.update({
            'crs': ref_crs,
            'transform': ref_transform,
            'width': ref_shape[1],
            'height': ref_shape[0],
        })

        memfile = MemoryFile()
        with memfile.open(**kwargs) as mem_dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(mem_dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=ref_transform,
                    dst_crs=ref_crs,
                    resampling=Resampling.nearest,
                )
        return memfile

def normalize_band_logpercentile(band, mask, p_low=1, p_high=99):
    """Apply log transform and normalize to [0, 1] using percentile scaling."""
    band = np.abs(band)
    band[mask] = 1e-10  # replace invalids with tiny positive
    log_band = np.log(band)
    masked_log = np.ma.masked_array(log_band, mask)

    p1 = np.nanpercentile(masked_log.compressed(), p_low)
    p99 = np.nanpercentile(masked_log.compressed(), p_high)

    norm_band = (log_band - p1) / (p99 - p1)
    norm_band = np.clip(norm_band, 0.001, 1)
    norm_band[mask] = np.nan

    return norm_band

# -------------------------- Main Script --------------------------

# Ask user to select working directory and input rasters
if len(sys.argv) > 2:
    topdir=sys.argv[1]
    path_DEM=sys.argv[2]
    path_shoreline=sys.argv[3]
    depthcut=sys.argv[4]
else:
    topdir = filedialog.askdirectory(title="Select working directory")
    # Ask for DEM and shoreline mask
    path_DEM = filedialog.askopenfilename(title="Select DEM", filetypes=[("tif", "*.tif")])
    path_shoreline = filedialog.askopenfilename(title="Select Land and shoreline raster", filetypes=[("tif", "*.tif")])
    depthcut=int(input("Enter depth cutt off, requires negative number :"))

print("Your working directory is:", topdir)
print("Your DEM is:", path_DEM)
print("Your landmask is:" , path_shoreline)
print("Your depth cut off is:", depthcut)

# Set input and output folders
path_mosaic = os.path.join(topdir, "2_Mosaic")
path_norm = os.path.join(topdir, "4_Normalized_percentile1_99")
os.makedirs(path_norm, exist_ok=True)

# Ask for DEM and shoreline mask
#path_DEM = filedialog.askopenfilename(title="Select DEM", filetypes=[("tif", "*.tif")])
#path_shoreline = filedialog.askopenfilename(title="Select Land and shoreline raster", filetypes=[("tif", "*.tif")])

# Gather mosaic images
input_files = [
    os.path.join(root, file)
    for root, _, files in os.walk(path_mosaic)
    for file in files
    if file.endswith("mosaic.tif")
]

if not input_files:
    print("No mosaic files found.")
    exit()

# Process each mosaic
for count, image_path in enumerate(input_files, start=1):
    rastername = os.path.basename(image_path).split(".")[0].partition("_mosaic")[0]
    norm_out_path = os.path.join(path_norm, f"{rastername}_normalized.tif")

    if os.path.isfile(norm_out_path):
        print(f"Skipping {rastername} (already processed)")
        continue

    print(f"Processing {rastername} ({count} of {len(input_files)})")

    # Reproject DEM and shoreline to match mosaic
    aligned_dem = reproject_raster_in_memory(path_DEM, image_path)
    aligned_shore = reproject_raster_in_memory(path_shoreline, image_path)

    # Read all bands from mosaic and aligned rasters
    with rasterio.open(image_path) as src, aligned_dem.open() as dem, aligned_shore.open() as shore:
        bands = [src.read(i).astype(float) for i in range(1, src.count + 1)]
        bands.append(dem.read(1))        # DEM = band 9
        bands.append(shore.read(1))      # Shoreline = band 10
        composite = np.stack(bands)      # Shape: (10, rows, cols)

        # Get NoData value from Band 1 metadata
        with rasterio.open(image_path) as src:
            nodata_val = src.nodata if src.nodata is not None else 0  # Fallback to 0 if undefined

        print(f"Band 1 NoData value: {nodata_val}")

        # Create mask where Band 1 is NoData
        band1_mask = (composite[0] == nodata_val) | np.isnan(composite[0])

        # Apply that mask to DEM and Shoreline bands only
        for i in range(composite.shape[0]):
            composite[i][band1_mask] = np.nan
        #composite[8][band1_mask] = np.nan  # DEM
        #composite[9][band1_mask] = np.nan  # Shoreline

        meta = src.meta.copy()
        meta.update(dtype='float32', count=11)  # Add 2 extra bands (OSW + NDWI)

    # Split out important bands
    Green = composite[3]
    NIR = composite[7]
    Rededge = composite[6]
    DEMband = composite[8]
    Shoreline = composite[9]

    # Create masks
    #convert depthcut str to int
    depthcut=float(depthcut)
    print(type(depthcut))
    mask_deep = (DEMband < depthcut)


    mask_land = (Shoreline == 2)| (DEMband > 0)


    # ---------- OSW Index ----------
    OSW = (100 * (NIR - Rededge) - 10 * (NIR - Green))
    OSW[mask_deep|mask_land] = np.nan
    #Get min value
    OSW_min = np.nanmin(OSW)
    print(OSW_min)
    #Convert OSW_min to aboslute number otherwise -ve OSW become large -ve values
    OSW_min=np.abs(OSW_min)
    print(OSW_min)

    #Add min value to entire array - so that there are no neg values for log transform
    OSW=OSW+OSW_min
    print(np.nanmin(OSW))
    #OSW[OSW > 0] = np.nan  # Remove land and turbid
    mask_osw = np.isnan(OSW) | (OSW == 0)
    norm_OSW = normalize_band_logpercentile(OSW, mask_osw)

    # ---------- NDWI Index ----------
    NDWI = ((Green - NIR) / (Green + NIR)) * 100
    #NDWI[NDWI < 1] = np.nan
    NDWI[mask_deep|mask_land] = np.nan
    ## #Get min value
    NDWI_min = np.nanmin(NDWI)
    print(NDWI_min)
    #Convert NDWI_min to aboslute number otherwise -ve OSW become large -ve values
    NDWI_min=np.abs(NDWI_min)
    print(NDWI_min)
##  Add min value to entire array - so that there are no neg values for log transform
    NDWI=NDWI+NDWI_min
    mask_ndwi = np.isnan(NDWI) | (NDWI == 0)
    norm_NDWI = normalize_band_logpercentile(NDWI, mask_ndwi)

    # ---------- Normalize Each Band ----------
    norm_bands = []
    combined_mask = mask_deep | mask_land

    for i in range(9):  # first 9 bands (excluding shoreline)
        band = composite[i]
        mask = np.isnan(band) | combined_mask | (band == 0)
        norm_band = normalize_band_logpercentile(band, mask)
        norm_bands.append(norm_band)

    # Append OSW and NDWI
    norm_bands.append(norm_OSW)
    norm_bands.append(norm_NDWI)

    # Write output
    with rasterio.open(norm_out_path, 'w', **meta) as dst:
        for i, band in enumerate(norm_bands, start=1):
            dst.write(band.astype(rasterio.float32), i)

    print(f"Saved: {norm_out_path}")

print("All mosaics processed and normalized.")
