
# ----------------------------------------------------
# Config for EASMH # ----------------------------------------------------
#This is East Bay, in Maryland
#To run preclassifcation_v2.slurm config_EASMH.sh

SITE_NAME="LCHMH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/LCHMH_DEM_MLLW.tif  # 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/LCHMH_Landmask.tif #

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_LCHMH.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8571881' #enter NOAA tidal station used for LAI model Cherry Island, station is inside LCHMH prediction only

NAV2MLLW='' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset
