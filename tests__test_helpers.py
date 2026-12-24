import folium
import pytest
from branca.colormap import LinearColormap

from folium import add_legend, fit_to_points
from folium.helpers import legend_html


def test_fit_to_points_sets_bounds():
    m = folium.Map()
    fit_to_points(m, [(45.0, -122.0), (46.0, -121.0)], max_zoom=12)
    out = m._parent.render()
    assert 'fitBounds' in out
    assert '45.0' in out and '46.0' in out


def test_fit_to_points_requires_points():
    with pytest.raises(ValueError):
        fit_to_points(folium.Map(), [])


def test_legend_has_steps_and_caption():
    cmap = LinearColormap(['blue', 'red'], vmin=0, vmax=10, caption='Temp')
    html = legend_html(cmap, steps=3)
    assert 'Temp' in html
    assert html.count('display:inline-block') == 3


def test_legend_rejects_bad_position():
    cmap = LinearColormap(['blue', 'red'], vmin=0, vmax=10)
    with pytest.raises(ValueError):
        legend_html(cmap, position='middle')


def test_add_legend_renders():
    m = folium.Map()
    add_legend(m, LinearColormap(['blue', 'red'], vmin=0, vmax=1))
    assert 'inline-block' in m._parent.render()
