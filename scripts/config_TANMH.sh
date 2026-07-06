
# ----------------------------------------------------
# Config for TANMH # ----------------------------------------------------
#This is Taniger, Smith Island and Bloodsworth Island
#To run preclassifcation_v2.slurm config_TANMH.sh

SITE_NAME="TANMH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/TANMH_DEM_MLLW_channelcorrected_2025.tif  #

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/TANMH_NAV88_landmask.tif #

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_TANSMMH.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8633777' #enter NOAA tidal station used for LAI model SAXIS Starling Creek, VA	prediction only

NAV2MLLW='' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset

threshold=50 #threshold for SAV precent is 50% at this location

#include april in growing season.
#2024 max SAV extent is best represented by April, May and June only due to decline is observable SAV in July and after
