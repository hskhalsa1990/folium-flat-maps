import folium
from folium.plugins import (CategoryLegend, HeatMap, HeatMapSliders,
                            MarkerExport, RouteTool)

import pytest


def test_category_legend_lists_entries():
    m = folium.Map()
    CategoryLegend({'Park': '#22c55e', "Cafe's": '#f59e0b'}, title='Places').add_to(m)
    out = m._parent.render()
    assert '"Park"' in out
    assert "Cafe's" in out
    assert 'Places' in out


def test_category_legend_needs_entries():
    with pytest.raises(ValueError):
        CategoryLegend({})


def test_heatmap_sliders_set_options():
    m = folium.Map()
    hm = HeatMap([[45.0, -122.0, 1.0]])
    hm.add_to(m)
    HeatMapSliders(hm, radius=25, blur=15).add_to(m)
    out = m._parent.render()
    assert '%s.setOptions' % hm.get_name() in out
    assert '%s.redraw()' % hm.get_name() in out


def test_heatmap_sliders_reject_out_of_range():
    hm = HeatMap([[0, 0, 1]])
    with pytest.raises(ValueError):
        HeatMapSliders(hm, radius=500)


def test_route_tool_pins_routing_machine():
    m = folium.Map()
    RouteTool().add_to(m)
    out = m.get_root().render()
    assert 'leaflet-routing-machine@3.2.12' in out
    assert 'L.Routing.control' in out


def test_route_tool_custom_router_is_escaped():
    m = folium.Map()
    RouteTool(router_url='https://r.example.com/route/v1').add_to(m)
    assert 'https://r.example.com/route/v1' in m._parent.render()


def test_marker_export_rejects_bad_format():
    with pytest.raises(ValueError):
        MarkerExport(fmt='xlsx')


def test_marker_export_renders_both_formats():
    m = folium.Map()
    MarkerExport(fmt='geojson', filename='pins').add_to(m)
    out = m._parent.render()
    assert 'geo+json' in out
    assert "'pins'" in out
