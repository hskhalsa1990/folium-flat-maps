# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class MeasureDistance(MacroElement):
    """
    Click-to-measure tool. Turn it on, click points on the map, and the
    total path length is shown. Clear resets it. Built on Leaflet's
    map.distance(); no extra library is loaded.

    Parameters
    ----------
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    label : str
          button text, default: 'Measure'
    """

    def __init__(self, position='topleft', label='Measure'):
        super(MeasureDistance, self).__init__()
        self._name = 'MeasureDistance'
        self.position = position
        self.label_js = js_str(label)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '4px 8px';
                box.style.font = '13px Arial, sans-serif';
                var toggle = L.DomUtil.create('a', '', box);
                toggle.href = '#';
                toggle.setAttribute('role', 'button');
                toggle.textContent = {{this.label_js}};
                var clear = L.DomUtil.create('a', '', box);
                clear.href = '#';
                clear.textContent = ' Clear';
                var readout = L.DomUtil.create('div', '', box);
                var active = false, points = [], line = null, markers = [];

                function redraw() {
                    var total = 0;
                    for (var i = 1; i < points.length; i++) {
                        total += map.distance(points[i - 1], points[i]);
                    }
                    if (line) { map.removeLayer(line); }
                    line = L.polyline(points, {color: '#2563eb'}).addTo(map);
                    if (points.length < 2) {
                        readout.textContent = 'Click to add points';
                    } else if (total >= 1000) {
                        readout.textContent = (total / 1000).toFixed(2) + ' km';
                    } else {
                        readout.textContent = total.toFixed(0) + ' m';
                    }
                }

                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(toggle, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    active = !active;
                    toggle.style.fontWeight = active ? 'bold' : '';
                    map.getContainer().style.cursor = active ? 'crosshair' : '';
                });
                L.DomEvent.on(clear, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    points = [];
                    markers.forEach(function (m) { map.removeLayer(m); });
                    markers = [];
                    if (line) { map.removeLayer(line); line = null; }
                    readout.textContent = '';
                });
                map.on('click', function (e) {
                    if (!active) { return; }
                    points.push(e.latlng);
                    markers.push(L.circleMarker(e.latlng, {radius: 4}).addTo(map));
                    redraw();
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(MeasureDistance, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
