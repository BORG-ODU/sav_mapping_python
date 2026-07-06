import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
import os
from tkinter import filedialog
import sys

# Ask user to select working directory and input rasters
if len(sys.argv) > 1:
    topdir=sys.argv[1]
else:
    topdir = filedialog.askdirectory(title="Select working directory")
    

#topdir = filedialog.askdirectory(title="Select working directory")    
# Set input and output folders
path_LAI = os.path.join(topdir, "7b_LAIstats") #folder with mean and median LAI
path_freq = os.path.join(topdir, "5d_SAV_frequency_NonLinearSVM")  #folder with SAV percent
path_output=os.path.join(topdir, "7c_LAImask")  #folder for masked LAI
os.makedirs(path_output, exist_ok=True)

# Gather files from 7b_LAistats
input_files = [
    os.path.join(root, file)
    for root, _, files in os.walk(path_LAI)
    for file in files
    if file.endswith(".tif")
]

# Process each image
for count, image_path in enumerate(input_files, start=1):
    rastername= os.path.basename(image_path).split(".")[0] #will add SAVmasked for final outputname
    seasonname = os.path.basename(image_path).split(".")[0].partition("_LAI")[0] #needed to find matching SAV percent file
    
    SAVinput_path = os.path.join(path_freq, f"{seasonname}_percentSAV.tif") #makes matching SAV percent filename
    print(SAVinput_path) 
    output_path=os.path.join(path_output, f"{rastername}_SAVmasked.tif")

# file paths
#raster_a_path = (r"A:\New_Projects\EPA_ChesapeakeBay_SAV_mapping\Chesapeake_Bay_Planet_images\Chesapeake_Mesohaline\HNGMH\2022\7b_LAIfreq\2022_Summer_LAImean.tif")
#raster_b_path = (r"A:\New_Projects\EPA_ChesapeakeBay_SAV_mapping\Chesapeake_Bay_Planet_images\Chesapeake_Mesohaline\HNGMH\2022\5d_SAV_frequency_NonLinearSVM\2022_Summer_percentSAV.tif")
#output_path   = (r"A:\New_Projects\EPA_ChesapeakeBay_SAV_mapping\Chesapeake_Bay_Planet_images\Chesapeake_Mesohaline\HNGMH\2022\7b_LAIfreq\testmask.tif")

    #open LAI stats image
    with rasterio.open(image_path) as src_a:
        a = src_a.read(1)  # read first band
        profile = src_a.profile  # keep metadata

    # open SAV percent image (the mask raster)
    with rasterio.open(SAVinput_path) as src_b:
        b = src_b.read(1)

    # --- apply condition ---
    # Example: set raster A to NaN where raster B == 1
    # (you can change the condition to suit your case)
    a = a.astype("float32")  # make sure it can hold NaN
    a[b < 50] = np.nan       # mask where raster B < 60

    # update profile to handle float and NaN
    profile.update(dtype=rasterio.float32, nodata=np.nan)

    # write out the modified raster
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(a, 1)

    print("Saved:", output_path)
