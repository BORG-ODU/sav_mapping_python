
# ----------------------------------------------------
# Config for CB1TF # ----------------------------------------------------
#This is a tidal fresh section including Susquehanna flats

SITE_NAME="CB1TF"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_TidalFresh

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/Susquehanna_DEM_NAV88toMLLW.tif 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/CB1TF_NAV88_landmask.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_CB1TF.shp 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC="8574070"
