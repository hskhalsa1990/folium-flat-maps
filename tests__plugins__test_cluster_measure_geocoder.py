import folium
from folium.plugins import ClusterToggle, Geocoder, MarkerCluster, MeasureDistance

import pytest


def test_cluster_toggle_calls_enable_disable():
    m = folium.Map()
    cluster = MarkerCluster()
    m.add_child(cluster)
    ClusterToggle(cluster).add_to(m)
    out = m._parent.render()
    assert '%s.disableClustering()' % cluster.get_name() in out
    assert '%s.enableClustering()' % cluster.get_name() in out


def test_measure_distance_renders():
    m = folium.Map()
    MeasureDistance().add_to(m)
    out = m._parent.render()
    assert 'map.distance(' in out
    assert 'km' in out


def test_geocoder_uses_nominatim_and_email():
    m = folium.Map()
    Geocoder(email='me@example.com').add_to(m)
    out = m._parent.render()
    assert 'nominatim.openstreetmap.org/search' in out
    assert 'me@example.com' in out


def test_geocoder_escapes_placeholder():
    m = folium.Map()
    Geocoder(placeholder="Bob's \"place\"").add_to(m)
    out = m._parent.render()
    assert 'Bob\\\'s' not in out  # must not produce broken JS
    assert 'Bob' in out
