# -*- coding: utf-8 -*-

from branca.element import CssLink, Figure, JavascriptLink, MacroElement

from jinja2 import Template

from folium._js import js_str

# Leaflet Routing Machine, pinned to an exact version.
LRM_JS = 'https://cdn.jsdelivr.net/npm/leaflet-routing-machine@3.2.12/dist/leaflet-routing-machine.js'
LRM_CSS = 'https://cdn.jsdelivr.net/npm/leaflet-routing-machine@3.2.12/dist/leaflet-routing-machine.css'


class RouteTool(MacroElement):
    """
    Click two points on the map to draw a route between them, using Leaflet
    Routing Machine 3.2.12 with its default OSRM router.

    The default router is the public OSRM demo server, which is for testing
    only and may be rate limited. For production, pass a router URL that you
    host or pay for via ``router_url``.

    Parameters
    ----------
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    router_url : str, optional
          base URL of an OSRM-compatible routing service,
          e.g. 'https://router.example.com/route/v1'. Default: OSRM demo.
    directions : bool
          show the turn-by-turn instructions in a scrolling panel under the
          buttons, instead of Routing Machine's own itinerary. Default: True.
    """

    def __init__(self, position='topleft', router_url=None, directions=True):
        super(RouteTool, self).__init__()
        self._name = 'RouteTool'
        self.position = position
        self.directions = 'true' if directions else 'false'
        self.router_url_js = 'null' if router_url is None else js_str(router_url)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '4px 8px';
                box.style.font = '13px Arial, sans-serif';
                var start = L.DomUtil.create('a', '', box);
                start.href = '#';
                start.setAttribute('role', 'button');
                start.textContent = 'Route';
                var clear = L.DomUtil.create('a', '', box);
                clear.href = '#';
                clear.textContent = ' Clear';
                var panel = null;
                if ({{this.directions}}) {
                    panel = L.DomUtil.create('div', '', box);
                    panel.style.maxHeight = '200px';
                    panel.style.overflowY = 'auto';
                    panel.style.marginTop = '4px';
                }
                var points = [], routing = null;
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(clear, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    points = [];
                    if (routing) { map.removeControl(routing); routing = null; }
                    if (panel) { panel.textContent = ''; }
                });
                L.DomEvent.on(start, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    start.style.fontWeight = 'bold';
                    map.getContainer().style.cursor = 'crosshair';
                });
                map.on('click', function (e) {
                    if (start.style.fontWeight !== 'bold') { return; }
                    points.push(e.latlng);
                    if (points.length === 2) {
                        var opts = {waypoints: points, routeWhileDragging: false,
                                    addWaypoints: false, show: !{{this.directions}}};
                        if ({{this.router_url_js}}) {
                            opts.router = L.Routing.osrmv1({serviceUrl: {{this.router_url_js}}});
                        }
                        routing = L.Routing.control(opts).addTo(map);
                        if (panel) {
                            routing.on('routesfound', function (ev) {
                                panel.textContent = '';
                                ev.routes[0].instructions.forEach(function (step, i) {
                                    var row = L.DomUtil.create('div', '', panel);
                                    row.textContent = (i + 1) + '. ' + step.text +
                                        ' (' + Math.round(step.distance) + ' m)';
                                });
                            });
                        }
                        start.style.fontWeight = '';
                        map.getContainer().style.cursor = '';
                        points = [];
                    }
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(RouteTool, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
        figure.header.add_child(JavascriptLink(LRM_JS), name='leaflet-routing-machine.js')
        figure.header.add_child(CssLink(LRM_CSS), name='leaflet-routing-machine.css')
