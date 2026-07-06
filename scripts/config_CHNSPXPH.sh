
# ----------------------------------------------------
# Config for CHNSPXPH # ----------------------------------------------------
# This is a polyhaline coastal bay on the MD/VA Eastern Shore

SITE_NAME="CHNSPXPH"
YEAR="2025"

MAINDIR=/RC/Jacob_Gallaher

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/CHNSPXPH_DEM_MLLW.tif 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/CHNSPXPH_Landmask_UPDATED2.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_CHNSPXPH.shp 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8570283' #enter NOAA tidal station used for LAI model CHNSPXPH	Ocean City, MD [8570283]	prediction only

NAV2MLLW='0.34' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset
