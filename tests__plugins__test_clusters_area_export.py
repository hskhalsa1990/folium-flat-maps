import folium
from folium.plugins import ClusterGroups, GroupSearch, MarkerCluster, MeasureArea

import pytest


def test_cluster_groups_toggle_each_cluster():
    m = folium.Map()
    a, b = MarkerCluster(), MarkerCluster()
    m.add_child(a)
    m.add_child(b)
    ClusterGroups({'Parks': a, 'Cafes': b}).add_to(m)
    out = m._parent.render()
    assert '%s.disableClustering()' % a.get_name() in out
    assert '%s.enableClustering()' % b.get_name() in out


def test_cluster_groups_needs_clusters():
    with pytest.raises(ValueError):
        ClusterGroups({})


def test_measure_area_renders_polygon_and_units():
    m = folium.Map()
    MeasureArea().add_to(m)
    out = m.get_root().render()
    assert 'L.polygon(points' in out
    assert 'u00B2' in out and 'km' in out


def test_group_search_export_button_and_writer():
    m = folium.Map()
    GroupSearch({'Parks': [{'label': 'Park', 'lat': 1, 'lon': 2}]},
                export_format='geojson', export_name='hits').add_to(m)
    out = m.get_root().render()
    assert 'foliumDownloadRows' in out
    assert "'hits'" in out


def test_group_search_without_export_has_no_writer():
    m = folium.Map()
    GroupSearch({'Parks': [{'label': 'Park', 'lat': 1, 'lon': 2}]}).add_to(m)
    assert 'foliumDownloadRows' not in m.get_root().render()


def test_group_search_rejects_bad_export_format():
    with pytest.raises(ValueError):
        GroupSearch({'Parks': [{'label': 'Park', 'lat': 1, 'lon': 2}]},
                    export_format='xlsx')
