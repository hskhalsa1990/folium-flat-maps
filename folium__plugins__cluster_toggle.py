# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class ClusterToggle(MacroElement):
    """
    Adds a button that turns marker clustering on and off for a
    MarkerCluster. Clustering starts on.

    Parameters
    ----------
    cluster : folium.plugins.MarkerCluster
          the cluster group to control.
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topright'
    label : str
          button text, default: 'Cluster'
    """

    def __init__(self, cluster, position='topright', label='Cluster'):
        super(ClusterToggle, self).__init__()
        self._name = 'ClusterToggle'
        self.cluster = cluster
        self.position = position
        self.label_js = js_str(label)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                var link = L.DomUtil.create('a', '', box);
                link.href = '#';
                link.setAttribute('role', 'button');
                link.textContent = {{this.label_js}} + ': on';
                link.style.padding = '2px 8px';
                link.style.font = '13px Arial, sans-serif';
                var on = true;
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(link, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    on = !on;
                    if (on) {
                        {{this.cluster.get_name()}}.enableClustering();
                    } else {
                        {{this.cluster.get_name()}}.disableClustering();
                    }
                    link.textContent = {{this.label_js}} + (on ? ': on' : ': off');
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(ClusterToggle, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
