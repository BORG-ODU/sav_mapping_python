
# ----------------------------------------------------
# Config for EASMH # ----------------------------------------------------
#This is Gunpowder River, in Maryland
#To run preclassifcation_v2.slurm config_GUNMIDOH.sh

SITE_NAME="GUNMIDOH"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Oligohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/GUNMIDOH_NAV88_meters.tif  #MLLW is too shallow 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/GUNMIDOH_NAV88_landmask2_updated_10_28_2025.tif

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_CHOM1.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8574459' #POND POINT (ABERDEEN P.G.), BUSH RIVER, MD, location is next river over from GUNMIDOH	8574459	prediction only

NAV2MLLW='' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset, did not convert for GUNMIDOH use NAV88 for depth