.3#!/usr/bin/env python3
#
# Batch submission driver for running classification tasks
# for a given directory
#
# This script requires Test_classification_NonLinearSVM_1.py
# to run the actual classification task.

import os
import subprocess
import sys

#import rasterio
#import geopandas as gpd
#from rasterstats import zonal_stats
#import numpy as np
#from tkinter import filedialog #for Python 3
#from shapely.geometry import mapping
#from rasterio.mask import mask
#from sklearn.pipeline import make_pipeline
#from sklearn.svm import SVC
#from sklearn.model_selection import train_test_split
#from sklearn.metrics import classification_report, confusion_matrix

#print('Shapely version:', shapely.__version__)
#print('Shapely location:', inspect.getfile(shapely))
#print('Python exe  :', sys.executable)
#print('PYTHONPATH   :',os.environ.get("PYTHONPATH",""))

# Find out about this very script
# It should reside in the ../scripts/seagrass/Classification_postprocessing
# folder where the SLURM launcher & 1-image classification Python script
# should reside.
MYSELF = sys.argv[0]
MYDIR = os.path.dirname(MYSELF)
CLASSIFY_JOB_ONE = os.path.join(MYDIR, "Classification_NonLinearSVM_1.slurm")
os.environ['SCRIPTDIR'] = MYDIR

# Set paths
#if len(sys.argv) > 1:
#    topdir = sys.argv[1]
#else:
#    topdir = filedialog.askdirectory(title='Select working directory')
#topdir=(r'/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Mesohaline/SEVMH/2025')
#topdir=(r'/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_Polyhaline/SVCPH345/2025')
topdir=(r'/RC/group/BORG_data/New_Projects/EPA_ChesapeakeBay_SAV_mapping/Chesapeake_Bay_Planet_images/Chesapeake_TidalFresh/CB1TF/2025')
#topdir=(r'/RC/group/BORG_data/New_Projects/SaintJoeBay_Planet/2023')
print('Your working directory is: '+topdir)
#######get working directory##################
#topdir = filedialog.askdirectory(title='Select working directory')
#print('Your working directory is: '+topdir)
##############################################
fld_images = '4_Normalized_percentile1_99'
image_path= os.path.abspath(os.path.join(topdir, fld_images))
print('Your working folder is: ' +image_path)
##############################################
fld_ROI = '6_ROIs'
shapefile_path = os.path.abspath(os.path.join(topdir, fld_ROI ))
##############################################
#fld_classified = '5a_Classified_NonLinearSVM'
path_classified = os.path.join(topdir, '5a_Classified_NonLinearSVM')
# Creates the folder, and checks if it is created or not.
os.makedirs(path_classified, exist_ok=True)
##############################################
path_SAVpresence = os.path.join(topdir, '5b_SAV_presence_NonLinearSVM')
# Creates the folder, and checks if it is created or not.
os.makedirs(path_SAVpresence, exist_ok=True)
##############################################
path_imaged = os.path.join(topdir, '5c_pixels_imaged_NonLinearSVM')
# Creates the folder, and checks if it is created or not.
os.makedirs(path_imaged, exist_ok=True)
##############################################
path_freq = os.path.join(topdir,'5d_SAV_frequency_NonLinearSVM')
# Creates the folder, and checks if it is created or not.
os.makedirs(path_freq, exist_ok=True)

# Text to identify image filenames:

filename_ending = '.tif'
print('Searching for filenames ending in : ',filename_ending)

image_files=[]
#full directory and file name for all files
for root, dirs, files in os.walk(image_path):
    for name in files:
        if name.endswith((filename_ending)):
            image_files.append(os.path.abspath(os.path.join(root,name)))

file_count=len(image_files)
if file_count == 0:
    print('I cant find any files, did you give me the right text string to search for?')
    print('Please check you chose the right working directory')
else:
    print('I found '+str(len(image_files))+' files to process')
    print('***************************')


# Submit classification task for each image found
for image in image_files:

    ###GET ROI file name########
    #############################
    filename=(os.path.basename(image).split(".")[0])
    name=filename.partition("_normalized")[0]
    shapefile=name+'.shp'
    shapefile=os.sep.join([shapefile_path, shapefile])
    print(shapefile)
    class_name=name+('_classified.tif')
    class_nameout= os.sep.join([path_classified, class_name])
    #report_name=name+('_classification_report.txt')
    #report_nameout= os.sep.join([path_classified, report_name])
    ##SAV presence filename###
    #SAVpresencename=name+('_SAVpresence.tif')
    #SAVpresencenameout= os.sep.join([path_SAVpresence, SAVpresencename])
    ##Pixels imaged filename###
    #Imagedname=name+('_validpixels.tif')
    #Imagednameout= os.sep.join([path_imaged, Imagedname])

    #Check to see if the classification has already been done.
    print('Trying file:  '+filename+" _standby")

    if os.path.isfile(class_nameout):
        print("Classifed file already exisits - skipping to next file")
    elif os.path.isfile(shapefile):
        print("Shape file found")
        print('Training:  '+name)

        subprocess.run([ "sbatch", CLASSIFY_JOB_ONE, image ],
                       check=True)
