#8 Aug 2024 - Victoria Hill (vhill@odu.edu)
#This code:
# 1. calculates the area of SAV from the _SAVpresence files, 
# 2. Using the mosaic image it calculates area of AOI that image covers
#You will need
#1. SAV presence file
#2. Shapefile of the site area of interest.


#############import packages#############
import os
import pandas as pd
import numpy as np
from tkinter import filedialog
import rasterio
from rasterio.mask import mask
import geopandas as gpd
import matplotlib.pyplot as plt
import sys
#########################################

if len(sys.argv) > 2:
	topdir=sys.argv[1]
	print("Working directory is:",topdir)
	shapefileAOI=sys.argv[2]
	print("AOI is:",shapefileAOI)
else:
	topdir=filedialog.askdirectory(title='Select working directory')
#######Select working directory##################################
#topdir  = filedialog.askdirectory(title='Select working directory')
print('Your working directory is: '+topdir)################
##############################################################
year= os.path.basename(os.path.normpath(topdir))
#year=folder #folder.partition("_harmonized")[0]

#######Select AOI shapefile##################################
#shapefileAOI = filedialog.askopenfilename(title='Select first shapefile', filetypes=[("Shapefiles", "*.shp")])
shapefile = gpd.read_file(shapefileAOI)
shapefile_area_km2 = shapefile["Shape_Area"].sum() / 1e6  # Assuming m²
#############Folder containing binary SAV_presence files###########################
# Set input folders
path_mosaic = os.path.join(topdir, "2_Mosaic")

path_presence = os.path.join(topdir, "5b_SAV_presence_NonLinearSVM")


#######Set empty arrays################################################################
images=[]
#########Search in folder for images################################################
#full directory and file name for all files
for root, dirs, files in os.walk(path_presence):
    for name in files:
        if name.endswith(('.tif')):
            images.append(os.path.abspath(os.path.join(root,name)))

file_count=len(images)
if not images:
    print('I cant find any files')
    print('Please check you chose the right working directory')
    exit()

    print('I found '+str(len(images))+' files to process')
    print('Starting - processing:')
    print('***************************')


# -------- Processing Loop --------
results = []

for count, image_path in enumerate(images, start=1):
    rastername = os.path.basename(image_path).split(".")[0].partition("_SAVpresence")[0]
    image_day = rastername[0:8]
    print(f"Running {count} of {len(images)}: {rastername}")

    #Get the mosaic name - needed for true calculation of AOI coverage
    mosaic_path = os.path.join(path_mosaic, f"{rastername}_mosaic.tif")

    with rasterio.open(image_path) as src:
        # Load raster image - SAV presence
        data=src.read(1)
        #Get area of a pixel
        pixel_area_m2 = abs(src.res[0] * src.res[1])  # Assumes square pixels
        #Get number of pixels where value is equal to 1 (is SAV)
        count = np.sum(data == 1)
        #Calculate area of the SAV pixels
        area = (count * pixel_area_m2) / 1e6  # km²
        print(f"  SAV Area: {area:.3f} km² ")

        with rasterio.open(mosaic_path) as src2:
        # Get geometry of shapefile
            # Reproject shapefile to raster CRS
            shapefile_proj = shapefile.to_crs(src.crs)
            shapes = [feature["geometry"] for feature in shapefile_proj.__geo_interface__["features"]]

    # Mask the raster using shapefile geometry
            try:
                out_image, out_transform = mask(src2, shapes, crop=True)
                masked_data = out_image[0]
                
                # Count valid pixels (i.e., not nodata)
                valid_mask = masked_data != src2.nodata
                covered_pixel_count = np.sum(valid_mask)

                covered_area_km2 = (covered_pixel_count * pixel_area_m2) / 1e6  # in km²
            except ValueError:
                covered_area_km2 = 0.0

        # Calculate percentage of AOI covered by image
            percent_covered = (shapefile_area_km2 and (covered_area_km2 / shapefile_area_km2 * 100)) or 0.0

            print(f"  SAV area: {area:.3f} km² | AOI Covered: {covered_area_km2:.3f} km² | Percent AOI: {percent_covered:.2f}%")


        results.append({
            'date': image_day,
            'image': rastername,
            'Area': area,
            'AOI_Covered_km2': covered_area_km2,
            'AOI_Percent_Covered': percent_covered
        })

# -------- Save CSV --------
df = pd.DataFrame(results)
df['date'] = pd.to_datetime(df['date'], format='%Y%m%d')
df = df.sort_values('date').reset_index(drop=True)

csv_output = os.path.join(topdir, f"{year}_area_NonlinearSVM.csv")
df.to_csv(csv_output, index=False)
print(f"Saved CSV: {csv_output}")

# -------- Plot --------
plt.figure(figsize=(10, 5))

# Use conditional color: red if <60% AOI coverage, blue otherwise
colors = ['red' if p < 60 else 'blue' for p in df['AOI_Percent_Covered']]

# Plot each point individually with corresponding color
plt.scatter(df['date'], df['Area'], c=colors, label='SAV Area', zorder=2)
plt.plot(df['date'], df['Area'], color='gray', linestyle='--', alpha=0.6, zorder=1)  # optional line between points

# Labels and formatting
plt.title('Seagrass Area')
plt.xlabel('Date')
plt.ylabel('Area (km²)')
plt.grid(True)
plt.tight_layout()

# Add custom legend
import matplotlib.patches as mpatches
legend_handles = [
    mpatches.Patch(color='blue', label='≥ 60% AOI Covered'),
    mpatches.Patch(color='red', label='< 60% AOI Covered')
]
plt.legend(handles=legend_handles)

# Save plot
plot_path = os.path.join(topdir, f"{year}_area_NonlinearSVM.png")
plt.savefig(plot_path)
plt.close()
print(f"Saved plot: {plot_path}")
