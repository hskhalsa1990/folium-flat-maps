# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_str


class LayerOpacity(MacroElement):
    """
    Adds a slider that changes the opacity of one tile or image layer.
    Uses plain JavaScript only, so no extra library is loaded.

    Parameters
    ----------
    layer : folium Layer with setOpacity (TileLayer, ImageOverlay, WmsTileLayer, ...)
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft', default: 'topright'
    label : str
          text shown before the slider, default: 'Opacity'
    initial : float
          starting opacity between 0 and 1, default: 1.0
    """

    def __init__(self, layer, position='topright', label='Opacity', initial=1.0):
        super(LayerOpacity, self).__init__()
        self._name = 'LayerOpacity'
        if not 0 <= float(initial) <= 1:
            raise ValueError('initial must be between 0 and 1')
        self.layer = layer
        self.position = position
        self.label = label
        self.initial = float(initial)
        self.label_js = js_str(label)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '6px 10px';
                box.style.font = '13px Arial, sans-serif';
                var text = L.DomUtil.create('label', '', box);
                text.textContent = {{this.label_js}} + ' ';
                var slider = L.DomUtil.create('input', '', box);
                slider.type = 'range';
                slider.min = 0;
                slider.max = 1;
                slider.step = 0.05;
                slider.value = {{this.initial}};
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(slider, 'input', function () {
                    {{this.layer.get_name()}}.setOpacity(parseFloat(slider.value));
                });
                {{this.layer.get_name()}}.setOpacity({{this.initial}});
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(LayerOpacity, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
