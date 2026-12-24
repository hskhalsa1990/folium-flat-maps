# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class ControlPanel(MacroElement):
    """
    Groups several controls into one collapsible panel.

    Each control is moved into the panel after it is added. Only plugins
    that create a named control can be grouped: all plugins in this package,
    including MiniMap and Fullscreen. Add ControlPanel to the map after the controls it groups.

    Parameters
    ----------
    controls : list of MacroElement
          plugin objects already added to the map.
    title : str
          heading of the panel, default: 'Controls'
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topright'
    """

    def __init__(self, controls, title='Controls', position='topright'):
        super(ControlPanel, self).__init__()
        self._name = 'ControlPanel'
        if not controls:
            raise ValueError('controls must contain at least one control')
        self.control_names = [c.get_name() + '_control' for c in controls]
        self.position = position
        self.title_js = js_str(title)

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
                body.style.marginTop = '4px';
                {% for name in this.control_names %}
                (function () {
                    var c = {{name}};
                    if (c && c.getContainer) {
                        var el = c.getContainer();
                        el.style.boxShadow = 'none';
                        el.style.border = 'none';
                        el.style.margin = '4px 0';
                        body.appendChild(el);
                    }
                })();
                {% endfor %}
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
        super(ControlPanel, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
