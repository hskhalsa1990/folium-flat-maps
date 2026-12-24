# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class HeatMapSliders(MacroElement):
    """
    Adds sliders that change the radius and blur of an existing HeatMap.
    Uses Leaflet.heat's setOptions() and redraw(), so no extra library is
    loaded. Must be added to a map that already contains the HeatMap.

    Parameters
    ----------
    heatmap : folium.plugins.HeatMap
    radius : int
          starting radius in pixels, default: 25
    blur : int
          starting blur in pixels, default: 15
    radius_range : tuple of (min, max), default: (5, 60)
    blur_range : tuple of (min, max), default: (1, 40)
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'topright'
    """

    def __init__(self, heatmap, radius=25, blur=15, radius_range=(5, 60),
                 blur_range=(1, 40), position='topright'):
        super(HeatMapSliders, self).__init__()
        self._name = 'HeatMapSliders'
        if not (radius_range[0] <= radius <= radius_range[1]):
            raise ValueError('radius must lie within radius_range')
        if not (blur_range[0] <= blur <= blur_range[1]):
            raise ValueError('blur must lie within blur_range')
        self.heatmap = heatmap
        self.radius = int(radius)
        self.blur = int(blur)
        self.radius_range = [int(v) for v in radius_range]
        self.blur_range = [int(v) for v in blur_range]
        self.position = position
        self.radius_label = js_str('Radius')
        self.blur_label = js_str('Blur')

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '6px 10px';
                box.style.font = '13px Arial, sans-serif';
                L.DomEvent.disableClickPropagation(box);
                function slider(labelText, min, max, start, onChange) {
                    var row = L.DomUtil.create('label', '', box);
                    row.style.display = 'block';
                    row.appendChild(document.createTextNode(labelText + ' '));
                    var input = L.DomUtil.create('input', '', row);
                    input.type = 'range';
                    input.min = min;
                    input.max = max;
                    input.value = start;
                    L.DomEvent.on(input, 'input', function () {
                        onChange(parseFloat(input.value));
                    });
                }
                var state = {radius: {{this.radius}}, blur: {{this.blur}}};
                function apply() {
                    {{this.heatmap.get_name()}}.setOptions({radius: state.radius, blur: state.blur});
                    {{this.heatmap.get_name()}}.redraw();
                }
                slider({{this.radius_label}}, {{this.radius_range[0]}}, {{this.radius_range[1]}},
                       {{this.radius}}, function (v) { state.radius = v; apply(); });
                slider({{this.blur_label}}, {{this.blur_range[0]}}, {{this.blur_range[1]}},
                       {{this.blur}}, function (v) { state.blur = v; apply(); });
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(HeatMapSliders, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
