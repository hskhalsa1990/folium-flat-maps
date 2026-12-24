# -*- coding: utf-8 -*-

import html as _html

from branca.element import Figure, MacroElement

from jinja2 import Template

from branca.element import Element

from folium._export_js import EXPORT_JS
from folium._js import js_json, js_str


class GroupSearch(MacroElement):
    """
    Search box over several marker groups. Type a term and press Enter: the
    matching items from every group are listed, each with the name of the
    group it belongs to. Click a result to fly to it and open its popup.

    The items are passed in from Python, so the browser never reads marker
    HTML. Popup text is escaped as plain text.

    Parameters
    ----------
    groups : dict of {str: list of dict}
          group name mapped to its items. Each item needs 'label', 'lat' and
          'lon', and may have 'popup' (plain text shown when selected).
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    zoom : int
          zoom level used for a result, default: 15
    max_results : int
          most results listed at once, default: 8
    export_format : str, optional
          'csv' or 'geojson' to add an Export results button, default: None
    export_name : str
          download name without extension, default: 'search-results'
    clusters : dict of {str: folium.plugins.MarkerCluster}, optional
          the cluster holding each group's markers, keyed by group name. A hit
          in a clustered group expands its cluster so the marker is visible.
          Add each cluster to the map before this control.
    """

    def __init__(self, groups, position='topleft', zoom=15, max_results=8,
                 export_format=None, export_name='search-results', clusters=None):
        super(GroupSearch, self).__init__()
        self._name = 'GroupSearch'
        if not groups:
            raise ValueError('groups must contain at least one group')
        if max_results < 1:
            raise ValueError('max_results must be at least 1')
        items = []
        for group, members in groups.items():
            for item in members:
                if 'label' not in item or 'lat' not in item or 'lon' not in item:
                    raise ValueError("each item needs 'label', 'lat' and 'lon'")
                items.append({'label': str(item['label']), 'group': str(group),
                              'lat': float(item['lat']), 'lon': float(item['lon']),
                              'popup': _html.escape(str(item.get('popup', '')))})
        self.items_json = js_json(items)
        self.position = position
        self.zoom = int(zoom)
        self.max_results = int(max_results)
        self.placeholder_js = js_str('Search all groups')
        self.none_js = js_str('No matches')
        if export_format not in (None, 'csv', 'geojson'):
            raise ValueError("export_format must be None, 'csv' or 'geojson'")
        self.export_format = export_format
        self.filename_js = js_str(export_name)
        clusters = dict(clusters or {})
        unknown = set(clusters) - set(groups)
        if unknown:
            raise ValueError('clusters has groups that are not in groups: %s' % sorted(unknown))
        self.cluster_rows = [(js_str(g), c.get_name()) for g, c in clusters.items()]

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_items = {{this.items_json}};
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '4px';
                box.style.font = '13px Arial, sans-serif';
                var input = L.DomUtil.create('input', '', box);
                input.type = 'search';
                input.placeholder = {{this.placeholder_js}};
                input.style.font = '13px Arial, sans-serif';
                var list = L.DomUtil.create('div', '', box);
                list.style.maxHeight = '220px';
                list.style.overflowY = 'auto';
                var lastHits = [];
                var clusterFor = {};
                {% for g, c in this.cluster_rows %}
                clusterFor[{{g}}] = {{c}};
                {% endfor %}
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(input, 'keydown', function (e) {
                    if (e.key !== 'Enter') { return; }
                    var term = input.value.trim().toLowerCase();
                    list.textContent = '';
                    lastHits = [];
                    if (!term) { return; }
                    var hits = {{this.get_name()}}_items.filter(function (it) {
                        return it.label.toLowerCase().indexOf(term) !== -1;
                    }).slice(0, {{this.max_results}});
                    lastHits = hits;
                    if (!hits.length) {
                        var none = L.DomUtil.create('div', '', list);
                        none.textContent = {{this.none_js}};
                        return;
                    }
                    hits.forEach(function (it) {
                        var row = L.DomUtil.create('a', '', list);
                        row.href = '#';
                        row.style.display = 'block';
                        row.textContent = it.label + '  (' + it.group + ')';
                        L.DomEvent.on(row, 'click', function (ev) {
                            L.DomEvent.preventDefault(ev);
                            var cl = clusterFor[it.group];
                            var hit = cl ? cl.getLayers().filter(function (l) {
                                return l.getLatLng && l.getLatLng().lat === it.lat &&
                                       l.getLatLng().lng === it.lon;
                            })[0] : null;
                            if (hit) {
                                cl.zoomToShowLayer(hit, function () { hit.openPopup(); });
                                return;
                            }
                            map.flyTo([it.lat, it.lon], {{this.zoom}});
                            if (it.popup) {
                                L.popup().setLatLng([it.lat, it.lon])
                                    .setContent(it.popup).openOn(map);
                            }
                        });
                    });
                });
                {% if this.export_format %}
                var exp = L.DomUtil.create('a', '', box);
                exp.href = '#';
                exp.setAttribute('role', 'button');
                exp.style.display = 'block';
                exp.textContent = 'Export results';
                L.DomEvent.on(exp, 'click', function (ev) {
                    L.DomEvent.preventDefault(ev);
                    foliumDownloadRows(lastHits, '{{this.export_format}}', {{this.filename_js}});
                });
                {% endif %}
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(GroupSearch, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
        if self.export_format:
            figure.script.add_child(Element(EXPORT_JS), name='folium-export-js')
