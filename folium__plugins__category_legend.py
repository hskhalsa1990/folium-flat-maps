# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_json, js_str


class CategoryLegend(MacroElement):
    """
    Legend box for categorical markers. Each entry is a label with a colour
    swatch. A button at the top collapses and expands the box.

    Parameters
    ----------
    colors : dict of {str: str}
          label mapped to a CSS colour, e.g. {'Park': '#22c55e'}.
    title : str
          heading of the legend, default: 'Legend'
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'bottomleft'
    """

    def __init__(self, colors, title='Legend', position='bottomleft'):
        super(CategoryLegend, self).__init__()
        self._name = 'CategoryLegend'
        if not colors:
            raise ValueError('colors must contain at least one entry')
        self.colors = dict(colors)
        self.position = position
        self.title_js = js_str(title)
        self.entries_json = js_json([[k, v] for k, v in self.colors.items()])

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '6px 10px';
                box.style.font = '13px Arial, sans-serif';
                var head = L.DomUtil.create('a', '', box);
                head.href = '#';
                head.setAttribute('role', 'button');
                head.style.fontWeight = 'bold';
                head.textContent = {{this.title_js}} + ' \u25BE';
                var body = L.DomUtil.create('div', '', box);
                {{this.get_name()}}_entries = {{this.entries_json}};
                {{this.get_name()}}_entries.forEach(function (entry) {
                    var row = L.DomUtil.create('div', '', body);
                    var sw = L.DomUtil.create('span', '', row);
                    sw.style.display = 'inline-block';
                    sw.style.width = '14px';
                    sw.style.height = '14px';
                    sw.style.borderRadius = '50%';
                    sw.style.marginRight = '6px';
                    sw.style.verticalAlign = 'middle';
                    sw.style.background = entry[1];
                    row.appendChild(document.createTextNode(entry[0]));
                });
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(head, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    var hidden = body.style.display === 'none';
                    body.style.display = hidden ? '' : 'none';
                    head.textContent = {{this.title_js}} + (hidden ? ' \u25BE' : ' \u25B8');
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(CategoryLegend, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
