
# ----------------------------------------------------
# Config for EASMH # ----------------------------------------------------
#This is East Bay, in Maryland
#To run preclassifcation_v2.slurm config_EASMH.sh

SITE_NAME="EASMH"
YEAR="2024"

#IMAGE DIRECTORIES
MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

#DATA FILES

DEMFILE=$MAINDIR/$SITE_NAME/DEM/EASMH_NAV88_meters.tif  #MLLW is too shallow 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/EASMH_landmask_bufferadjusted_exposedshores.tif

DEPTHCUT=-2 #deep water cut off for masking

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_EASMH_adjusted.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

#TIDAL INFO

TIDELOC='8572468' #enter NOAA tidal station used for LAI model EASMH	Claiborne, Eastern Bay, MD [8572468]	prediction only



NAV2MLLW='nan' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset

#OTHER
FREQTHRESHOLD = 50 #frequecy occurance percent threshold for LAI masking code
#
#2021
#2021 Growing April thr Aug
#2021 Growing threshold 40%
#2022
#2023
#2024
#2025
