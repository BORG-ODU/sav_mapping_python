
# ----------------------------------------------------
# Config for SEVMH # ----------------------------------------------------
#This is SEVERN River mesohaline section

SITE_NAME="SEVMH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/SEVMH_DEM_MLLW.tif 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/SEVMH_NAV88_landmask.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_SEVMH_clip.shp 

TIDEFILE=$DATADIR/tidalmetadata.csv
