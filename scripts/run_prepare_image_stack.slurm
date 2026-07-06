#!/bin/bash
#
#
#
# Processing steps to occur before classification#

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

echo "DATADIR       = $DATADIR"
echo "DEMFILE       = $DEMFILE"
echo "SHORELINEFILE = $SHORELINEFILE"
echo "DEPTHCUT      = $DEPTHCUT"
echo "TIDELOC       = $TIDELOC"
echo "YEAR          = $YEAR"

###############################
# Processing script information
###############################

SCRIPTDIR=$HOME/BORG_Chesapeake_Bay/scripts/Preclassification
SCRIPT_UNZIP=$SCRIPTDIR/01_unzip_planet_downloads.py
SCRIPT_METADATA=$SCRIPTDIR/02_extract_planet_metadata.py
SCRIPT_TIDEDATA=$SCRIPTDIR/03_retrieve_noaa_tidal_information.py
SCRIPT_MOS=$SCRIPTDIR/04_create_mosaics.py
SCRIPT_NORM=$SCRIPTDIR/05_prepare_images_for_classification.py

crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_UNZIP" "$DATADIR"
crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_METADATA" "$DATADIR"
crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_TIDEDATA" "$DATADIR" "$TIDELOC" "$YEAR" 
crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_MOS" "$DATADIR"
crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_NORM" "$DATADIR" "$DEMFILE" "$SHORELINEFILE" "$DEPTHCUT"

