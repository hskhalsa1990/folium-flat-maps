# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class Locate(MacroElement):
    """
    Adds a button that centers the map on the user's current position using
    Leaflet's built-in ``map.locate()``. No extra JavaScript library is needed.

    Parameters
    ----------
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft'
          default: 'topleft'
    set_view : bool
          zoom to the located position, default: True
    max_zoom : int
          maximum zoom when set_view is True, default: 16
    enable_high_accuracy : bool
          ask the browser for GPS-level accuracy, default: False
    title : str
          tooltip text of the button, default: 'Show my location'
    """

    def __init__(self, position='topleft', set_view=True, max_zoom=16,
                 enable_high_accuracy=False, title='Show my location'):
        super(Locate, self).__init__()
        self._name = 'Locate'
        self.position = position
        self.set_view = str(set_view).lower()
        self.max_zoom = int(max_zoom)
        self.enable_high_accuracy = str(enable_high_accuracy).lower()
        self.title = title
        self.title_js = js_str(title)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var container = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                var link = L.DomUtil.create('a', '', container);
                link.href = '#';
                link.title = {{this.title_js}};
                link.setAttribute('role', 'button');
                link.innerHTML = '&#x2316;';
                link.style.fontSize = '18px';
                L.DomEvent.disableClickPropagation(container);
                L.DomEvent.on(link, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    map.locate({
                        setView: {{this.set_view}},
                        maxZoom: {{this.max_zoom}},
                        enableHighAccuracy: {{this.enable_high_accuracy}}
                    });
                });
                return container;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});

            {{this._parent.get_name()}}.on('locationfound', function (e) {
                L.circleMarker(e.latlng, {radius: 8, color: '#2563eb',
                                          fillOpacity: 0.7}).addTo({{this._parent.get_name()}});
            });
            {{this._parent.get_name()}}.on('locationerror', function (e) {
                console.warn('Location not available: ' + e.message);
            });
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(Locate, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
