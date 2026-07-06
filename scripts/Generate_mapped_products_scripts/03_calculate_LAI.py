#7 June 2022 - Victoria Hill (vhill@odu.edu)
#This code calculates leaf area index
#You will need
#1. Orginial file image
#2. Classified file
#3. DEM file (should be in meters, also needs to be the same pixel resolution as your images. Use resampling tool in arcgis to do this.



#############import packages#############
import os
import numpy as np
import pandas as pd
import sys
import rasterio
from rasterio.io import MemoryFile
from rasterio.warp import calculate_default_transform, reproject, Resampling
from tkinter import filedialog
import matplotlib.pyplot as plt
#########################################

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

# -------------------------- Main Script --------------------------

# Ask user to select working directory and input rasters
if len(sys.argv) > 2:
    topdir=sys.argv[1]
    path_DEM=sys.argv[2]
    tidedata=sys.argv[3]
else:
    topdir = filedialog.askdirectory(title="Select working directory")
    path_DEM = filedialog.askopenfilename(title="Select DEM", filetypes=[("tif", "*.tif")])
    tidedata=filedialog.askopenfilename(title='Select csv file with tide information',filetypes =[('csv', '*.csv')])



#######set image and classified images directory##################
path_mosaic = os.path.join(topdir, "2_Mosaic")
path_SAVpresence = os.path.join(topdir, "5b_SAV_presence_NonLinearSVM")

#######MAKE OUTPUT FOLDERS############################################
fld_LAI = '7_LAI'
path_LAI = os.path.join(topdir , fld_LAI)
# Creates the folder, and checks if it is created or not.
os.makedirs(path_LAI, exist_ok=True)
##############################################


######################################################################################
##Get csv with tide state info
######################################################################################
# Read CSV file into a Pandas DataFrame
tide = pd.read_csv(tidedata)
tide_state=tide[['ImageID','tide_level']]

######################################################################################
#######LAI LAI  LAI  LAI  LAI  #################################
######################################################################################
print('*********************************')
print('Starting LAI calculations')
print('*********************************')
#######Set empty arrays################################################################
input_files=[]
#########Search in orginial files folder################################################
#full directory and file name for all files
for root, dirs, files in os.walk(path_mosaic):
    for name in files:
        if name.endswith(('mosaic.tif')):
            input_files.append(os.path.abspath(os.path.join(root,name)))

if not input_files:
    print("No mosaic files found.")
    exit()


##############SET UP EMPTY DATAFRAME##############################################
#result=pd.DataFrame(columns=['rastername','area','carbon'])
summary_stats=[]
#####################################################################################

# Process each mosaic
for count, image_path in enumerate(input_files, start=1):
    rastername = os.path.basename(image_path).split(".")[0].partition("_mosaic")[0]  #need unnormalized Rrs values
    path_LAI_out = os.path.join(path_LAI, f"{rastername}_LAI.tif")
    ##Get name for mosaic filename###
    ##classified filename###
    SAVfile=rastername+'_SAVpresence.tif'
    SAVpresence_file=os.path.join(path_SAVpresence,SAVfile)
    #mosaicfile = os.path.join(path_mosaic, f"{rastername}_mosaic.tif")

    ##Get name for 3 band comp
    #Rb_out = os.path.join(path_LAI, f"{rastername}_Rb.tif")
    #band4_out=os.path.join(path_LAI, f"{rastername}_band4.tif")

    if os.path.isfile(path_LAI_out):
        print(f"Skipping {rastername} (already processed)")
        continue

    print(f"Processing {rastername} ({count} of {len(input_files)})")

    if not os.path.isfile(SAVpresence_file):
        print(f"Skipping {rastername}: SAVpresence file not found at {SAVpresence_file}")
        continue

    # Reproject DEM  to match mosaic
    aligned_dem = reproject_raster_in_memory(path_DEM, image_path)


    aligned_SAV = reproject_raster_in_memory(SAVpresence_file, image_path)


    # Read all bands from mosaic and aligned rasters
    with rasterio.open(image_path) as src, aligned_dem.open() as dem, aligned_SAV.open() as sav:
    # Read only band 5 from the first raster
        band4 = src.read(4) #2 if 4 band, 4 if 8 band

        # Read band 1 from the other two rasters
        dem_band = dem.read(1)
        sav_band = sav.read(1)

        #Use SAVPresence rasters in 5b_SAVpresence as a binary map so 1 = SAV and 0 = not SAV
        #Set all pixels in band3 to nan based on SAVpresence raster
        # Mask band5 where sav_band == 0
        band4_masked = np.where(sav_band == 1, band4, np.nan)

        #composite = np.stack([band4_masked, dem_band, sav_band])     # Do i need to do this?

        # Get NoData value from Band 1 metadata
        #with rasterio.open(image_path) as src:
        #    nodata_val = src.nodata if src.nodata is not None else 0  # Fallback to 0 if undefined


        #meta = src.meta.copy()
        #meta.update(dtype='float32', count=3)  # Add 2 extra bands (OSW + NDWI)
        # Write output
        #with rasterio.open(test_out, 'w', **meta) as dst:
            #dst.write(composite.astype(rasterio.float32))


#convert raw Planet values to rrs
        Rrs=band4_masked*0.0001
        Rrs=Rrs/3.14

#convert MLLW DEM to positive values
        DEM=dem_band*-1  #DEM is negative for depth *-1 converts to postivie number

# #####################################################################################
# #SET PARAMETERS FOR LAI CALCULATION################################################
    #FIND CORRESPONDING TIDAL STATE
    # Use loc
        tide_depth = tide_state.loc[tide_state['ImageID'] == rastername, 'tide_level']
        tide_depth = tide_depth.item()
# ######################################################################################
        canopy_height=0.3  #average length of seagrass leeaves.
        tidal_state=tide_depth #06 August2021 1500 GMT. 1.2ft = 0.4m ;  Tide at Wreck island is approx 20 mins earlier than Wachapreague
        #https://tidesandcurrents.noaa.gov/waterlevels.html?id=8631044&units=standard&bdate=20200221&edate=20200223&timezone=GMT&datum=MLLW&interval=6&action=
        #calculate depth of water from sea surface to top of canopy.
        Zcanopy=((DEM+tidal_state)-canopy_height)
        Zcanopy_corr = np.where(Zcanopy <= 0, 0.1, Zcanopy) #if canopy height becomes negative then set to 0.1 m
# ################set constants for calculation of Klu and Kd - used Hydrolight to get these values
# ########VALUES ARE FROM ST JOE BAY
        klu_a=0.0186
        klu_b=0.0452#

        kd_slope=0.003
        kd_intercept=0.1946
        ################calculate klu = a*depth^b+c#############################################
        Klu=(klu_a*Zcanopy_corr)-klu_b
        ################calculate kd
        Kd=(kd_slope*(Zcanopy_corr))+kd_intercept
################calculate reflectance at top of canopy#############################################
        Rb=((Rrs*np.pi)/0.54)*(np.exp(-Klu*(Zcanopy_corr))/np.exp(-Kd*(Zcanopy_corr)))

        # calculate LAI from Rb
        Rblog = np.log10(Rb)
        LAI = -2.92 * Rblog - 2.11  # m2 m-2

        # -------------------------------
        # Mask invalid LAI values BEFORE saving
        # -------------------------------
        LAI[(LAI <= 0) | np.isnan(LAI)] = np.nan

        # Save LAI raster with masked values
        meta = src.meta.copy()
        meta.update(dtype='float32', count=1, nodata=np.nan)  # set nodata
        with rasterio.open(path_LAI_out, 'w', **meta) as dst:
            dst.write(LAI.astype('float32'), 1)





        ###############ANALYSIS##################################

        mask = LAI < 0  #SET lai LESS THAN 0 TO NAN
        LAI[mask] = np.nan

        pixel_size=3*3 #m2
        #print(pixel_size)

 #####################################################################################
 #CALCULATE BIOMASS###############################################
 ######################################################################################

        print('Seagrass pixel count: '+str(((np.count_nonzero(LAI > 0))*pixel_size)/1000000)+' (km^2)')
        seagrass_area=((np.count_nonzero(LAI > 0))*pixel_size)/1000000

        LAI_pixel=LAI*pixel_size  #m2

        fresh_wt=LAI*500  #500 g m-2 leaf * LAInump m2 leaf m-2 seabed  = g FW m-2
        fresh_wt_pixel=LAI_pixel*500  #g FW per pixel

        dry_wt = fresh_wt*0.2  # g DW m-2
        dry_wt_pixel= fresh_wt_pixel*0.2  #g Dry Wt per pixel

        carbon=dry_wt*0.35  #g C m-2
        carbon_pixel=dry_wt_pixel*0.35  #g C per pixel

        growth= fresh_wt*0.01*365  # g C yr-1
        growth_pixel= fresh_wt_pixel*0.01*365  # g C yr-1

        total_fresh_wt=np.nansum(fresh_wt_pixel)  #g FW
        total_fresh_wt=total_fresh_wt/1000000000 #giga grams

        total_dry_wt=np.nansum(dry_wt_pixel)  #g FW
        total_dry_wt=total_dry_wt/1000000000 #giga grams

        total_carbon_wt=np.nansum(carbon_pixel)  #g FW
        total_carbon_wt=total_carbon_wt/1000000000 #giga grams

        print('total carbon weight:'+ str(total_carbon_wt) +' (giga grams)')
        total_carbon=total_carbon_wt

        carbon_mean=np.nanmean(carbon)
        carbon_stdev=np.nanstd(carbon)

        LAI_mean=np.nanmean(LAI)
        LAI_stdev=np.nanstd(LAI)


        print('LAI mean value:' +str(LAI_mean))
        print('carbon mean value:' +str(carbon_mean))
        print('LAI stdev value:' +str(LAI_stdev))
        print('carbon stdev value:' +str(carbon_stdev))

        summary_stats.append({
        "rastername": rastername,
        "LAI_mean": LAI_mean,
        "LAI_stdev": LAI_stdev,
        "carbon_mean": carbon_mean,
        "carbon_stdev": carbon_stdev,
        "total_carbon_Gg": total_carbon,
        "seagrass_area_km2": seagrass_area
        })  

        #stats_out=rastername+('_stats.txt')
        #stats_outpath= os.sep.join([path_LAI, stats_out])
        #print(outputfilename)
        #np.savetxt(stats_outpath, ["seagrass_area km2: %s total carbon weight Gg: %s" % (seagrass_area,total_carbon)], fmt='%s')
        #print("saved area and total carbon: "+stats_outpath)

        print('**************************')

summary_df = pd.DataFrame(summary_stats)

# Extract first 8 chars before "_", convert to datetime
summary_df["date"] = pd.to_datetime(summary_df["rastername"].str.split("_").str[0], format="%Y%m%d")
# Reorder so 'date' comes first
cols = ['date'] + [c for c in summary_df.columns if c != 'date']
summary_df = summary_df[cols]

csv_out_path = os.path.join(path_LAI, "LAI_summary_stats.csv")
summary_df.to_csv(csv_out_path, index=False)
print(f"Saved summary statistics to: {csv_out_path}")

print("FINISHED LAI - ")


