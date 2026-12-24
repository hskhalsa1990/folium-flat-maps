# -*- coding: utf-8 -*-

from branca.element import CssLink, Figure, JavascriptLink, MacroElement

from jinja2 import Template

# Leaflet.MiniMap, pinned to an exact version.
MINIMAP_JS = 'https://cdn.jsdelivr.net/npm/leaflet-minimap@3.6.1/dist/Control.MiniMap.min.js'
MINIMAP_CSS = 'https://cdn.jsdelivr.net/npm/leaflet-minimap@3.6.1/dist/Control.MiniMap.min.css'


class MiniMap(MacroElement):
    """
    Adds a small overview map in a corner of the main map.

    Parameters
    ----------
    tile_url : str
          tile URL template for the overview map,
          default: OpenStreetMap
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'bottomright'
    width, height : int
          size of the overview map in pixels, default: 150
    zoom_level_offset : int
          overview zoom relative to the main map (negative = zoomed out),
          default: -5
    toggle_display : bool
          show a button that collapses the overview, default: True
    """

    def __init__(self, tile_url='https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
                 position='bottomright', width=150, height=150,
                 zoom_level_offset=-5, toggle_display=True):
        super(MiniMap, self).__init__()
        self._name = 'MiniMap'
        self.tile_url = tile_url
        self.position = position
        self.width = int(width)
        self.height = int(height)
        self.zoom_level_offset = int(zoom_level_offset)
        self.toggle_display = str(toggle_display).lower()

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_layer = L.tileLayer('{{this.tile_url}}');
            var {{this.get_name()}}_control = new L.Control.MiniMap({{this.get_name()}}_layer, {
                position: '{{this.position}}',
                width: {{this.width}},
                height: {{this.height}},
                zoomLevelOffset: {{this.zoom_level_offset}},
                toggleDisplay: {{this.toggle_display}}
            }).addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(MiniMap, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
        figure.header.add_child(JavascriptLink(MINIMAP_JS), name='Control.MiniMap.js')
        figure.header.add_child(CssLink(MINIMAP_CSS), name='Control.MiniMap.css')
