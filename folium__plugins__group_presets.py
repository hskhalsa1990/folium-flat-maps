# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_json, js_str


class GroupPresets(MacroElement):
    """
    Buttons that show one set of layer groups and hide the rest, such as
    "Parks only". Built-in presets come from Python. Users can also save the
    current selection under a name; saved presets are kept in the browser's
    localStorage for this page's address and come back on the next visit.

    Parameters
    ----------
    groups : dict of {str: folium.FeatureGroup}
          the groups this control switches, keyed by the name shown on the
          presets.
    presets : dict of {str: list of str}, optional
          built-in presets: preset name mapped to the group names to show.
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topleft'
    storage_key : str
          localStorage key for saved presets, default: 'folium-group-presets'
    """

    def __init__(self, groups, presets=None, position='topleft',
                 storage_key='folium-group-presets'):
        super(GroupPresets, self).__init__()
        self._name = 'GroupPresets'
        if not groups:
            raise ValueError('groups must contain at least one group')
        presets = dict(presets or {})
        for preset, names in presets.items():
            missing = set(names) - set(groups)
            if missing:
                raise ValueError('preset %r names unknown groups: %s'
                                 % (preset, sorted(missing)))
        self.position = position
        self.group_rows = [(js_str(label), g.get_name()) for label, g in groups.items()]
        self.presets_json = js_json(presets)
        self.storage_key_js = js_str(storage_key)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '6px 10px';
                box.style.font = '13px Arial, sans-serif';
                L.DomEvent.disableClickPropagation(box);

                var groupMap = {};
                {% for text, var_name in this.group_rows %}
                groupMap[{{text}}] = {{var_name}};
                {% endfor %}
                var builtIn = {{this.presets_json}};
                var key = {{this.storage_key_js}};
                var saved = {};
                try { saved = JSON.parse(window.localStorage.getItem(key) || '{}'); }
                catch (err) { saved = {}; }

                function showOnly(names) {
                    Object.keys(groupMap).forEach(function (label) {
                        if (names.indexOf(label) !== -1) {
                            map.addLayer(groupMap[label]);
                        } else {
                            map.removeLayer(groupMap[label]);
                        }
                    });
                }
                function currentNames() {
                    return Object.keys(groupMap).filter(function (label) {
                        return map.hasLayer(groupMap[label]);
                    });
                }
                function button(text, onClick) {
                    var a = L.DomUtil.create('a', '', rows);
                    a.href = '#';
                    a.setAttribute('role', 'button');
                    a.style.display = 'block';
                    a.textContent = text;
                    L.DomEvent.on(a, 'click', function (e) {
                        L.DomEvent.preventDefault(e);
                        onClick();
                    });
                    return a;
                }
                function persist() {
                    try { window.localStorage.setItem(key, JSON.stringify(saved)); }
                    catch (err) { /* storage unavailable: presets last this visit only */ }
                }

                var rows = L.DomUtil.create('div', '', box);
                Object.keys(builtIn).forEach(function (name) {
                    button(name, function () { showOnly(builtIn[name]); });
                });
                Object.keys(saved).forEach(function (name) {
                    button(name, function () { showOnly(saved[name]); });
                });
                button('Show all', function () { showOnly(Object.keys(groupMap)); });
                button('Save current as...', function () {
                    var name = window.prompt('Name for this view:');
                    if (!name) { return; }
                    saved[name] = currentNames();
                    persist();
                    button(name, function () { showOnly(saved[name]); });
                });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(GroupPresets, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
