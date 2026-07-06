#!/usr/bin/env python3

#Jan 15 2025 - Victoria Hill (vhill@odu.edu)
#This code looks for images taken on the same day from same sensor and mosaics to a new raster
#If there is only 1 tile then the image is copied to the mosaic folder.
#Downloaded image file smust be in a folder named 1_Images

#############import packages#############
import os
import numpy as np
import sys
from tkinter import filedialog
import rasterio
from rasterio.merge import merge
from rasterio.io import MemoryFile
import shutil
#########################################


print('If you have questions email Victoria Hill at vhill@odu.edu')


         
#######################################################################################################
#######SET FOLDERS#####################################################
#######################################################################################################
#######get working directory#############################################################

if len(sys.argv) > 1:
    topdir = sys.argv[1]
else:
    topdir = filedialog.askdirectory(title='Select working directory')

print('Your working directory is: '+topdir)
#########################################################################################
#######set image and classified images directory##################
fld_images = '1_Images'
path_images= os.path.abspath(os.path.join(topdir, fld_images))
print('Your image directory is: '+path_images)
############Folder for mosaic txt lists####################################
##fld_mosaictext = '1b_MosaicTxtFiles'
##path_txtfiles= os.path.abspath(os.path.join(path_images, fld_mosaictext))
### Creates the folder, and checks if it is created or not.
##os.makedirs(path_txtfiles, exist_ok=True)
############Folder for mosaic images####################################
fld_mosaic = '2_Mosaic'
path_mosaic = os.path.abspath(os.path.join(topdir, fld_mosaic))
# Creates the folder, and checks if it is created or not.
os.makedirs(path_mosaic, exist_ok=True)



files = []
arr=[]

#######################################################################################################
#######GET IMAGES####################################################################################
#######################################################################################################

# Gather .tif files
processed = []
for root, dirs, files in os.walk(path_images):
    for name in files:
        if name.endswith(".tif") and "udm2" not in name:
            processed.append(os.path.abspath(os.path.join(root, name)))

#######################################################################################################
#######GET UNIQUE DATES AND SENSOR NAMES###############################################################
#######################################################################################################

#get just the date from the filenames
firstCharList = []
for name in processed:
    name_only=(os.path.basename(name).split(".")[0])
    firstCharList.append(name_only[0:8])
#print(firstCharList)

sensorIDList=[]
for name in processed:
    sensor=name.partition("_3B")[0][-4:]
    sensorIDList.append(sensor)
#print(sensorIDList)
##
#remove duplicates
firstCharList = list( dict.fromkeys(firstCharList) )
sensorIDList = list( dict.fromkeys(sensorIDList) )
#print(firstCharList)
#print(sensorIDList)


# Loop through unique dates and sensor IDs to find matching files
for date in set(firstCharList):  # Use set() to ensure unique values
    for sensor in set(sensorIDList):  # Use set() to ensure unique values
        # Filter files that match the current date and sensor ID
        matching_files = [f for f in processed if date in f and sensor in f]
        
        # If no matching files, skip to the next iteration
        if not matching_files:
            continue

        # Define the output mosaic filename
        new_filename = f"{date}_{sensor}_mosaic.tif"
        new_file_location = os.path.join(path_mosaic, new_filename)
        
        # Skip processing if the mosaic file already exists
        if os.path.isfile(new_file_location):
            print(f"Skipping {new_filename} as it already exists in {fld_mosaic}.")
            continue
        
        if len(matching_files) == 1:
            # If only one file matches, copy it and rename it
            print(f"Only one tile for {date} and {sensor}. Copying and renaming.")
            if not os.path.isfile(new_file_location):
                shutil.copy(matching_files[0], new_file_location)
        else:
            # If multiple files match, mosaic them
            print(f"Mosaicking tiles for {date} and {sensor}.")
            if not os.path.isfile(new_file_location):
                # Open the matching files for mosaicking
                src_files_to_mosaic = [rasterio.open(fp) for fp in matching_files]
                
                # Merge the raster files
                mosaic, out_trans = merge(src_files_to_mosaic)
                
                # Get metadata from the first file
                out_meta = src_files_to_mosaic[0].meta.copy()
                out_meta.update({
                    "driver": "GTiff",
                    "height": mosaic.shape[1],
                    "width": mosaic.shape[2],
                    "transform": out_trans
                })
                
                # Write the mosaic to the output file
                with rasterio.open(new_file_location, "w", **out_meta) as dest:
                    dest.write(mosaic)
                
                # Close the source files
                for src in src_files_to_mosaic:
                    src.close()

