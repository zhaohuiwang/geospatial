


QGIS or Quantum Geographic Information System is an open source software that allows users to view, analyze, and edit spatial data.
ArcGIS, developed by  Esri, is not a free software, it allows userd to create, analyze, manage, and share spatial and geographic data using layered digital maps.

PostGIS is a free, open-source software extension for the PostgreSQL database system. It extends the capabilities of the PostgreSQL relational database by adding support for storing, indexing, and querying geospatial data (turns a normal database into a spatial database).

Apache Avro is a row-oriented, open-source data serialization framework designed for efficient, large-scale data exchange. It is optimized for heavy writing and streaming. It use JSON to define data schemas and compress data into a highly compact binary format for storage and network transmission. Avro compresses data by blocks of rows. While compact, it can not match the efficiency of sorting by column.
Apache Parquet is a column storage format built for fast analytical querying and maximum compression. If you run a query to find the average of a single column out of a hundred, parquet reads that specific column block, bypassing the rest. Parquet achieves massive compression ratio because identical or similar data types sit next to each other. For wide datasets, a Parquet file can easily be a fraction of the size of an equivalent Avro file, dramatically lowering cloud storage cost. 
