import folium
from folium.plugins import LayerOpacity

import pytest


def test_layer_opacity_renders_slider():
    m = folium.Map(location=[0, 0], zoom_start=2)
    layer = folium.TileLayer('OpenStreetMap')
    layer.add_to(m)
    LayerOpacity(layer, position='topleft', label='Fade').add_to(m)
    out = m._parent.render()
    assert "L.control({position: 'topleft'})" in out
    assert 'Fade ' in out
    assert '%s.setOpacity' % layer.get_name() in out


def test_layer_opacity_rejects_bad_initial():
    with pytest.raises(ValueError):
        LayerOpacity(folium.TileLayer('OpenStreetMap'), initial=2)
