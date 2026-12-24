"""Load maps that use each plugin in headless Chromium and fail on any
JavaScript error. Run with: pytest tests/browser -m browser"""

import pathlib

import pytest

import folium
from folium.plugins import (CategoryLegend, ClusterToggle, ControlPanel,
                            Fullscreen, Geocoder, HeatMap, HeatMapSliders,
                            ImageGallery, LayerOpacity, Locate, MarkerCluster,
                            MarkerExport, MarkerFilter, MeasureDistance, MiniMap,
                            PrintView, RouteTool, ShareView, TextSearch)

pytestmark = pytest.mark.browser


def _write(map_obj, tmp_path):
    out = pathlib.Path(tmp_path) / 'map.html'
    map_obj.save(str(out))
    return out.as_uri()


def _check(page, uri):
    page.goto(uri)
    page.wait_for_load_state('load')
    page.wait_for_timeout(500)
    assert page.errors == [], '\n'.join(page.errors)


def test_plain_map_loads(browser_page, tmp_path):
    m = folium.Map(location=[45.5, -122.6], zoom_start=12)
    folium.Marker([45.5, -122.6], popup='Portland').add_to(m)
    _check(browser_page, _write(m, tmp_path))


def test_every_new_plugin_loads(browser_page, tmp_path):
    m = folium.Map(location=[45.5, -122.6], zoom_start=12)
    cluster = MarkerCluster()
    m.add_child(cluster)
    folium.Marker([45.5, -122.6], popup='A').add_to(cluster)
    group_a = folium.FeatureGroup(name='A').add_to(m)
    folium.Marker([45.51, -122.61]).add_to(group_a)
    hm = HeatMap([[45.5, -122.6, 1.0]]).add_to(m)

    layer = folium.TileLayer('OpenStreetMap').add_to(m)
    controls = [
        CategoryLegend({'Park': '#22c55e', "Cafe's \"best\"": '#f59e0b'}),
        ClusterToggle(cluster),
        MeasureDistance(),
        Geocoder(email='test@example.com'),
        LayerOpacity(layer),
        MarkerFilter({'Group A': group_a}),
        PrintView(),
        TextSearch([{'label': "Bob's </script> cafe", 'lat': 45.5, 'lon': -122.6}]),
        Locate(),
        MarkerExport(fmt='csv'),
        RouteTool(),
        HeatMapSliders(hm),
        MiniMap(),
        Fullscreen(),
        ImageGallery([{'url': 'https://example.com/a.jpg', 'caption': "Bob's </script>"}]),
        ShareView(),
    ]
    for c in controls:
        c.add_to(m)
    ControlPanel([c for c in controls if c.__class__.__name__ in (
        'CategoryLegend', 'ClusterToggle', 'MeasureDistance', 'Geocoder',
        'MiniMap', 'Fullscreen')]).add_to(m)
    _check(browser_page, _write(m, tmp_path))


def test_error_capture_works(browser_page, tmp_path):
    """Guards the harness itself: a broken script must be reported."""
    page = browser_page
    bad = pathlib.Path(tmp_path) / 'bad.html'
    bad.write_text('<html><body><script>throw new Error("boom");</script>'
                   '</body></html>', encoding='utf-8')
    page.goto(bad.as_uri())
    page.wait_for_timeout(200)
    assert any('boom' in e for e in page.errors)
    page.errors.clear()
