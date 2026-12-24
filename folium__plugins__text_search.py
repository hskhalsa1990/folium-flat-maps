# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_json, js_str


class TextSearch(MacroElement):
    """
    Adds a search box. Typing a term moves the map to the first item whose
    label contains it and opens that item's popup.

    The searchable items are passed in from Python, so the browser does not
    need to read popup HTML. No extra library is loaded.

    Parameters
    ----------
    items : list of dict
          each dict has 'label', 'lat' and 'lon', and may have 'popup'
          (text shown when the item is found).
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    zoom : int
          zoom level used when a match is found, default: 15
    placeholder : str
          hint text inside the search box, default: 'Search'
    """

    def __init__(self, items, position='topleft', zoom=15, placeholder='Search'):
        super(TextSearch, self).__init__()
        self._name = 'TextSearch'
        self.items = [dict(item) for item in items]
        for item in self.items:
            if 'label' not in item or 'lat' not in item or 'lon' not in item:
                raise ValueError("each item needs 'label', 'lat' and 'lon'")
        self.position = position
        self.zoom = int(zoom)
        self.placeholder = placeholder
        self.placeholder_js = js_str(placeholder)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_items = {{this.items_json}};
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '4px';
                var input = L.DomUtil.create('input', '', box);
                input.type = 'search';
                input.placeholder = {{this.placeholder_js}};
                input.style.font = '13px Arial, sans-serif';
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(input, 'keydown', function (e) {
                    if (e.key !== 'Enter') { return; }
                    var term = input.value.trim().toLowerCase();
                    if (!term) { return; }
                    var found = {{this.get_name()}}_items.filter(function (it) {
                        return it.label.toLowerCase().indexOf(term) !== -1;
                    })[0];
                    if (!found) {
                        input.style.background = '#fee2e2';
                        return;
                    }
                    input.style.background = '';
                    map.flyTo([found.lat, found.lon], {{this.zoom}});
                    if (found.popup) {
                        L.popup().setLatLng([found.lat, found.lon])
                            .setContent(found.popup).openOn(map);
                    }
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    @property
    def items_json(self):
        return js_json(self.items)

    def render(self, **kwargs):
        super(TextSearch, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
