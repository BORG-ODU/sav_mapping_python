#!/bin/bash
#
#
# Processing steps to occur after classification#

module load container_env
module load python3/2024

# (optional) - list the loaded modules for our diagnosis
module list

###############################
# Load settings from a config file
###############################

# Require config file
if [[ -z "$1" ]]; then
    echo "ERROR: No configuration file specified."
    echo "USAGE: sbatch preclassification.slurm <config_file>"
    exit 1
fi

CONFIG_FILE="$1"

# Confirm it exists
if [[ ! -f "$CONFIG_FILE" ]]; then
    echo "ERROR: Config file '$CONFIG_FILE' not found."
    exit 1
fi

# Load variables: DATADIR, DEMFILE, SHORELINEFILE, DEPTHCUT (and optionally MAINDIR)
# shellcheck disable=SC1090
source "$CONFIG_FILE"

# Basic sanity checks (fail fast if something is missing)
: "${DATADIR:?ERROR: DATADIR is not set in the config file.}"
: "${DEMFILE:?ERROR: DEMFILE is not set in the config file.}"
: "${SHORELINEFILE:?ERROR: SHORELINEFILE is not set in the config file.}"
: "${DEPTHCUT:?ERROR: DEPTHCUT is not set in the config file.}"
: "${AOIFILE:?ERROR: AOIFILE is not set in the config file.}"
: "${TIDEFILE:?ERROR: TIDEFILE is not set in the config file.}"
: "${SEASONS:?ERROR: SEASONS is not set in the config file.}"
: "${GROWING_SEASONS:?ERROR: GROWING_SEASONS is not set in the config file.}"
: "${ZANICHELLI_SEASON:?ERROR: ZANICHELLI_SEASON is not set in the config file.}"
: "${SEASON_ORDER:?ERROR: SEASON_ORDER is not set in the config file.}"


echo "DATADIR       = $DATADIR"
echo "DEMFILE       = $DEMFILE"
echo "SHORELINEFILE = $SHORELINEFILE"
echo "DEPTHCUT      = $DEPTHCUT"
echo "AOIFILE       = $AOIFILE"
echo "TIDEFILE       = $TIDEFILE"

###############################
# Processing script information
###############################
SCRIPTDIR=$HOME/BORG_Chesapeake_Bay/scripts/Postclassification
SCRIPT_AREA=$SCRIPTDIR/01_calculate_SAV_area.py
SCRIPT_FREQUENCY=$SCRIPTDIR/02_generate_mapped_products.py
SCRIPT_LAI=$SCRIPTDIR/03_calculate_LAI.py
SCRIPT_LAI_Seasonal=$SCRIPTDIR/04_generate_LAI_mapped_products.y
SCRIPT_LAI_Mask=$SCRIPTDIR/05_mask_LAI_using_percentpresence.py

crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_AREA" "$DATADIR" "$AOIFILE"

crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_FREQUENCY" "$DATADIR" \
    "$CALENDAR_SEASONS" \
    "$GROWING_SEASONS" \
    "$ZANICHELLI_SEASON" \
    "$SEASON_ORDER"

crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_LAI" "$DATADIR" "$DEMFILE" "$TIDEFILE"
crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_LAI_Seasonal" "$DATADIR"
crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_LAI_Mask" "$DATADIR"
