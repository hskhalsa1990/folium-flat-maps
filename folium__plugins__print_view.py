# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class PrintView(MacroElement):
    """
    Adds a button that prepares the map for printing: it hides the map
    controls, enlarges the map to the full page, opens the print dialog,
    then restores the normal view.

    Parameters
    ----------
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topright'
    title : str
          tooltip of the button, default: 'Print view'
    """

    def __init__(self, position='topright', title='Print view'):
        super(PrintView, self).__init__()
        self._name = 'PrintView'
        self.position = position
        self.title = title
        self.title_js = js_str(title)

        self._template = Template("""
        {% macro header(this, kwargs) %}
            <style>
                body.folium-print-mode .leaflet-control-container { display: none !important; }
                body.folium-print-mode .folium-map-fill {
                    position: fixed !important; top: 0; left: 0;
                    width: 100vw !important; height: 100vh !important; z-index: 9999;
                }
                @media print {
                    .leaflet-control-container { display: none !important; }
                }
            </style>
        {% endmacro %}
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var container = map.getContainer();
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                var link = L.DomUtil.create('a', '', box);
                link.href = '#';
                link.title = {{this.title_js}};
                link.setAttribute('role', 'button');
                link.innerHTML = '&#x1F5B6;';
                link.style.fontSize = '16px';
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(link, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    container.classList.add('folium-map-fill');
                    document.body.classList.add('folium-print-mode');
                    map.invalidateSize();
                    window.addEventListener('afterprint', function restore() {
                        container.classList.remove('folium-map-fill');
                        document.body.classList.remove('folium-print-mode');
                        map.invalidateSize();
                        window.removeEventListener('afterprint', restore);
                    });
                    window.print();
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(PrintView, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
