# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class MarkerExport(MacroElement):
    """
    Adds a button that downloads the markers currently inside the map view
    as CSV or GeoJSON. The browser builds the file, using the same columns
    and coordinate order as folium.export.markers_to_csv and
    markers_to_geojson. Markers inside a collapsed cluster are not visible,
    so they are not exported.

    Parameters
    ----------
    fmt : str
          'csv' or 'geojson', default: 'csv'
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topright'
    label : str
          button text, default: 'Export'
    filename : str
          download name without extension, default: 'markers'
    """

    def __init__(self, fmt='csv', position='topright', label='Export',
                 filename='markers'):
        super(MarkerExport, self).__init__()
        self._name = 'MarkerExport'
        if fmt not in ('csv', 'geojson'):
            raise ValueError("fmt must be 'csv' or 'geojson'")
        self.fmt = fmt
        self.position = position
        self.label_js = js_str(label)
        self.filename_js = js_str(filename)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                var link = L.DomUtil.create('a', '', box);
                link.href = '#';
                link.setAttribute('role', 'button');
                link.textContent = {{this.label_js}};
                link.style.padding = '2px 8px';
                link.style.font = '13px Arial, sans-serif';
                L.DomEvent.disableClickPropagation(box);

                function labelOf(marker) {
                    var popup = marker.getPopup();
                    if (!popup) { return ''; }
                    var content = popup.getContent();
                    if (typeof content !== 'string') { return ''; }
                    var tmp = document.createElement('div');
                    tmp.innerHTML = content;
                    return (tmp.textContent || '').trim();
                }
                function visibleMarkers() {
                    var bounds = map.getBounds(), out = [];
                    map.eachLayer(function (layer) {
                        if (layer instanceof L.Marker && layer.getLatLng &&
                            bounds.contains(layer.getLatLng())) {
                            out.push(layer);
                        }
                    });
                    return out;
                }
                function csvCell(v) {
                    var s = String(v);
                    return /[",\\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
                }
                function build(markers) {
                    if ('{{this.fmt}}' === 'csv') {
                        var lines = ['latitude,longitude,label'];
                        markers.forEach(function (m) {
                            var ll = m.getLatLng();
                            lines.push([ll.lat, ll.lng, csvCell(labelOf(m))].join(','));
                        });
                        return {text: lines.join('\\n'), type: 'text/csv', ext: 'csv'};
                    }
                    var features = markers.map(function (m) {
                        var ll = m.getLatLng();
                        var props = {};
                        var label = labelOf(m);
                        if (label) { props.label = label; }
                        return {type: 'Feature',
                                geometry: {type: 'Point', coordinates: [ll.lng, ll.lat]},
                                properties: props};
                    });
                    return {text: JSON.stringify({type: 'FeatureCollection',
                                                  features: features}, null, 2),
                            type: 'application/geo+json', ext: 'geojson'};
                }
                L.DomEvent.on(link, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    var out = build(visibleMarkers());
                    var blob = new Blob([out.text], {type: out.type});
                    var a = document.createElement('a');
                    a.href = URL.createObjectURL(blob);
                    a.download = {{this.filename_js}} + '.' + out.ext;
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(MarkerExport, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
