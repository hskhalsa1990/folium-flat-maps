import folium
from folium.plugins import GroupPresets, GroupSearch, MarkerCluster, MeasureArea

import pytest


def test_measure_area_export_link_optional():
    m = folium.Map()
    MeasureArea(export=True).add_to(m)
    out = m.get_root().render()
    assert 'area_m2' in out and "'Polygon'" in out


def test_measure_area_export_off_by_default():
    m = folium.Map()
    MeasureArea().add_to(m)
    assert 'Polygon' in m.get_root().render()  # writer exists in the script
    assert 'if (false)' in m.get_root().render()


def test_group_search_opens_cluster():
    m = folium.Map()
    cluster = MarkerCluster()
    m.add_child(cluster)
    GroupSearch({'Parks': [{'label': 'Park', 'lat': 1, 'lon': 2}]},
                clusters={'Parks': cluster}).add_to(m)
    out = m._parent.render()
    assert 'zoomToShowLayer' in out
    assert 'clusterFor["Parks"]' in out


def test_group_search_cluster_must_match_a_group():
    cluster = MarkerCluster()
    with pytest.raises(ValueError):
        GroupSearch({'Parks': [{'label': 'Park', 'lat': 1, 'lon': 2}]},
                    clusters={'Cafes': cluster})


def test_group_presets_render_and_storage():
    m = folium.Map()
    parks = folium.FeatureGroup(name='Parks').add_to(m)
    cafes = folium.FeatureGroup(name='Cafes').add_to(m)
    GroupPresets({'Parks': parks, 'Cafes': cafes},
                 presets={'Parks only': ['Parks']}).add_to(m)
    out = m._parent.render()
    assert 'Parks only' in out
    assert 'localStorage' in out
    assert 'Save current as' in out


def test_group_presets_reject_unknown_group():
    m = folium.Map()
    g = folium.FeatureGroup(name='Parks')
    with pytest.raises(ValueError):
        GroupPresets({'Parks': g}, presets={'Bad': ['Nope']})
