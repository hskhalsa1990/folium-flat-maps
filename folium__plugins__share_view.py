# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class ShareView(MacroElement):
    """
    Keeps the map's centre and zoom in the URL, as '#map=zoom/lat/lng', and
    opens the map at that view when the URL has one. A Copy link button puts
    the current address on the clipboard.

    The link works when the page is opened from the same address, such as a
    file you share or a page you host. The browser must allow clipboard
    access for the copy button.

    Parameters
    ----------
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    decimals : int
          decimal places for latitude and longitude in the URL, default: 4
    """

    def __init__(self, position='topleft', decimals=4):
        super(ShareView, self).__init__()
        self._name = 'ShareView'
        if not 0 <= int(decimals) <= 8:
            raise ValueError('decimals must be between 0 and 8')
        self.position = position
        self.decimals = int(decimals)
        self.copy_label_js = js_str('Copy link')
        self.copied_js = js_str('Copied')
        self.failed_js = js_str('Copy failed')

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '4px 8px';
                box.style.font = '13px Arial, sans-serif';
                var link = L.DomUtil.create('a', '', box);
                link.href = '#';
                link.setAttribute('role', 'button');
                link.textContent = {{this.copy_label_js}};
                L.DomEvent.disableClickPropagation(box);

                var pattern = /^#map=(\\d+(?:\\.\\d+)?)\\/(-?\\d+(?:\\.\\d+)?)\\/(-?\\d+(?:\\.\\d+)?)$/;
                var fromUrl = pattern.exec(window.location.hash);
                if (fromUrl) {
                    map.setView([parseFloat(fromUrl[2]), parseFloat(fromUrl[3])],
                                parseFloat(fromUrl[1]), {animate: false});
                }
                map.on('moveend', function () {
                    var c = map.getCenter();
                    var hash = '#map=' + map.getZoom() + '/' +
                               c.lat.toFixed({{this.decimals}}) + '/' +
                               c.lng.toFixed({{this.decimals}});
                    history.replaceState(null, '', hash);
                });

                L.DomEvent.on(link, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    navigator.clipboard.writeText(window.location.href).then(function () {
                        link.textContent = {{this.copied_js}};
                    }).catch(function () {
                        link.textContent = {{this.failed_js}};
                    });
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(ShareView, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
