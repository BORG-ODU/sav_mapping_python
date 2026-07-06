
# ----------------------------------------------------
# Config for PIAMH # ----------------------------------------------------
#This is Gywnn Island and Piantank
#To run preclassifcation_v2.slurm config_PIAMH.sh

SITE_NAME="PIAMH"
YEAR="2024"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/PIAMH_DEM_MLLW.tif  #MLLW is too shallow 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/PIAMH_Landmask_adjustedforexposure.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_PIAMHH.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8636735' #enter NOAA tidal station used for LAI model EASMH	Jackson Creek, Deltaville, VA	prediction only

NAV2MLLW='0.34' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset
