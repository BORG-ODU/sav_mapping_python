
# ----------------------------------------------------
# Config for CB15MH # ----------------------------------------------------
#This is CB5MH a mesohaline section

SITE_NAME="CB5MH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/CB5MH_ProjectDEM_meters_MLLW.tif 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/CB5MH_NAV88_polygon_landmask_adjusted_exposedshoreline.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_CB5MH.shp 

TIDEFILE=$DATADIR/tidalmetadata.csv
