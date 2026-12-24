import folium
from folium.plugins import Locate


def test_locate_renders_control():
    m = folium.Map(location=[45.5236, -122.6750], zoom_start=13)
    Locate(position='topright', max_zoom=12).add_to(m)
    out = m._parent.render()
    assert 'L.control({position: \'topright\'})' in out
    assert 'maxZoom: 12' in out
    assert 'locationfound' in out


def test_locate_defaults():
    m = folium.Map(location=[0, 0])
    loc = Locate()
    loc.add_to(m)
    out = m._parent.render()
    assert 'setView: true' in out
    assert 'enableHighAccuracy: false' in out
    assert 'maxZoom: 16' in out

