# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str

NOMINATIM_URL = 'https://nominatim.openstreetmap.org/search'


class Geocoder(MacroElement):
    """
    Adds a search box that looks up a place name with the OpenStreetMap
    Nominatim service, drops a marker on the best match and zooms to it.

    Usage policy: Nominatim allows at most one request per second, and
    requires an identifying contact. Searches run only when the user presses
    Enter, and ``email`` is sent with each request. Do not use this for
    heavy or automated geocoding; use a dedicated geocoding service instead.
    See https://operations.osmfoundation.org/policies/nominatim/

    Parameters
    ----------
    email : str, optional
          contact address sent with each request, as Nominatim asks.
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    zoom : int
          zoom level after a match, default: 14
    placeholder : str
          hint text, default: 'Find a place'
    """

    def __init__(self, email=None, position='topleft', zoom=14,
                 placeholder='Find a place'):
        super(Geocoder, self).__init__()
        self._name = 'Geocoder'
        self.email = email
        self.position = position
        self.zoom = int(zoom)
        self.placeholder_js = js_str(placeholder)
        self.url_js = js_str(NOMINATIM_URL)
        self.email_js = js_str(email or '')

        self._template = Template("""
        {% macro script(this, kwargs) %}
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
                    var term = input.value.trim();
                    if (!term) { return; }
                    var url = {{this.url_js}} + '?format=json&limit=1&q=' +
                              encodeURIComponent(term);
                    var email = {{this.email_js}};
                    if (email) { url += '&email=' + encodeURIComponent(email); }
                    fetch(url).then(function (r) { return r.json(); }).then(function (hits) {
                        if (!hits.length) {
                            input.style.background = '#fee2e2';
                            return;
                        }
                        input.style.background = '';
                        var lat = parseFloat(hits[0].lat), lon = parseFloat(hits[0].lon);
                        L.marker([lat, lon]).addTo(map)
                            .bindPopup(hits[0].display_name).openPopup();
                        map.flyTo([lat, lon], {{this.zoom}});
                    }).catch(function () {
                        input.style.background = '#fee2e2';
                    });
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(Geocoder, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
