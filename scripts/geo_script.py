
import json
import os
from avro import schema
from avro.datafile import DataFileReader, DataFileWriter
from avro.io import DatumReader, DatumWriter
# Apache Avro library 

import fastavro

# Avro schemas are written in standard JSON. 
# 1. Define the schema programmatically (or load it from a .avsc file)
schema_json = """
{
  "type": "record",
  "name": "User",
  "namespace": "com.example",
  "fields": [
    {"name": "id", "type": "string"},
    {"name": "username", "type": "string"},
    {"name": "age", "type": "int"},
    {"name": "account_status", "type": {"type": "enum", "name": "Status", "symbols": ["ACTIVE", "SUSPENDED", "INACTIVE"]}},
    {"name": "email", "type": ["null", "string"], "default": null}
  ]
}
"""

# Parse the JSON string into an Avro Schema object
parsed_schema = schema.parse(schema_json)
avro_filename = "users.avro"

# 2. WRITE DATA TO AN AVRO FILE
users_to_write = [
    {
        "id": "usr_01",
        "username": "alice_dev",
        "age": 29,
        "account_status": "ACTIVE",
        "email": "alice@example.com"
    },
    {
        "id": "usr_02",
        "username": "bob_coder",
        "age": 34,
        "account_status": "SUSPENDED",
        "email": None  # Matches the ["null", "string"] union default
    }
]

print(f"--- Writing data to {avro_filename} ---")
# In Apache Avro, a datum (plural: data) is a single, self-contained instance of data that conforms to a specific Avro schema. It represents the actual content or payload being serialized into binary format or deserialized back into an object.
# DatumWriter handles translation between Python dicts and Avro format (Serialization)
# DataFileWriter manages the file layout (header, sync markers, blocks)(Deserialization)
with open(avro_filename, "wb") as f:
    writer = DataFileWriter(f, DatumWriter(), parsed_schema)
    for user in users_to_write:
        writer.append(user)
        print(f"Serialized record for: {user['username']}")
    writer.close()

print("\n--- Reading data back from the file ---")

# 3. READ DATA FROM THE AVRO FILE
# Notice that DatumReader automatically extracts the schema embedded in the file header
with open(avro_filename, "rb") as f:
    reader = DataFileReader(f, DatumReader())
    
    # You can view the schema stored inside the file metadata
    file_schema = reader.meta.get("avro.schema").decode('utf-8')
    print(f"Embedded Schema Found: {json.loads(file_schema)['name']}\n")
    
    # Iterate through the binary records decoded back into Python dictionaries
    for user_record in reader:
        print(f"Decoded User: {user_record['username']} | Age: {user_record['age']} | Status: {user_record['account_status']}")
    reader.close()


# High-performance Python package used for reading and writing Apache Avro files. While the official Apache Python avro package is written in pure Python and runs slow, fastavro uses Cython-compiled C extensions. This allows it to parse and serilize data significantly faster.
import fastavro

with open("users.avro", "rb") as fp:
    reader = fastavro.reader(fp)
    print("SCHEMA:", reader.writer_schema)
    print("\nRECORDS:")
    for record in reader:
        print(record)

# # To run fastavro command line in a terminal
# source .venv/bin/activate
# # Check the structure defination
# fastavro --schema users.avro

# # View the Data Records
# fastavro users.avro
# All the column names
fastavro --schema users.avro | grep '"name":'
# Total records
fastavro users.avro | wc -l


# Cleanup local file
if os.path.exists(avro_filename):
    os.remove(avro_filename)




#### GeoJSON
# Single data point  (Coordinate)
{
  "type": "Feature",
  "geometry": {
    "type": "Point",
    "coordinates": [-122.4194, 37.7749]
  },
  "properties": {
    "name": "San Francisco, CA",
    "description": "A single point location."
  }
}

# A Line String (Path)
{
  "type": "Feature",
  "geometry": {
    "type": "LineString",
    "coordinates": [
      [-122.4194, 37.7749],
      [-122.4294, 37.7849],
      [-122.4394, 37.7949]
    ]
  },
  "properties": {
    "routeName": "Scenic Downtown Route",
    "speedLimitMph": 25
  }
}

# A Feature Collection (Multiple Shapes)
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [-74.0060, 40.7128]
      },
      "properties": {
        "placeName": "New York City"
      }
    },
    {
      "type": "Feature",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [-74.0000, 40.7000],
            [-73.9900, 40.7000],
            [-73.9900, 40.7100],
            [-74.0000, 40.7100],
            [-74.0000, 40.7000]
          ]
        ]
      },
      "properties": {
        "areaName": "Downtown Plaza Park",
        "isOpen": true
      }
    }
  ]
}


import geopandas as gpd

# Load the farmer fields file
gdf = gpd.read_file('farmer_fields.geojson')

# View the tabular property data linked to each field
print(gdf[['field_name', 'crop_type', 'area_acres']])

# Filter specifically for your corn fields
corn_fields = gdf[gdf['crop_type'] == 'Corn']


# Calculate spatial attribute
# Calculate center points for sensor placement (uses shapely under the hood)
gdf['centroid'] = gdf.geometry.centroid

# Note: For accurate acreage/distance calculations, you must project 
# the coordinate system (CRS) from degrees (WGS84) to local meters/feet.
gdf_projected = gdf.to_crs(epsg=3857) 
gdf['calculated_acres'] = (gdf_projected.geometry.area) / 4046.86

# Plot layout
import matplotlib.pyplot as plt

# Color code boundaries by the crop type column
gdf.plot(column='crop_type', legend=True, cmap='Set2', edgecolor='black')
plt.title("Farmer Field Layout Map")
plt.show()





import rasterio

# Open the GeoTIFF file
with rasterio.open("example.tif") as dataset:
    # 1. Print core geospatial attributes
    print(f"Width x Height: {dataset.width} x {dataset.height}")
    print(f"Number of Bands: {dataset.count}")
    print(f"Coordinate Reference System (CRS): {dataset.crs}")
    print(f"Geotransform Matrix (Bounds/Resolution): {dataset.transform}")
    
    # 2. Read the first band as a NumPy array
    # Note: Rasterio bands start counting at 1, not 0
    band1 = dataset.read(1)
    print(f"Data type of pixels: {band1.dtype}")

# Visualizing a GeoTIFF
import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt

with rasterio.open("example.tif") as dataset:
    # Use rasterio's built-in plotting helper to maintain spatial axes
    show(dataset, cmap="terrain")
    plt.title("GeoTIFF Visualization")
    plt.show()

# Creating and Writing a New GeoTIFF
import numpy as np
import rasterio
from rasterio.transform import from_origin

# 1. Create dummy raster matrix (e.g., 100x100 grid of values)
data_matrix = np.random.rand(100, 100).astype(np.float32)

# 2. Define spatial mapping: from_origin(west_lon, north_lat, pixel_width, pixel_height)
# This maps the top-left pixel to -122.0 longitude, 45.0 latitude
spatial_transform = from_origin(-122.0, 45.0, 0.01, 0.01)

# 3. Write out the metadata and array data into a new file
with rasterio.open(
    "output_map.tif",
    "w",
    driver="GTiff",
    height=data_matrix.shape[0],
    width=data_matrix.shape[1],
    count=1,                  # Number of bands
    dtype=data_matrix.dtype,  # Pixel data type
    crs="EPSG:4326",         # WGS84 standard lat/lon projection
    transform=spatial_transform,
) as dst:
    dst.write(data_matrix, 1) # Write the data matrix into band 1

