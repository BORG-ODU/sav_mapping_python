
# ----------------------------------------------------
# Config for RAPPMH # ----------------------------------------------------
#This is Rappahannock  River mesohaline section

SITE_NAME="RPPMH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/RPPMH_DEM_MLLW.tif 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/RPPMH_Landmask.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_RPPMH.shp 

TIDEFILE=$DATADIR/tidalmetadata.csv
