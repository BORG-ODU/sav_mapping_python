
# ----------------------------------------------------
# Config for MOPH # ----------------------------------------------------
#This is Mobjack Bay, just outside York River
#To run preclassifcation_v2.slurm config_MOBPH.sh

SITE_NAME="GDPQPH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Polyhaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/MOBPH_GDPQPH_WGS84_meters.tif  #

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/MOBPH_GDPQPH_landmask.tif #

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_GDPQPH.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8637689' #enter NOAA tidal station used for LAI model Yorktown USGC center verified water levels avalable

NAV2MLLW='' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset

threshold=60 #threshold for SAV precent is x% at this location

#include april in growing season.
#2024 max SAV extent is best represented by April, May and June only due to decline is observable SAV in July and after
