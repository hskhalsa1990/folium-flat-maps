# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class MarkerFilter(MacroElement):
    """
    Adds a checkbox per marker group. Unchecking a group hides its markers;
    checking it shows them again. All groups start visible.

    Parameters
    ----------
    groups : dict of {str: folium.FeatureGroup}
          the label shown next to each checkbox, mapped to its group.
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topright'
    """

    def __init__(self, groups, position='topright'):
        super(MarkerFilter, self).__init__()
        self._name = 'MarkerFilter'
        if not groups:
            raise ValueError('groups must contain at least one group')
        self.groups = dict(groups)
        self.position = position
        self.rows = [(js_str(label), group) for label, group in self.groups.items()]

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '6px 10px';
                box.style.font = '13px Arial, sans-serif';
                L.DomEvent.disableClickPropagation(box);
                {% for text, group in this.rows %}
                (function () {
                    var row = L.DomUtil.create('label', '', box);
                    row.style.display = 'block';
                    var check = L.DomUtil.create('input', '', row);
                    check.type = 'checkbox';
                    check.checked = true;
                    row.appendChild(document.createTextNode(' ' + {{text}}));
                    L.DomEvent.on(check, 'change', function () {
                        if (check.checked) {
                            map.addLayer({{group.get_name()}});
                        } else {
                            map.removeLayer({{group.get_name()}});
                        }
                    });
                })();
                {% endfor %}
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(MarkerFilter, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
