
# https://geog-312.gishub.org/book/geospatial/rasterio.html

import rasterio
import rasterio.plot
import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt

###########################################################
# Getting Basic Raster Information
###########################################################
raster_path = (
    "https://github.com/opengeos/datasets/releases/download/raster/dem_90m.tif"
)

# DEM (digital elevation model) raster file from a URL, without loading the entire dataset into memory.
src = rasterio.open(raster_path) # rasterio.open() returns a DatasetReader object
print(src)

# Accessing Metadata and File Information
src.name
src.meta
src.crs
src.res

src.width
src.height
src.count   # Number of bands in the raster dataset
src.bounds
src.transform   # maps pixel coordinates to geographic coordinates
src.nodatavals
src.indexes
src.dtypes
src.descriptions
src.units
src.tags()

# Basic Raster Plotting
rasterio.plot.show(src)  
plt.savefig("plots/raster.png", dpi=300)
# This function automatically handles the raster’s georeferencing, ensuring that the raster is displayed in its correct geographic position.

# pass the band number as a tuple along with the dataset object
rasterio.plot.show((src, 1))
plt.savefig("plots/raster.png", dpi=300)
# In geospatial data, bands refer to different layers of data (e.g., red, green, blue, infrared for satellite images). The band index in rasterio is 1-based, so band 1 refers to the first band in the dataset.


# customizes the colormap to terrain and adds a title to the plot
fig, ax = plt.subplots(figsize=(8, 8))
rasterio.plot.show(src, cmap="terrain", ax=ax, title="Digital Elevation Model (DEM)")
plt.savefig("plots/raster.png", dpi=300)    

# available colormaps
import matplotlib.pyplot as plt
print(plt.colormaps())


# Plotting a Vector Layer on Top of a Raster Image
dem_bounds = (
    "https://github.com/opengeos/datasets/releases/download/places/dem_bounds.geojson"
)
gdf = gpd.read_file(dem_bounds)
gdf = gdf.to_crs(src.crs) # to ensure proper alignment between the raster and vector layers.
fig, ax = plt.subplots(figsize=(8, 8))
rasterio.plot.show(src, cmap="terrain", ax=ax, title="Digital Elevation Model (DEM)")
gdf.plot(ax=ax, edgecolor="red", facecolor="none", lw=2)
plt.savefig("plots/raster.png", dpi=300)
# In this block, we use rasterio.plot.show() to plot the raster data, using the "terrain" colormap to visualize the elevation changes. We then overlay the vector boundary on top using gdf.plot(). The edgecolor='red' sets the boundary color to red, and facecolor='none' ensures the interior of the boundary remains transparent, making it easier to view the raster underneath.

# Custom Colormap and Colorbar. the first band of the raster using src.read(1), which corresponds to the elevation data of the DEM. 
elev_band = src.read(1)
plt.figure(figsize=(8, 8))
plt.imshow(elev_band, cmap="terrain")
plt.colorbar(label="Elevation (meters)", shrink=0.5)
plt.title("DEM with Terrain Colormap")
plt.savefig("plots/raster.png", dpi=300)

# Accessing and Manipulating Raster Bands
raster_path = "https://github.com/opengeos/datasets/releases/download/raster/LC09_039035_20240708_90m.tif"
src = rasterio.open(raster_path)
print(src)
src.count
src.meta

# seven bands in the raster dataset, which likely correspond to different spectral bands of a satellite image. Let define a list of human-readable names.
band_names = ["Coastal Aerosol", "Blue", "Green", "Red", "NIR", "SWIR1", "SWIR2"]


# Visualizing Multiple Bands. We can create a multi-panel plot, displaying each band with its respective name:
fig, axes = plt.subplots(nrows=3, ncols=2, figsize=(8, 10))
axes = axes.flatten()  # Flatten the 2D array of axes to 1D for easy iteration

for band in range(1, src.count):
    data = src.read(band)
    ax = axes[band - 1]
    im = ax.imshow(data, cmap="gray", vmin=0, vmax=0.5)
    ax.set_title(f"Band {band_names[band - 1]}")
    fig.colorbar(im, ax=ax, label="Reflectance", shrink=0.5)

plt.tight_layout()
plt.savefig("plots/raster.png", dpi=300)

# Stacking and plotting bands together.
nir_band = src.read(5)
red_band = src.read(4)
green_band = src.read(3)

# Stack the bands into a single array
rgb = np.dstack((nir_band, red_band, green_band)).clip(0, 1)

# Plot the stacked array
plt.figure(figsize=(8, 8))
plt.imshow(rgb)
plt.title("Bands NIR, Red, and Green combined")
plt.savefig("plots/raster.png", dpi=300)


# Basic Band Math (NDVI Calculation)
# NDVI Calculation: NDVI = (NIR - Red) / (NIR + Red). NDVI or Normalized Difference Vegetation Index is an indicator of vegetation health.
ndvi = (nir_band - red_band) / (nir_band + red_band)
ndvi = ndvi.clip(-1, 1)

plt.figure(figsize=(8, 8))
plt.imshow(ndvi, cmap="RdYlGn", vmin=-1, vmax=1)
plt.colorbar(label="NDVI", shrink=0.5)
plt.title("NDVI")
plt.xlabel("Column #")
plt.ylabel("Row #")
plt.savefig("plots/raster.png", dpi=300)

#  Writing the data back to a GeoTIFF file
with rasterio.open(raster_path) as src:
    profile = src.profile
print(profile)

# Then, we adjust the profile to fit the modified dataset (e.g., NDVI):
profile.update(dtype=rasterio.float32, count=1, compress="lzw")
print(profile)

# Finally, we write the NDVI data to a new file
output_raster_path = "ndvi.tif"
with rasterio.open(output_raster_path, "w", **profile) as dst:
    dst.write(ndvi, 1)
print(f"Raster data has been written to {output_raster_path}")


# Clipping Raster Data
src = rasterio.open(raster_path)
data = src.read()
data.shape

# clip a proportion of the raster data using array indices.
subset = data[:, 900:1400, 700:1200].clip(0, 1)
rgb_subset = np.dstack((subset[4], subset[3], subset[2]))
rgb_subset.shape

# Plot the stacked array
plt.figure(figsize=(8, 8))
plt.imshow(rgb_subset)
plt.title("Las Vegas, NV")
plt.savefig("plots/raster.png", dpi=300)


# Alternatively, we can use a specific geographic window to clip the data
from rasterio.windows import Window
from rasterio.transform import from_bounds
# Assuming subset and src are already defined
# Define the window of the subset (replace with actual window coordinates)
window = Window(col_off=700, row_off=900, width=500, height=500)

# Calculate the bounds of the window
window_bounds = rasterio.windows.bounds(window, src.transform)

# Calculate the new transform based on the window bounds
new_transform = from_bounds(*window_bounds, window.width, window.height)

# After defining the window, we write the clipped data to a new file
with rasterio.open(
    "las_vegas.tif",
    "w",
    driver="GTiff",
    height=subset.shape[1],
    width=subset.shape[2],
    count=subset.shape[0],
    dtype=subset.dtype,
    crs=src.crs,
    transform=new_transform,
    compress="lzw",
) as dst:
    dst.write(subset)
    
    

# Clipping with Vector Data
import fiona
import rasterio.mask
geojson_path = "https://github.com/opengeos/datasets/releases/download/places/las_vegas_bounds_utm.geojson"
bounds = gpd.read_file(geojson_path)
fig, ax = plt.subplots()
rasterio.plot.show(src, ax=ax)
bounds.plot(ax=ax, edgecolor="red", facecolor="none")
plt.savefig("plots/raster.png", dpi=300)

# apply the mask to extract only the area within the vector bounds
with fiona.open(geojson_path, "r") as f:
    shapes = [feature["geometry"] for feature in f]
 
out_image, out_transform = rasterio.mask.mask(src, shapes, crop=True)

# write the clipped raster to a new file   
out_meta = src.meta
out_meta.update(
    {
        "driver": "GTiff",
        "height": out_image.shape[1],
        "width": out_image.shape[2],
        "transform": out_transform,
    }
)

with rasterio.open("las_vegas_clip.tif", "w", **out_meta) as dst:
    dst.write(out_image)
    
    
# Reprojecting Raster Data
from rasterio.warp import calculate_default_transform, reproject, Resampling

raster_path = "las_vegas.tif"
dst_crs = "EPSG:3857"  # WGS 84
output_reprojected_path = "reprojected_raster.tif"

with rasterio.open(raster_path) as src:
    transform, width, height = calculate_default_transform(
        src.crs, dst_crs, src.width, src.height, *src.bounds
    )

    profile = src.profile
    profile.update(crs=dst_crs, transform=transform, width=width, height=height)

    with rasterio.open(output_reprojected_path, "w", **profile) as dst:
        for i in range(1, src.count + 1):
            reproject(
                source=rasterio.band(src, i),
                destination=rasterio.band(dst, i),
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs=dst_crs,
                resampling=Resampling.nearest,
            )
print(f"Reprojected raster saved at {output_reprojected_path}")

        
# Creating Raster Data from Scratch
x = np.linspace(-4.0, 4.0, 240)
y = np.linspace(-3.0, 3.0, 180)
X, Y = np.meshgrid(x, y)
Z1 = np.exp(-2 * np.log(2) * ((X - 0.5) ** 2 + (Y - 0.5) ** 2) / 1**2)
Z2 = np.exp(-3 * np.log(2) * ((X + 0.5) ** 2 + (Y + 0.5) ** 2) / 2.5**2)
Z = 10.0 * (Z2 - Z1)
fig = plt.figure(figsize=(5, 5))
ax = fig.add_subplot(111)
ax.contourf(X, Y, Z, cmap="RdYlBu")
plt.savefig("plots/raster.png", dpi=300)


# Create a 3D plot
fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection="3d")

# Plot the surface
ax.plot_surface(X, Y, Z, cmap="viridis")

# Add labels
ax.set_xlabel("X axis")
ax.set_ylabel("Y axis")
ax.set_zlabel("Z axis")
ax.set_title("3D Surface Plot")
plt.savefig("plots/raster.png", dpi=300)



# 3D Surface Plot with Plotly
import plotly.graph_objects as go

# Create a 3D surface plot
fig = go.Figure(data=[go.Surface(z=Z, x=X, y=Y, colorscale="Viridis")])

# Add labels and title
fig.update_layout(
    title="3D Surface Plot",
    scene=dict(xaxis_title="X axis", yaxis_title="Y axis", zaxis_title="Z axis"),
    autosize=False,
    width=800,
    height=800,
    margin=dict(l=65, r=50, b=65, t=90),
)

plt.savefig("plots/raster.png", dpi=300)
