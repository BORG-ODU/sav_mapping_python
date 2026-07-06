
# ----------------------------------------------------
# Config for POCCFMH # ----------------------------------------------------
#This is Crisfield and Poccomoke, in Maryland
#To run preclassifcation_v2.slurm config_POCCFMH.sh

SITE_NAME="POCCFMH"
YEAR="2024"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/POCCFMH_DEM_MLLW.tif  #

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/POCCFMH_NAV88_landmask.tif #

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_POCCFMH_project.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8633777' #enter NOAA tidal station used for LAI model SAXIS Starling Creek, VA	prediction only

NAV2MLLW='' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset
