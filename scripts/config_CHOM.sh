
# ----------------------------------------------------
# Config for CHOM1H # ----------------------------------------------------
#This is Choptank, in Maryland
#To run preclassifcation_v2.slurm config_CHOM.sh

SITE_NAME="CHOM1"
YEAR="2025"

MAINDIR=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline

DATADIR=$MAINDIR/$SITE_NAME/$YEAR

DEMFILE=$MAINDIR/$SITE_NAME/DEM/CHOM_DEM_MLLW.tif  #MLLW is too shallow 

SHORELINEFILE=$MAINDIR/$SITE_NAME/DEM/CHOM_Landmask.tif #masked out Corsia and upper reaches of other creeks

DEPTHCUT=-2

AOIFILE=/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Geojson_files/shapefiles/FeaturesToJSON_CHOMH1.shp  #clipped from inital VIMS section 

TIDEFILE=$DATADIR/tidalmetadata.csv

TIDELOC='8571892	' #enter NOAA tidal station used for LAI model Cambridge, station is inside CHOM	prediction only

NAV2MLLW='' #conversion from NAV88 vertical to MLLW tidal datum MLLW is shallower than NAV88 MLLW = NAV + offset

#This is used in the 02_generate_mapped_products to produce seasonal maps of presence and LAI
CALENDAR_SEASONS="Winter:1,2,3,12;Spring:4,5;Summer:6,7,8,9;Autumn:10,11"
GROWING_SEASONS="Nongrowing:1,2,3,9,10,11,12;Growing:4,5,6,7,8"
ZANICHELLI_SEASON="Zanichelli:4,5"
SEASON_ORDER="Spring,Summer,Autumn,Winter,Growing,Nongrowing,Zanichelli,Annual"
