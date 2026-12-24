# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class ClusterGroups(MacroElement):
    """
    One checkbox per marker cluster. Each checkbox turns clustering on or off
    for its own MarkerCluster, so some groups can be clustered while others
    show every marker. All clusters start clustered.

    Parameters
    ----------
    clusters : dict of {str: folium.plugins.MarkerCluster}
          the label shown next to each checkbox, mapped to its cluster.
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topright'
    """

    def __init__(self, clusters, position='topright'):
        super(ClusterGroups, self).__init__()
        self._name = 'ClusterGroups'
        if not clusters:
            raise ValueError('clusters must contain at least one cluster')
        self.position = position
        self.rows = [(js_str(label), cluster.get_name())
                     for label, cluster in clusters.items()]

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '6px 10px';
                box.style.font = '13px Arial, sans-serif';
                L.DomEvent.disableClickPropagation(box);
                {% for text, cluster_name in this.rows %}
                (function () {
                    var row = L.DomUtil.create('label', '', box);
                    row.style.display = 'block';
                    var check = L.DomUtil.create('input', '', row);
                    check.type = 'checkbox';
                    check.checked = true;
                    row.appendChild(document.createTextNode(' ' + {{text}}));
                    L.DomEvent.on(check, 'change', function () {
                        if (check.checked) {
                            {{cluster_name}}.enableClustering();
                        } else {
                            {{cluster_name}}.disableClustering();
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
        super(ClusterGroups, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
