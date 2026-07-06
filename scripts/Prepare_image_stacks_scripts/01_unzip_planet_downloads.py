# -*- coding: utf-8 -*-
"""
Created on Thu Dec  2 12:03:27 2021

@author: broyl
"""
######
#Searches for zipped foldes, unzips them
####

# -*- coding: utf-8 -*-
"""
Updated script to search for zipped folders and extract all files into 'unzipped' without subfolders.
"""

from tkinter import filedialog
import zipfile
import os
import shutil
import sys

#######get working directory#############################################################

if len(sys.argv) > 1:
    topdir = sys.argv[1]
else:
    topdir = filedialog.askdirectory(title='Select working directory')
    
print(f'Your working directory is: {topdir}')

# Define folder paths
fld_zip = '0_Zipped'
fld_unzip = '1_Images'

path_zip = os.path.abspath(os.path.join(topdir, fld_zip))
path_unzip = os.path.abspath(os.path.join(topdir, fld_unzip))

os.makedirs(path_unzip, exist_ok=True)

if not os.path.exists(path_zip):
    print(f"Folder '{fld_zip}' not found in {topdir}.")
    exit()

# List of files already in the destination folder
existing_files = set(os.listdir(path_unzip))

# Process each zip file
for file in os.listdir(path_zip):
    file_path = os.path.join(path_zip, file)

    if zipfile.is_zipfile(file_path):
        print(f"Checking: {file}")

        try:
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                to_extract = []
                for member in zip_ref.namelist():
                    # Skip directories
                    if member.endswith('/'):
                        continue

                    filename = os.path.basename(member)
                    if not filename or filename in existing_files:
                        continue  # Skip if file already exists

                    to_extract.append((member, filename))

                if not to_extract:
                    print(f"All files from {file} already exist. Skipping.")
                    continue

                print(f"Extracting {len(to_extract)} file(s) from {file}...")

                for member, filename in to_extract:
                    source = zip_ref.open(member)
                    target_path = os.path.join(path_unzip, filename)

                    with open(target_path, "wb") as target:
                        shutil.copyfileobj(source, target)

                    existing_files.add(filename)  # Add to the set so we don't extract it again

                print(f"Extracted {file} to {path_unzip}")

        except Exception as e:
            print(f"Error extracting {file}: {e}")

    else:
        print(f"Skipping non-zip file: {file}")

print("All zip files processed.")