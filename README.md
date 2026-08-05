
As of 05/28/2026 GDALUbuntu’s libgdal-dev is 3.8.4 and `uv add gdal` trys to install `gdal==3.13.0` which are incompatable. So Python 3.12 should be used instead.
```Bash
sudo apt install gdal-bin libgdal-dev

uv python install 3.12

rm -rf .venv
uv venv --python 3.12
source .venv/bin/activate

uv add "gdal==$(gdal-config --version)"
```

QGIS or Quantum Geographic Information System is an open source software that allows users to view, analyze, and edit spatial data.
ArcGIS, developed by  Esri, is not a free software, it allows userd to create, analyze, manage, and share spatial and geographic data using layered digital maps.
PostGIS is a free, open-source software extension for the PostgreSQL database system. It extends the capabilities of the PostgreSQL relational database by adding support for storing, indexing, and querying geospatial data (turns a normal database into a spatial database).

Avro is a row-oriented, open-source data serialization framework designed for efficient, large-scale data exchange. It use JSON to define data schemas and compress data into a highly compact binary format for storage and network transmission. 
