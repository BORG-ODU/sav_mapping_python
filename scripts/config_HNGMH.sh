
# ----------------------------------------------------
# Config for HNGMH # ----------------------------------------------------
#This is a Honga River

SITE_NAME="HNGMH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/HNGMH_DEM_MLLW.tif 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/HNGMH_NAV88_landmask_outsidemasked.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_HNGMH.shp 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='' #enter NOAA tidal station used for LAI model Cambridge, station is inside CHOM	prediction only

NAV2MLLW='' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset
