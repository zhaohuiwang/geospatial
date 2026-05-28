

from shapely.geometry import Point
import geopandas as gpd
import itertools


test_polygon = pd.Series([
    'POLYGON((-98.40421623 44.88555428, -98.40421623 44.88621254, -98.40427409 44.88621254, -98.40427409 44.88555428, -98.40421623 44.88555428))',
    'POLYGON((-84.22758692 42.66504146, -84.22669464 42.66504144, -84.22669463 42.66512375, -84.22758692 42.66512377, -84.22758692 42.66504146))',
    'POLYGON((-84.22758692 42.66487683, -84.22669464 42.66487681, -84.22669464 42.66495912, -84.22758692 42.66495914, -84.22758692 42.66487683))',
    'POLYGON((-96.19993157 44.36012642, -96.19902081 44.36004611, -96.19899283 44.36020947, -96.1999036 44.36028978, -96.19993157 44.36012642))',
    'POLYGON((-92.29152904 42.81957302, -92.29152905 42.81875401, -92.29130542 42.81875401, -92.2913054 42.81957302, -92.29152904 42.81957302))',
    'POLYGON((-92.29152903 42.82039202, -92.29152904 42.81957302, -92.2913054 42.81957302, -92.29130539 42.82039202, -92.29152903 42.82039202))'
])
### Polygon area
polygon_s = gpd.GeoSeries.from_wkt(test_polygon, crs="EPSG:4326")
polygon_s.to_crs('EPSG:3310').area # some used EPSG:6933, result are almost same
"""
# area in squared meter
0     334.387527
1     668.863060
2     668.861057
3    1337.871831
4    1663.973175
5    1663.968339
"""

### polygon plot with centroid
polygon_s = gpd.GeoSeries.from_wkt(test_polygon, crs="EPSG:4326")

polygon_gpd = gpd.GeoDataFrame(geometry=polygon_s)
polygon_gpd["centroid"] = polygon_gpd.centroid
ax = polygon_gpd["geometry"].plot()
polygon_gpd["centroid"].plot(ax=ax, color="red")




# https://stackoverflow.com/questions/63722124/get-distance-between-two-points-in-geopandas

### distances between points on the Polygon
selected_polygon = gpd.GeoSeries.from_wkt(test_polygon, crs="EPSG:4326").iloc[4:5].get_coordinates(ignore_index=True)
selected_polygon['point']= None
for ind in selected_polygon.index:
    selected_polygon['point'][ind] = Point(selected_polygon['x'][ind], selected_polygon['y'][ind])


my_list = selected_polygon['point']
# import itertools
combinations = list(itertools.combinations(my_list, 2))

for pair in combinations:
    # points_df = gpd.GeoDataFrame({'geometry': [pnt1, pnt2]}, crs='EPSG:4326')
    points_df = gpd.GeoDataFrame({'geometry': pair}, crs='EPSG:4326').to_crs('EPSG:3310') 

    print(pair, gpd.GeoSeries(points_df.iloc[0,:]).distance(gpd.GeoSeries(points_df.iloc[1,:])))
    # distance in meter
    """
    https://www.tomasbeuzen.com/python-for-geospatial-analysis/chapters/chapter1_intro-to-spatial.html
    
    WGS 84 (“EPSG:4326”) is the most common projection 
    in angular units (degrees of latitude and longitude) and are good for locating places on Earth, for making global maps, and minimizing shape distortion.
    """




test_geo_df0 = ts_collect[['entryid_coordinates', 'field_coordinates', 'field_name', 'set_id']].drop_duplicates().reset_index(drop=True)
for set_id in test_geo_df0.set_id.unique()[0:1]:
    
    test_geo_df = test_geo_df0.query("set_id==@set_id")
    test_geo_df["field_coordinates"] = geopandas.GeoSeries.from_wkt(test_geo_df.loc[:,"field_coordinates"])
    test_geo_df["entryid_coordinates"] = geopandas.GeoSeries.from_wkt(test_geo_df.loc[:,"entryid_coordinates"])
    test_geo_df = gpd.GeoDataFrame(
        test_geo_df,
        geometry='field_coordinates',
        crs="EPSG:4326"
    )
    #test_geo_df = test_geo_df.set_geometry('field_coordinates')
    # reset reometry columns
    test_geo_df = test_geo_df.set_geometry('field_coordinates')
    ax1 = test_geo_df.plot(color="white", edgecolor="gray",)
    
    test_geo_df = test_geo_df.set_geometry('entryid_coordinates')
    test_geo_df.plot(ax=ax1, color="red")



import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import ListedColormap
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
from pandas.api.types import is_numeric_dtype

# here's a blurb that'll make your life easier haha
# plot_cols = ['collect_entry_id', 'collect_plot_id','hag_range', 'hag_column',]
# utils.plot_treatment_field(a.query("collect_entry_id.notna()"), '', plot_cols, figsize=(8, 4 * len(plot_cols) // 2))


def plot_treatment_field(
    input_df,
    process_id,
    col_list,
    latlon_column=["Longitude", "Latitude"],
    figsize=(15, 15),
    fig_title=None,
    tight_plot=False,
    save_path=None,
):
    num_rows = int(np.ceil(len(col_list) / 2))
    fig, ax = plt.subplots(1 * num_rows, 2, sharey=True, sharex=True, figsize=figsize)
    ax = ax.ravel()

    cmap = ListedColormap(sns.color_palette("YlGnBu", 10))

    for index, col in enumerate(col_list):
        if index % 2 == 0:
            bbox_to_anchor = (-0.2, 1)
            loc = 1
        else:
            bbox_to_anchor = (1.05, 1)
            loc = 2
        if is_numeric_dtype(input_df[col]):
            ax_scatter = ax[index].scatter(
                input_df[latlon_column[0]],
                input_df[latlon_column[1]],
                c=input_df[col],
                s=10,
                cmap=cmap,
            )
            # Use an inset axis to add the colorbar to the side of the plot.
            if index % 2 == 0:
                bbox_to_anchor = (bbox_to_anchor[0] - 0.1, 0, 1, 1)
            else:
                bbox_to_anchor = (bbox_to_anchor[0], 0, 1, 1)
            axins = inset_axes(
                ax[index],
                width="5%",
                height="100%",
                loc="upper left",
                borderpad=0,
                bbox_to_anchor=bbox_to_anchor,
                bbox_transform=ax[index].transAxes,
            )
            fig.colorbar(
                ax_scatter, cax=axins, use_gridspec=True, fraction=0.03, pad=0.03
            )

        else:
            input_df[col] = input_df[col].astype(str)
            input_df = input_df.sort_values(col)
            
            for cat in input_df[col].unique():
                input_one_cat_df = input_df.query(f"`{col}` == '{cat}'")
                ax[index].scatter(
                    data=input_one_cat_df,
                    x=latlon_column[0],
                    y=latlon_column[1],
                    label=cat,
                    s=10,
                    cmap="Set3",
                )

            if input_df[col].nunique() > 10:
                ncol = 2
            else:
                ncol = 1
#             if input_df[col].nunique()<20:
            lgnd = ax[index].legend(
                bbox_to_anchor=bbox_to_anchor, ncol=ncol, loc=loc, fontsize=12
            )
            for handle in lgnd.legendHandles:
                handle.set_sizes([30])

        ax[index].ticklabel_format(useOffset=False)
        ax[index].set_title(col)

    if tight_plot:
        plt.tight_layout()
    if fig_title:
        title = "Process_id: " + process_id + "\n" + fig_title
    else:
        title = "Process_id: " + process_id
    fig.suptitle(title, fontsize=16)
    fig.subplots_adjust(top=0.9, hspace=0.3)
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
        plt.close()
    else:
        plt.show()


# plot multiple  geoseries in a ggeopandas datafrmae onto one canvas
fig, ax = plt.subplots()

# convert from string to geometry
for col in ['answer_location', 'entryid_coordinates', 'field_coordinates']:
    test_geo_df[col] = gpd.GeoSeries.from_wkt(test_geo_df.loc[:,col])

test_geo_df = gpd.GeoDataFrame(
    test_geo_df,
    geometry='field_coordinates',
    crs="EPSG:4326"
)

# reset geometry columns and plot  them squentially 
test_geo_df = test_geo_df.set_geometry('field_coordinates')
test_geo_df.plot(ax=ax,color="white", edgecolor="gray",)
    
test_geo_df = test_geo_df.set_geometry('entryid_coordinates')
test_geo_df.plot(ax=ax, color="blue", edgecolor="gray")
    
test_geo_df = test_geo_df.set_geometry('answer_location')
test_geo_df.plot(ax=ax, color="red")

plt.title(label=field_name)
fig.savefig(f"answer_plot_field_plots/{field_name}.png")


# acustom plot function
def plot_treatment_field(
    input_df,
    process_id,
    col_list,
    latlon_column=["Longitude", "Latitude"],
    figsize=(15, 15),
    fig_title=None,
    tight_plot=False,
    save_path=None,
):
    num_rows = int(np.ceil(len(col_list) / 2))
    fig, ax = plt.subplots(1 * num_rows, 2, sharey=True, sharex=True, figsize=figsize)
    ax = ax.ravel()

    cmap = ListedColormap(sns.color_palette("YlGnBu", 10))

    for index, col in enumerate(col_list):
        if index % 2 == 0:
            bbox_to_anchor = (-0.2, 1)
            loc = 1
        else:
            bbox_to_anchor = (1.05, 1)
            loc = 2
        if is_numeric_dtype(input_df[col]):
            ax_scatter = ax[index].scatter(
                input_df[latlon_column[0]],
                input_df[latlon_column[1]],
                c=input_df[col],
                s=10,
                cmap=cmap,
            )
            # Use an inset axis to add the colorbar to the side of the plot.
            if index % 2 == 0:
                bbox_to_anchor = (bbox_to_anchor[0] - 0.1, 0, 1, 1)
            else:
                bbox_to_anchor = (bbox_to_anchor[0], 0, 1, 1)
            axins = inset_axes(
                ax[index],
                width="5%",
                height="100%",
                loc="upper left",
                borderpad=0,
                bbox_to_anchor=bbox_to_anchor,
                bbox_transform=ax[index].transAxes,
            )
            fig.colorbar(
                ax_scatter, cax=axins, use_gridspec=True, fraction=0.03, pad=0.03
            )

        else:
            input_df[col] = input_df[col].astype(str)
            input_df = input_df.sort_values(col)
            
            for cat in input_df[col].unique():
                input_cat_df = input_df.query(f"`{col}` == '{cat}'")
                ax[index].scatter(
                    data=input_cat_df,
                    x=latlon_column[0],
                    y=latlon_column[1],
                    label=cat,
                    s=10,
                    cmap="Set3",
                )

            if input_df[col].nunique() > 10:
                ncol = 2
            else:
                ncol = 1
#             if input_df[col].nunique()<20:
            lgnd = ax[index].legend(
                bbox_to_anchor=bbox_to_anchor, ncol=ncol, loc=loc, fontsize=12
            )
            for handle in lgnd.legendHandles:
                handle.set_sizes([30])

        ax[index].ticklabel_format(useOffset=False)
        ax[index].set_title(col)

    if tight_plot:
        plt.tight_layout()
    if fig_title:
        title = "Process_id: " + process_id + "\n" + fig_title
    else:
        title = "Process_id: " + process_id
    fig.suptitle(title, fontsize=16)
    fig.subplots_adjust(top=0.9, hspace=0.3)
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
        plt.close()
    else:
        plt.show()







##############################################################
# 
##############################################################

import matplotlib.pyplot as plt
import geopandas

states = geopandas.read_file('OneDrive\Documents\python\data\cb_2018_us_state_500k\cb_2018_us_state_500k.shp')

counties = geopandas.read_file('OneDrive\Documents\python\data\cb_2018_us_county_500k\cb_2018_us_county_500k.shp')


type(states)
states.head()
states.crs #Coordinate reference systems (CRS)
states = states.to_crs("EPSG:3395")

states.plot()
plt.show()

states.boundary.plot()
plt.show()

states.plot(cmap='magma', figsize=(12, 12))
plt.show()

states[states['NAME'] == 'Texas'].plot()
plt.show()

southeast = states[states['STUSPS'].isin(['FL','GA','AL','SC','NC', 'TN', 'AR', 'LA', 'MS'])]
southeast.plot(cmap='tab10', figsize=(14, 12))
plt.show()


# Combining Overlay Maps
us_boundary_map = states.boundary.plot(figsize=(18, 12), color="Gray")
southeast.plot(ax=us_boundary_map,  color="DarkGray")
plt.show()

non_selected = ['Alaska','Hawaii', 'Puerto Rico', 'Guam','American Samoa',
       'Commonwealth of the Northern Mariana Islands','United States Virgin Islands',]

# Combining Overlay Maps
us_boundary_map = states.query("NAME not in @non_selected").boundary.plot(figsize=(18, 12), color="Gray")
southeast.plot(ax=us_boundary_map,  color="DarkGray")
#counties.boundary.plot(figsize=(18, 12), color="tomato")
plt.show()


import geodatasets

chicago = geopandas.read_file(geodatasets.get_path("geoda.chicago_commpop"))
groceries = geopandas.read_file(geodatasets.get_path("geoda.groceries"))


##############################################################
# Mapbox Choropleth Maps in Python
# https://plotly.com/python/mapbox-county-choropleth/
##############################################################

import json
import pandas as pd
import plotly.express as px
from urllib.request import urlopen

with urlopen('https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json') as response:
    counties = json.load(response)

df = pd.read_csv("https://raw.githubusercontent.com/plotly/datasets/master/fips-unemp-16.csv", dtype={"fips": str})

fig = px.choropleth_mapbox(
    df, 
    geojson=counties,
    locations='fips',
    locationmode="USA-states", 
    scope="usa",
    color='unemp', 
    color_continuous_scale="Viridis", 
    range_color=(0, 12), 
    mapbox_style="carto-positron", 
    zoom=3, 
    center = {"lat": 37.0902, "lon": -95.7129}, 
    opacity=0.5, 
    labels={'unemp':'unemployment rate'}
    )
fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
fig.show()




import os
import pandas as pd
import plotly.express as px
import requests

with urlopen('https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json') as response:
    counties = json.load(response)

tsfile = 'time_series_covid19_confirmed_US.csv'
tsurl = 'https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/' + tsfile

if not os.path.exists(tsfile):
    req = requests.get(tsurl)
    with open(tsfile, 'wb') as f:
        f.write(req.content)
ts = pd.read_csv(tsfile)
 
ts.dropna(inplace=True)
ts = ts[ts['FIPS'] < 80000].copy(deep=True)

ts_short = ts[['FIPS', '5/9/20', '5/10/20']].copy(deep=True)
ts_short['delta'] = ts_short['5/10/20'] - ts_short['5/9/20']
ts_short = ts_short[ts_short['delta'] >= 0].copy(deep=True).astype({'FIPS':int}).astype({'FIPS':str})
dmin = ts_short['5/10/20'].min()
dmax = ts_short['5/10/20'].max()

fig = px.choropleth(
    ts_short, 
    geojson=counties, 
    locations='FIPS', 
    color='5/10/20',
    color_continuous_scale="Viridis",
    range_color=(dmin, dmax),
    scope="usa"
)

fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})

fig.show()


import plotly.figure_factory as pff
fig2 = pff.create_choropleth(fips=ts_short['FIPS'], values=ts_short['5/10/20'])
fig2.show()



##############################################################
# Simplest Way to Create a Choropleth Map by U.S. States in Python
# https://towardsdatascience.com/simplest-way-of-creating-a-choropleth-map-by-u-s-states-in-python-f359ada7735e

"""

The choropleth function from plotly express is an alternative to choropleth_mapbox which doesn't depend on Mapbox. Both functions are very similar but when using choropleth you will need to set a scope (by default, scope = 'world') and you will need to pick the zoom level with update_layout.

scope, which defaults to 'world' and your selection will depend on your data. Other options are 'usa', 'europe', 'asia', 'africa', 'north america' and 'south america'.

"""

##############################################################
import plotly.express as px
import pandas as pd 

df = pd.read_csv(r'C:\Users\13525\Desktop\Insights Bees\plotly_express_choropleth\Data\state_market_tracker.tsv000.gz', sep='\t')
df=df[['period_begin','state','state_code','property_type','median_sale_price']]
df=df[(df['period_begin']=='2022-01-01') & (df['property_type']=='Single Family Residential')] 
df.rename({'median_sale_price':'Median Sales Price ($)'},axis=1, inplace=True)

fig = px.choropleth(
    df,
    locations='state_code', 
    # the name of the column that represents the U.S. states in your dataframe, as two-letter state abbreviations
    locationmode="USA-states",
    # use Plotly_Express’ built-in USA States geometry
    scope="usa",
    color='Median Sales Price ($)',
    color_continuous_scale="Viridis_r", 
    )

# to add a title with some formatting to the map
fig.update_layout(
      title_text = 'Jan 2022 Median Housing Price by State',
      title_font_family="Times New Roman",
      title_font_size = 22,
      title_font_color="black", 
      title_x=0.45, 
         )
fig.show()


### Create an Animated Choropleth Map by U.S. States
import pandas as pd 
import plotly.express as px

df = pd.read_csv(r'C:\Users\13525\Desktop\Insights Bees\plotly_express_choropleth\Data\state_market_tracker.tsv000.gz', sep='\t')
df=df[['period_begin','state','state_code','property_type','median_sale_price']]
df=df[ (df['property_type']=='Single Family Residential')] 
df.rename({'median_sale_price':'Median Sales Price ($)'},axis=1, inplace=True)
df['period_begin'] = pd.to_datetime(df['period_begin']).dt.date.astype(str)

df=df.sort_values("period_begin") # Make sure you sort the time horizon column in ascending order because this column is in random order in the raw dataset

fig = px.choropleth(
    df,
    locations='state_code',
    locationmode="USA-states",
    color='Median Sales Price ($)',
    color_continuous_scale="Viridis_r", 
    scope="usa",
    animation_frame='period_begin') 
    # make sure 'period_begin' is string type and sorted in ascending order

fig.show()



# rename the columns while keep their original information
selected_columns = [
    "reporter",
    "RecOwner",
    "OccStatus",
    "Status",
    "ObsDate",
    "Location",
]
tarspot_df = (
    tarspot_df.loc[:, selected_columns]
    .astype({"ObsDate": "datetime64[ns]"})
    .assign(Location=lambda x: x.Location.str.strip('"'))
    .sort_values("ObsDate")
    .reset_index(drop=True)
)

tarspot_df[["county", "state", "country"]] = tarspot_df.Location.str.split(
    ", ", expand=True
)
tarspot_df["year"] = tarspot_df["ObsDate"].dt.year
tarspot_df = tarspot_df.drop(columns=["Location"])

tarspot_positive_county = (
    tarspot_df.query("OccStatus == 'Detected'")
    .groupby(["county", "state", "year"])
    .agg({"ObsDate": ["count"]})
    .droplevel([0], axis=1)
    .reset_index()
    .assign(tarspot_reported=True)
    .drop(columns="count")
)
tarspot_positive_county




##############################################################
# tar spot distribution
##############################################################
import pandas as pd
tarspot_df = pd.read_csv("C:/Users/ezhwa/OneDrive/Documents/python/data/tarspot_EDDMaps/mappings.csv")


# rename the columns while keep their original information
selected_columns = [
    "reporter",
    "RecOwner",
    "OccStatus",
    "Status",
    "ObsDate",
    "Location",
]
tarspot_df = (
    tarspot_df.loc[:, selected_columns]
    .astype({"ObsDate": "datetime64[ns]"})
    .assign(Location=lambda x: x.Location.str.strip('"'))
    .sort_values("ObsDate")
    .reset_index(drop=True)
)

tarspot_df[["county", "state", "country"]] = tarspot_df.Location.str.split(
    ", ", expand=True
)
tarspot_df["year"] = tarspot_df["ObsDate"].dt.year
tarspot_df = tarspot_df.drop(columns=["Location"])

tarspot_positive_county = (
    tarspot_df.query("OccStatus == 'Detected'")
    .groupby(["county", "state", "year"])
    .agg({"ObsDate": ["count"]})
    .droplevel([0], axis=1)
    .reset_index()
    .assign(tarspot_reported=True)
    .drop(columns="count")
)
tarspot_positive_county


tarspot_positive_county1 = tarspot_positive_county.sort_values("year").astype({'year':str}) # Make sure you sort the time horizon column in ascending order because this column is in random order in the raw dataset

fig = px.choropleth(
    tarspot_positive_county2.assign(tarspot_reported=True),
    locations='state_abbrevation',
    locationmode="USA-states",
    color='tarspot_reported',
    color_continuous_scale="Viridis_r", 
    scope="usa",
    animation_frame='year') 
    # make sure 'period_begin' is string type and sorted in ascending order

fig.show()



us_state_to_abbrev = {
    "Alabama": "AL",
    "Alaska": "AK",
    "Arizona": "AZ",
    "Arkansas": "AR",
    "California": "CA",
    "Colorado": "CO",
    "Connecticut": "CT",
    "Delaware": "DE",
    "Florida": "FL",
    "Georgia": "GA",
    "Hawaii": "HI",
    "Idaho": "ID",
    "Illinois": "IL",
    "Indiana": "IN",
    "Iowa": "IA",
    "Kansas": "KS",
    "Kentucky": "KY",
    "Louisiana": "LA",
    "Maine": "ME",
    "Maryland": "MD",
    "Massachusetts": "MA",
    "Michigan": "MI",
    "Minnesota": "MN",
    "Mississippi": "MS",
    "Missouri": "MO",
    "Montana": "MT",
    "Nebraska": "NE",
    "Nevada": "NV",
    "New Hampshire": "NH",
    "New Jersey": "NJ",
    "New Mexico": "NM",
    "New York": "NY",
    "North Carolina": "NC",
    "North Dakota": "ND",
    "Ohio": "OH",
    "Oklahoma": "OK",
    "Oregon": "OR",
    "Pennsylvania": "PA",
    "Rhode Island": "RI",
    "South Carolina": "SC",
    "South Dakota": "SD",
    "Tennessee": "TN",
    "Texas": "TX",
    "Utah": "UT",
    "Vermont": "VT",
    "Virginia": "VA",
    "Washington": "WA",
    "West Virginia": "WV",
    "Wisconsin": "WI",
    "Wyoming": "WY",
    "District of Columbia": "DC",
    "American Samoa": "AS",
    "Guam": "GU",
    "Northern Mariana Islands": "MP",
    "Puerto Rico": "PR",
    "United States Minor Outlying Islands": "UM",
    "U.S. Virgin Islands": "VI",
}
# df = pd.DataFrame.from_dict(abbrev_to_us_state, orient="index").reset_index()
# df.columns = ['state_abbrevation', 'state'] 

tarspot_positive_county2 = tarspot_positive_county1.merge(pd.DataFrame(abbrev_to_us_state.items(), columns=['state_abbrevation', 'state']), how='left', on=None).loc[:, ['state_abbrevation', 'year']].drop_duplicates().reset_index(drop=True)
# invert the dictionary
abbrev_to_us_state = dict(map(reversed, us_state_to_abbrev.items()))
pd.DataFrame(abbrev_to_us_state.items(), columns=['state_abbrevation', 'state'])






##########################################################################
# A table wtih US county county centroid (and latitude, longitude), 
# state (full name), state abbreviated name
# state fips and county fips
##########################################################################

import pyspark.sql.functions as sfns
from t_sk_utils import get_spark_session

# Initialize spark session
spark = get_spark_session(
    app_name="tarspot_data",
)

d_location_sdf = (
    spark.table("cdw_v3.d_location")
    .where(sfns.col("climate_region_code") == "US")
    .select(
        sfns.col("level_2_name").alias("state"),
        sfns.col("level_2_iso_code").alias("state_abbr"),
        sfns.col("level_2_admin_code").alias("state_fips"),
        # sfns.col("level_2_centroid").alias("state_centroid"),
        sfns.col("level_3_name").alias("county"),
        sfns.col("level_3_admin_code").alias("county_fips"),
        sfns.col("level_3_centroid").alias("county_centroid"),
    )
    .dropDuplicates()
    .dropna(subset=["county", "county_fips"])
    .orderBy("state_fips", "county_fips")
    .withColumn("latitude", sfns.expr("DSW_PointToLatLon(county_centroid)")[0])
    .withColumn("longitude", sfns.expr("DSW_PointToLatLon(county_centroid)")[1])
)

##########################################################################
# A table wtih US county county centroid latitude/longitude, 
# state (full name), state abbreviated name
# state fips and county fips
# county names are all in lower case letters
# data pulled via t_features package
##########################################################################
import t_features as tmf
state_county_fips_df = (
    tmf.get_county_fips_table(from_s3=True)
    .rename(
        columns={"county": "county_l", "fips": "county_fips", "state": "state_abbr"}
    )
    .assign(
        state=lambda x: x["state_abbr"].map(
            tmf.get_state_abbrev_convert_dict(from_s3=True)
        )
    )
    .filter(
        [
            "state",
            "state_abbr",
            "state_fips",
            "county_l",
            "county_fips",
            "longitude",
            "latitude",
        ]
    )
    .sort_values(by=["state", "county_l"])
)


##########################################################################
# merging code to add county level date
# to a dataframe via keys including year and county_fips
##########################################################################

t_df = (
    t_df.assign(county_l=lambda x: x.county.str.lower())
    .merge(
        state_county_fips_df.filter(items=["state", "county_l", "county_fips"]),
        on=["state", "county_l"],
        how="left",
    )
    .merge(
        pd.read_csv(
            "/datasets/"
            "tmf_county_agged_table.csv"
        )
        .query("crop=='corn'")
        .filter(["year", "median_planting_date", "fips"])
        .rename(
            columns={
                "fips": "county_fips",
                "median_planting_date": "county_median_planting_date",
            }
        )
        .astype({"county_fips": str, "county_median_planting_date": "datetime64[ns]"}),
        on=["year", "county_fips"],
        how="left",
    )
)

