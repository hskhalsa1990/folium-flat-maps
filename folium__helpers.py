# -*- coding: utf-8 -*-
"""Map-side helpers: fit a map to points and add a colormap legend."""

import json

from branca.colormap import LinearColormap
from branca.element import Element

from folium.utilities import get_bounds


def fit_to_points(m, points, max_zoom=None):
    """
    Zoom and center the map so every point is visible.

    Parameters
    ----------
    m : folium.Map
    points : list of (latitude, longitude) pairs, at least one point
    max_zoom : int, optional
          do not zoom in further than this level

    Returns
    -------
    The map, so calls can be chained.
    """
    points = list(points)
    if not points:
        raise ValueError('points must contain at least one location')
    bounds = get_bounds(points)
    m.fit_bounds(bounds, max_zoom=max_zoom)
    return m


def legend_html(colormap, steps=5, position='bottomright'):
    """
    Build an HTML legend for a branca colormap.

    Parameters
    ----------
    colormap : branca ColorMap (LinearColormap, StepColormap, ...)
    steps : int
          number of labelled colour swatches, at least 2, default: 5
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft'

    Returns
    -------
    str: HTML/CSS snippet, ready for add_legend().
    """
    if steps < 2:
        raise ValueError('steps must be at least 2')
    corner = {
        'topleft': 'top:10px;left:10px;',
        'topright': 'top:10px;right:10px;',
        'bottomleft': 'bottom:10px;left:10px;',
        'bottomright': 'bottom:10px;right:10px;',
    }
    if position not in corner:
        raise ValueError('position must be one of %s' % sorted(corner))

    vmin, vmax = float(colormap.vmin), float(colormap.vmax)
    rows = []
    for i in range(steps):
        value = vmin + (vmax - vmin) * i / (steps - 1)
        color = colormap.rgba_hex_str(value)
        rows.append('<div><span style="display:inline-block;width:18px;'
                    'height:12px;background:%s;margin-right:6px;"></span>'
                    '%.4g</div>' % (color, value))
    caption = getattr(colormap, 'caption', '') or ''
    return ('<div style="position:absolute;z-index:9999;%s background:white;'
            'padding:8px 10px;border-radius:4px;font:13px Arial,sans-serif;'
            'box-shadow:0 0 4px rgba(0,0,0,0.3);">'
            '<div style="font-weight:bold;margin-bottom:4px;">%s</div>%s</div>'
            % (corner[position], caption, ''.join(rows)))


def add_legend(m, colormap, steps=5, position='bottomright'):
    """Add a colormap legend to the map and return the map."""
    m.get_root().html.add_child(Element(legend_html(colormap, steps, position)))
    return m


# Leaflet.heat's default gradient, used when a HeatMap has no gradient set.
_LEAFLET_HEAT_DEFAULT = {0.4: 'blue', 0.6: 'cyan', 0.7: 'lime', 0.8: 'yellow', 1.0: 'red'}
_NAMED_COLORS = {'blue': '#0000ff', 'cyan': '#00ffff', 'lime': '#00ff00',
                 'yellow': '#ffff00', 'red': '#ff0000', 'green': '#008000',
                 'orange': '#ffa500', 'purple': '#800080', 'white': '#ffffff',
                 'black': '#000000'}


def _hex(color):
    if color.startswith('#'):
        return color
    if color.lower() in _NAMED_COLORS:
        return _NAMED_COLORS[color.lower()]
    raise ValueError('use hex colours for heatmap legends, got %r' % color)


def heatmap_legend(heatmap, caption='Intensity', steps=5, position='bottomright'):
    """
    Build the legend HTML for a HeatMap's colour gradient. Reads the gradient
    the HeatMap was created with, or Leaflet.heat's default if none was set.
    Named colours (blue, cyan, lime, yellow, red, green, orange, purple,
    white, black) and hex codes are accepted.

    Returns the HTML string; pass it to add_heatmap_legend() or add it yourself.
    """
    raw = heatmap.gradient
    gradient = _LEAFLET_HEAT_DEFAULT if raw == 'null' else json.loads(raw)
    stops = sorted((float(k), _hex(str(v))) for k, v in gradient.items())
    colormap = LinearColormap(colors=[c for _, c in stops],
                              index=[k for k, _ in stops],
                              vmin=0, vmax=1, caption=caption)
    return legend_html(colormap, steps=steps, position=position)


def add_heatmap_legend(m, heatmap, caption='Intensity', steps=5,
                       position='bottomright'):
    """Add a colour-scale legend for a HeatMap to the map and return the map."""
    m.get_root().html.add_child(Element(
        heatmap_legend(heatmap, caption=caption, steps=steps, position=position)))
    return m
