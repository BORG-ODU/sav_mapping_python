
import os
import sys
import rasterio
import geopandas as gpd
#from rasterstats import zonal_stats
import numpy as np
from tkinter import filedialog #for Python 3
from shapely.geometry import mapping
from rasterio.mask import mask
from sklearn.pipeline import make_pipeline
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

import shapely, sys, inspect, os
#print('Shapely version:', shapely.__version__)
#print('Shapely location:', inspect.getfile(shapely))
#print('Python exe  :', sys.executable)
#print('PYTHONPATH   :',os.environ.get("PYTHONPATH",""))
# Set paths
if len(sys.argv) > 1:
#    topdir = sys.argv[1]
    image_input = sys.argv[1]
else:
    raise RuntimeError("Error: Image file required as the first arg")
    #topdir = filedialog.askdirectory(title='Select working directory')

#######get working directory##################
## ASSUMPTION: We expect this to be .../4_Normalized_percentile1_99
image_dir = os.path.dirname(image_input) 
topdir = os.path.dirname(image_dir)
assert image_dir.endswith('/4_Normalized_percentile1_99')
print('Your working directory is: '+topdir)
##############################################
#fld_images = '4_Normalized_percentile1_99'
#image_path= os.path.abspath(os.path.join(topdir, fld_images))
##############################################
fld_ROI = '6_ROIs'
shapefile_path = os.path.abspath(os.path.join(topdir, fld_ROI )) 
##############################################
#fld_classified = '5a_Classified_NonLinearSVM'
path_classified = os.path.join(topdir, '5a_Classified_NonLinearSVM') 
# Creates the folder, and checks if it is created or not.
#os.makedirs(path_classified, exist_ok=True)
##############################################
path_SAVpresence = os.path.join(topdir, '5b_SAV_presence_NonLinearSVM')
# Creates the folder, and checks if it is created or not.
#os.makedirs(path_SAVpresence, exist_ok=True)
##############################################
path_imaged = os.path.join(topdir, '5c_pixels_imaged_NonLinearSVM')
# Creates the folder, and checks if it is created or not.
#os.makedirs(path_imaged, exist_ok=True)
##############################################
path_freq = os.path.join(topdir,'5d_SAV_frequency_NonLinearSVM') 
# Creates the folder, and checks if it is created or not.
#os.makedirs(path_freq, exist_ok=True)

# Open raster then do classification
for image in [image_input]:

    ###GET ROI file name########
    #############################
    filename=(os.path.basename(image).split(".")[0])
    name=filename.partition("_normalized")[0]
    shapefile=name+'.shp'
    shapefile=os.sep.join([shapefile_path, shapefile])
    print(shapefile)
    class_name=name+('_classified.tif')
    class_nameout= os.sep.join([path_classified, class_name])
    report_name=name+('_classification_report.txt')
    report_nameout= os.sep.join([path_classified, report_name])
    ##SAV presence filename###
    SAVpresencename=name+('_SAVpresence.tif')
    SAVpresencenameout= os.sep.join([path_SAVpresence, SAVpresencename])
    ##Pixels imaged filename###
    Imagedname=name+('_validpixels.tif')
    Imagednameout= os.sep.join([path_imaged, Imagedname])

    #Check to see if the classification has already been done.
    print('Trying file:  '+filename+" _standby")

    if os.path.isfile(class_nameout):
        print("Classifed file already exisits - skipping to next file")
    elif os.path.isfile(shapefile):
        print("Shape file found")
        print('Training:  '+name)


       # Load shapefile
        gdf = gpd.read_file(shapefile)

        with rasterio.open(image) as src:
            gdf = gdf.to_crs(src.crs)  # Match CRS
            all_samples = []
            all_labels = []

            for idx, row in gdf.iterrows():
                geom_obj = row['geometry']
                #print(f"Polygon {idx} geometry type: {type(geom_obj)}")
                class_val = row['Classvalue']
                geom=[geom_obj]

                try:
                    out_image, out_transform = mask(src, geom, crop=True, nodata=src.nodata)
                    out_image = out_image.astype(np.float32)

                    bands, rows, cols = out_image.shape
                    reshaped = out_image.reshape(bands, -1).T  # shape: (pixels, bands)

                    # Remove NaNs and NoData pixels
                    if src.nodata is not None and not np.isnan(src.nodata):
                        nodata_mask = np.any(out_image == src.nodata, axis=0).flatten()
                    else:
                        nodata_mask = np.zeros(rows * cols, dtype=bool)

                    nan_mask = np.isnan(reshaped).any(axis=1)
                    invalid_mask = nodata_mask | nan_mask

                    valid_samples = reshaped[~invalid_mask]

                    if valid_samples.size == 0:
                        print(f"Skipping polygon {idx}: no valid pixels")
                        continue

                    all_samples.append(valid_samples)
                    all_labels.append(np.full(valid_samples.shape[0], class_val))

                except Exception as e:
                    print(f"Error processing polygon {idx}: {e}")
                    continue

        # Stack into arrays
        if all_samples:
            X = np.vstack(all_samples)
            y = np.hstack(all_labels)
            print(f"Extracted {X.shape[0]} samples from {len(gdf)} polygons")
        else:
            print("No valid training data extracted.")

        print("Starting classifer")




        # Remove samples with any NaNs
        mask_valid = ~np.isnan(X).any(axis=1)
        X = X[mask_valid]
        y = y[mask_valid]

        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.3, random_state=42, stratify=y)

        # Build a pipeline with just the SVM (no scaling)
        clf = make_pipeline(SVC(kernel='rbf', C=1, gamma='scale'))

        # Train
        clf.fit(X_train, y_train)

        # Evaluate
        y_pred = clf.predict(X_test)
        print("Classification Report:\n", classification_report(y_test, y_pred))
        print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))

        # Generate the report as a string
        report = classification_report(y_test, y_pred)
        conf_matrix = confusion_matrix(y_test, y_pred)

        # Format confusion matrix as string
        conf_matrix_str = "\nConfusion Matrix:\n" + np.array2string(conf_matrix, separator=', ')

        # Combine both sections
        full_report = report + conf_matrix_str

          # Save to file
        with open(report_nameout, "w") as f:
            f.write(full_report)

        print(f"Classification report saved to: {report_nameout}")

        print("Classify image")

        with rasterio.open(image) as src:

            # Read all bands
            raster_data = src.read()  # shape: (bands, rows, cols)
            transform = src.transform
            crs = src.crs
            nodata = src.nodata
            profile = src.profile.copy()

            # Reshape for prediction: (bands, rows, cols) → (rows*cols, bands)
            print("reshaping")
            bands, rows, cols = raster_data.shape
            reshaped = raster_data.reshape(bands, -1).T  # shape: (rows*cols, bands)
            num_pixels = reshaped.shape[0]

            print("masking nans")
            # identify pixels with NaNs in any band, so they can be masked
            nan_mask = np.isnan(reshaped).any(axis=1)

            # Identify pixels with nodata value in any band (if defined and not NaN)
            if nodata is not None and not np.isnan(nodata):
                nodata_mask = np.any(reshaped == nodata, axis=1)
            else:
                nodata_mask = np.zeros(num_pixels, dtype=bool)

            # Combine both masks
            invalid_mask = nan_mask | nodata_mask

            # Select only valid pixels
            valid_pixels = reshaped[~invalid_mask]

            print("clf predict")
            # Predict only on valid pixels
            predictions = clf.predict(valid_pixels)

            print("full pred")
            # Reconstruct full prediction array
            full_pred = np.full((rows * cols,), -1, dtype=np.int16)  # Use -1 for nodata
            full_pred[~invalid_mask] = predictions
            print("reshape back to raster")
            classified = full_pred.reshape(rows, cols)

# Define output path
#classified_output_path = os.path.join(topdir, "5a_Classified", "classified_output.tif")
#os.makedirs(os.path.dirname(classified_output_path), exist_ok=True)

            print("getting ready to save")
            # Save the classified raster
            profile.update({
                'count': 1,
                'dtype': 'int16',
                'nodata': -1
            })

            with rasterio.open(class_nameout, 'w', **profile) as dst:
                dst.write(classified, 1)

            print(f"Classified raster saved to:\n{class_nameout}")
            # Create SAV presence map
            presence = np.where((classified >= 10) & (classified <= 14), 1, 0)

            # Mark all valid original raster pixels as 1, invalid NaN/nodata pixels as 0
            valid = (~invalid_mask).reshape(rows, cols).astype(np.uint8)

            profile.update({'dtype': 'uint8','count': 1,'nodata': 0})

            with rasterio.open(SAVpresencenameout, 'w', **profile) as dst:
                dst.write(presence.astype(np.uint8), 1)

            print(f"SAV presence map saved to: {SAVpresencenameout}")

            with rasterio.open(Imagednameout, 'w', **profile) as dst:
                dst.write(valid.astype(np.uint8), 1)

            print(f"Valid pixel mask saved to: {Imagednameout}")

    else:
        print("No shapefile found")
