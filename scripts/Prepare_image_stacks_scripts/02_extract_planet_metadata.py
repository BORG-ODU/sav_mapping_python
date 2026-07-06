# -*- coding: utf-8 -*-
"""
Created on Tue Nov 28 13:31:17 2023

@author: vhill
"""



import numpy as np
import pandas as pd
import os
from bs4 import BeautifulSoup
from datetime import datetime
from tkinter import filedialog #for Python 3
import matplotlib.pyplot as plt
#import noaa_coops as noaa
from pprint import pprint
import sys

# import geojson as json
# import requests
# from requests.auth import HTTPBasicAuth
 
print('Getting metadata')
#######Select working directory#############################################
if len(sys.argv) > 1:
	topdir=sys.argv[1]
else:
	topdir = filedialog.askdirectory(title='Select working directory')
print('Your working directory is: '+topdir)
#######################################################################
print('*********************************')
#######Set and create other working folders###############################
########Folder for orginial images#######################################
fld_org = '1_Images'
dir_images= os.path.abspath(os.path.join(topdir, fld_org))
#print('Your image directory is: '+dir_images)
#print('*********************************')

searchtext=["metadata_clip.xml","metadata.xml"]
#############Search in mosaic folder#######################################################
input_files=[] 
for root, dirs, files in os.walk(dir_images):
    for name in files:
        for text in searchtext:
            if name.endswith(text):
                fullpath=os.path.abspath(os.path.join(root,name))
                input_files.append(fullpath)

file_count=len(input_files)
count=0

# Create an empty Pandas DataFrame to store the data
df = pd.DataFrame(columns=["Filename","AcquisitionDate","OrbitDirection","IncidenceAngle","IlluminationAzimuthAngle","IlluminationElevationAngle", "AzimuthAngle","SpacecraftViewAngle"])

    

#############Starting processing loop - output progress#####################################################
for image in input_files:
    count=count+1
    print('Running loop ' + str(count) + ' of ' + str(file_count))
 
# Reading the data inside the xml
# file to a variable under the name 
# data
    with open(image,"r") as f:
        data = f.read()
        
    soup = BeautifulSoup(data, "xml")



    # Extract numeric value considering uom attribute
    ID = soup.find('eop:identifier').text
    acquisition_date=datetime.fromisoformat(soup.find('eop:acquisitionDate').text)
    orbit_direction=soup.find('eop:orbitDirection').text
    incidence_angle = float(soup.find("eop:incidenceAngle").text)
    illumination_azimuth_angle = float(soup.find("opt:illuminationAzimuthAngle").text)
    illumination_elevation_angle = float(soup.find("opt:illuminationElevationAngle").text)
    azimuth_angle = float(soup.find("ps:azimuthAngle").text)
    spacecraft_view_angle = float(soup.find("ps:spaceCraftViewAngle").text)
    
    # Extract just hours and minutes
    # Extract date, hours, and minutes
    #date_str = acquisition_date.strftime('%Y-%m-%d')
    #hours_minutes_str = acquisition_date.strftime('%H:%M')
    
    #acquisition_date= pd.to_datetime(acquisition_date, format="%Y-%m-%dT%H:%M:%S.%fZ")
    
    acquisition_date = pd.to_datetime(acquisition_date).replace(second=0)
    
    # # Print the extracted numeric values
    # print("ID:", ID)
    # print("Incidence Angle:", incidence_angle)
    # print("Illumination Azimuth Angle:", illumination_azimuth_angle)
    # print("Illumination Elevation Angle:", illumination_elevation_angle)
    # print("Azimuth Angle:", azimuth_angle)
    # print("Spacecraft View Angle:", spacecraft_view_angle)
    
    # Add the data to the DataFrame
    df = pd.concat([df, pd.DataFrame([{"Filename": ID, "AcquisitionDate": acquisition_date, "OrbitDirection": orbit_direction,"IncidenceAngle": incidence_angle,"IlluminationAzimuthAngle":illumination_azimuth_angle,"IlluminationElevationAngle":illumination_elevation_angle,"AzimuthAngle":azimuth_angle, "SpacecraftViewAngle": spacecraft_view_angle}])], ignore_index=True)
    #df["AcquisitionDate"] = pd.to_datetime(df["AcquisitionDate"], format="%Y-%m-%dT%H:%M:%S.%fZ")

df['AcquisitionDate'] = pd.to_datetime(df['AcquisitionDate']).dt.tz_convert(None)



# tidal_times=df[['Filename','AcquisitionDate']]

# #######################################################################################
# ####MERGE FRAMES


# df_merged = tidal_times.merge(df_verified[['AcquisitionDate','v']])

df['Date']=df['Filename'].str[0:8]
df['ID']=df['Filename'].str[19:23]

df['ImageID']=df['Date']+'_'+df['ID']

df_no_duplicates = df.drop_duplicates(subset=['ImageID'])
df_no_duplicates = df_no_duplicates.drop(['Filename','Date','ID'], axis=1)

col = df_no_duplicates.pop('ImageID') 
df_no_duplicates.insert(0, 'ImageID', col) 

exportfilename='metadata.csv'
exportfilelocation=os.sep.join([topdir, exportfilename])
# Save the DataFrame to a CSV file
df_no_duplicates.to_csv(exportfilelocation, index=False)
