import folium
from folium import add_heatmap_legend, heatmap_legend
from folium.plugins import GroupSearch, HeatMap, RouteTool

import pytest


def test_route_tool_directions_panel_on_by_default():
    m = folium.Map()
    RouteTool().add_to(m)
    out = m.get_root().render()
    assert "routesfound" in out
    assert "show: !true" in out


def test_route_tool_directions_can_be_turned_off():
    m = folium.Map()
    RouteTool(directions=False).add_to(m)
    assert "show: !false" in m.get_root().render()


def test_heatmap_legend_default_gradient():
    hm = HeatMap([[45.0, -122.0, 1.0]])
    html = heatmap_legend(hm, caption='Density')
    assert 'Density' in html
    assert html.count('display:inline-block') == 5


def test_heatmap_legend_custom_gradient_named_colours():
    hm = HeatMap([[45.0, -122.0, 1.0]], gradient={0.2: 'green', 1: '#ff0000'})
    html = heatmap_legend(hm, steps=3)
    assert '#008000' in html and '#ff0000' in html


def test_heatmap_legend_rejects_unknown_colour():
    hm = HeatMap([[45.0, -122.0, 1.0]], gradient={0.5: 'chartreuse-ish', 1: 'red'})
    with pytest.raises(ValueError):
        heatmap_legend(hm)


def test_add_heatmap_legend_renders():
    m = folium.Map()
    hm = HeatMap([[45.0, -122.0, 1.0]])
    hm.add_to(m)
    add_heatmap_legend(m, hm)
    assert 'Intensity' in m.get_root().render()


def test_group_search_lists_group_names():
    m = folium.Map()
    GroupSearch({'Parks': [{'label': 'Central Park', 'lat': 40.78, 'lon': -73.96}],
                 'Cafes': [{'label': "Bob's cafe", 'lat': 40.7, 'lon': -74.0,
                            'popup': '<b>open</b>'}]}).add_to(m)
    out = m._parent.render()
    assert '"group": "Parks"' in out
    assert '&lt;b&gt;open&lt;/b&gt;' in out  # popup is escaped


def test_group_search_validates_items():
    with pytest.raises(ValueError):
        GroupSearch({'Parks': [{'label': 'no coords'}]})
    with pytest.raises(ValueError):
        GroupSearch({})
