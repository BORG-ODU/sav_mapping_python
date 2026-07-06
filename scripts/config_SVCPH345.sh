
# ----------------------------------------------------
# Config for SVCPH345 # ----------------------------------------------------
#This is SouthBay and SpiderCrab Bay on the Eastern shore
#To run preclassifcation_v2.slurm config_SVCPH345.sh

SITE_NAME="SVCPH345"
YEAR="2025"

#IMAGE DIRECTORIES
MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Polyhaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

#DATA FILES

DEMFILE=$MAINDIR/$SITE_NAME/DEM/SVCPH345_DEM_NAV88_channelsadded.tif  #MLLW is too shallow 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/SVCPH345_2025_landmask.tif

DEPTHCUT=-2 #deep water cut off for masking

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_SVCPH345.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

#TIDAL INFO

TIDELOC='nan' #enter NOAA tidal station used for LAI model 	prediction only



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
