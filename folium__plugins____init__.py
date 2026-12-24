# -*- coding: utf-8 -*-

"""
Folium plugins
--------------

Wrap some of the most populat leaflet external plugins.

"""


from folium.plugins.boat_marker import BoatMarker
from folium.plugins.draw import Draw
from folium.plugins.fast_marker_cluster import FastMarkerCluster
from folium.plugins.float_image import FloatImage
from folium.plugins.fullscreen import Fullscreen
from folium.plugins.heat_map import HeatMap
from folium.plugins.heat_map_withtime import HeatMapWithTime
from folium.plugins.locate import Locate
from folium.plugins.marker_cluster import MarkerCluster
from folium.plugins.measure_control import MeasureControl
from folium.plugins.polyline_text_path import PolyLineTextPath
from folium.plugins.scroll_zoom_toggler import ScrollZoomToggler
from folium.plugins.terminator import Terminator
from folium.plugins.time_slider_choropleth import TimeSliderChoropleth
from folium.plugins.timestamped_geo_json import TimestampedGeoJson
from folium.plugins.timestamped_wmstilelayer import TimestampedWmsTileLayers
from folium.plugins.search import Search

__all__ = [
    'BoatMarker',
    'Draw',
    'FastMarkerCluster',
    'FloatImage',
    'Fullscreen',
    'HeatMap',
    'HeatMapWithTime',
    'MarkerCluster',
    'MeasureControl',
    'PolyLineTextPath',
    'ScrollZoomToggler',
    'Terminator',
    'TimeSliderChoropleth',
    'TimestampedGeoJson',
    'TimestampedWmsTileLayers',
    'Search',
    ]
from folium.plugins.layer_opacity import LayerOpacity  # noqa
from folium.plugins.marker_filter import MarkerFilter  # noqa
from folium.plugins.minimap import MiniMap  # noqa
from folium.plugins.print_view import PrintView  # noqa
from folium.plugins.text_search import TextSearch  # noqa
from folium.plugins.cluster_toggle import ClusterToggle  # noqa
from folium.plugins.geocoder import Geocoder  # noqa
from folium.plugins.measure_distance import MeasureDistance  # noqa
from folium.plugins.category_legend import CategoryLegend  # noqa
from folium.plugins.heatmap_sliders import HeatMapSliders  # noqa
from folium.plugins.marker_export import MarkerExport  # noqa
from folium.plugins.route_tool import RouteTool  # noqa
from folium.plugins.control_panel import ControlPanel  # noqa
from folium.plugins.image_gallery import ImageGallery  # noqa
from folium.plugins.share_view import ShareView  # noqa
from folium.plugins.group_search import GroupSearch  # noqa
from folium.plugins.cluster_groups import ClusterGroups  # noqa
from folium.plugins.measure_area import MeasureArea  # noqa
from folium.plugins.group_presets import GroupPresets  # noqa
