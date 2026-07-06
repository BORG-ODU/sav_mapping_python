
# ----------------------------------------------------
# Config for CHSMHH # ----------------------------------------------------
#This is Chester River, in Maryland
#To run preclassifcation_v2.slurm config_CHSMHH.sh

SITE_NAME="CHSMH"
YEAR="2024"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/CHSMH_NAV88_meters.tif  #MLLW is too shallow 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/CHSMH_NAV88_landmask_03202025.tif #masked out Corsia and upper reaches of other creeks

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_CHSMH.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8572955' #enter NOAA tidal station used for LAI model CHSMH Love Point Pier at enternce to Chester River 8572955 verified tide levelsy

NAV2MLLW='' #check conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset
