import folium
from folium.plugins import MarkerFilter, MiniMap, PrintView, TextSearch

import pytest


def test_minimap_pins_version():
    m = folium.Map()
    MiniMap().add_to(m)
    out = m.get_root().render()
    assert 'leaflet-minimap@3.6.1' in out
    assert 'new L.Control.MiniMap' in out


def test_text_search_embeds_items():
    m = folium.Map()
    TextSearch([{'label': 'Cafe', 'lat': 1.0, 'lon': 2.0, 'popup': 'Open'}]).add_to(m)
    out = m._parent.render()
    assert '"label": "Cafe"' in out
    assert 'flyTo' in out


def test_text_search_needs_fields():
    with pytest.raises(ValueError):
        TextSearch([{'label': 'no coords'}])


def test_marker_filter_toggles_groups():
    m = folium.Map()
    a = folium.FeatureGroup(name='A')
    b = folium.FeatureGroup(name='B')
    m.add_child(a)
    m.add_child(b)
    MarkerFilter({'Group A': a, 'Group B': b}).add_to(m)
    out = m._parent.render()
    assert 'map.removeLayer(%s)' % a.get_name() in out
    assert 'map.addLayer(%s)' % b.get_name() in out


def test_marker_filter_needs_groups():
    with pytest.raises(ValueError):
        MarkerFilter({})


def test_print_view_renders_button_and_styles():
    m = folium.Map()
    PrintView().add_to(m)
    out = m._parent.render()
    assert 'folium-print-mode' in out
    assert 'window.print()' in out
    assert 'afterprint' in out
