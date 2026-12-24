# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class MeasureArea(MacroElement):
    """
    Click-to-measure area tool. Turn it on and click the corners of a shape;
    the enclosed area is shown in square metres, or square kilometres above
    1,000,000 m2. The area is calculated on a sphere (WGS84 equatorial
    radius), so it is accurate for regions up to a few hundred kilometres
    across. Needs at least three points. No extra library is loaded.

    Parameters
    ----------
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    label : str
          button text, default: 'Area'
    export : bool
          add an Export link that downloads the polygon as GeoJSON, with
          its area in the 'area_m2' property. Default: False.
    """

    def __init__(self, position='topleft', label='Area', export=False):
        super(MeasureArea, self).__init__()
        self._name = 'MeasureArea'
        self.position = position
        self.label_js = js_str(label)
        self.export = 'true' if export else 'false'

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
                var exp = null;
                if ({{this.export}}) {
                    exp = L.DomUtil.create('a', '', box);
                    exp.href = '#';
                    exp.setAttribute('role', 'button');
                    exp.textContent = ' Export';
                }
                var readout = L.DomUtil.create('div', '', box);
                var active = false, points = [], shape = null, markers = [];

                function sphericalArea(pts) {
                    var R = 6378137, rad = Math.PI / 180, s = 0, n = pts.length;
                    for (var i = 0; i < n; i++) {
                        var p1 = pts[i], p2 = pts[(i + 1) % n];
                        s += (p2.lng - p1.lng) * rad *
                             (2 + Math.sin(p1.lat * rad) + Math.sin(p2.lat * rad));
                    }
                    return Math.abs(s * R * R / 2);
                }
                function download() {
                    if (points.length < 3) { return; }
                    var ring = points.map(function (p) { return [p.lng, p.lat]; });
                    ring.push(ring[0]);
                    var doc = {type: 'Feature',
                               geometry: {type: 'Polygon', coordinates: [ring]},
                               properties: {area_m2: Math.round(sphericalArea(points))}};
                    var blob = new Blob([JSON.stringify(doc, null, 2)],
                                        {type: 'application/geo+json'});
                    var a = document.createElement('a');
                    a.href = URL.createObjectURL(blob);
                    a.download = 'area.geojson';
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
                }
                function redraw() {
                    if (shape) { map.removeLayer(shape); }
                    if (points.length >= 3) {
                        shape = L.polygon(points, {color: '#2563eb', weight: 2});
                    } else {
                        shape = L.polyline(points, {color: '#2563eb', weight: 2});
                    }
                    shape.addTo(map);
                    if (points.length < 3) {
                        readout.textContent = 'Click at least 3 corners';
                        return;
                    }
                    var m2 = sphericalArea(points);
                    readout.textContent = m2 >= 1e6
                        ? (m2 / 1e6).toFixed(3) + ' km\u00B2'
                        : m2.toFixed(0) + ' m\u00B2';
                }

                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(toggle, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    active = !active;
                    toggle.style.fontWeight = active ? 'bold' : '';
                    map.getContainer().style.cursor = active ? 'crosshair' : '';
                });
                if (exp) {
                    L.DomEvent.on(exp, 'click', function (e) {
                        L.DomEvent.preventDefault(e);
                        download();
                    });
                }
                L.DomEvent.on(clear, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    points = [];
                    markers.forEach(function (m) { map.removeLayer(m); });
                    markers = [];
                    if (shape) { map.removeLayer(shape); shape = null; }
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
        super(MeasureArea, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
