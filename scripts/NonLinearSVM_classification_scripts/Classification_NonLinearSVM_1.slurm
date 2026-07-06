#!/bin/bash
#
#SBATCH -J clf_nonlinear_SVM_1
#SBATCH -o logs/%x.out%j
#
# Single-image classification SLURM job script
# Must have Test_classification_NonLinearSVM_1.py to run this script

module load container_env
module load python3/2024

# (optional) - list the loaded modules for our diagnosis
module list

MYSELF=$0
MYDIR=$(dirname "$MYSELF")  # get the directory of this script
image_input=$1

if [ -z "$image_input" ]; then
   echo "One image file name is required as arg 1" >&2
   exit 1
fi

# Processing script information
#SCRIPTDIR=$MYDIR

if [ -z "$SCRIPTDIR" ]; then
    SCRIPTDIR=$HOME/BORG_Chesapeake_Bay/scripts/NonLinearSVM_classification
    echo "Fallback SCRIPTDIR to $SCRIPTDIR"
fi
SCRIPT_CLASSIFY=$SCRIPTDIR/Classification_NonLinearSVM_1.py

crun.python3 -p ~/envs/NEW_SAV python3 "$SCRIPT_CLASSIFY" "$image_input"


