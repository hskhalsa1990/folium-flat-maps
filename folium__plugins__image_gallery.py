# -*- coding: utf-8 -*-

from branca.element import Figure, MacroElement

from jinja2 import Template

from folium._js import js_json, js_str
from folium.popups import validate_images


class ImageGallery(MacroElement):
    """
    Map control that shows a list of images one at a time, with Previous and
    Next buttons. Images are checked in Python: only http, https and image
    data URIs are allowed.

    Parameters
    ----------
    images : list of dict
          each dict has 'url' and an optional 'caption'.
    position : str
          'topleft', 'topright', 'bottomright' or 'bottomleft',
          default: 'bottomright'
    max_width, max_height : int
          size limit for each image in pixels, default: 220 and 180
    """

    def __init__(self, images, position='bottomright', max_width=220,
                 max_height=180):
        super(ImageGallery, self).__init__()
        self._name = 'ImageGallery'
        if max_width < 1 or max_height < 1:
            raise ValueError('max_width and max_height must be positive')
        self.images_json = js_json(validate_images(images))
        self.position = position
        self.max_width = int(max_width)
        self.max_height = int(max_height)

        self._template = Template("""
        {% macro script(this, kwargs) %}
            var {{this.get_name()}}_control = L.control({position: '{{this.position}}'});
            {{this.get_name()}}_control.onAdd = function (map) {
                var images = {{this.images_json}};
                var at = 0;
                var box = L.DomUtil.create('div', 'leaflet-bar leaflet-control');
                box.style.background = 'white';
                box.style.padding = '6px';
                box.style.font = '13px Arial, sans-serif';
                box.style.maxWidth = '{{this.max_width}}px';
                var img = L.DomUtil.create('img', '', box);
                img.alt = '';
                img.style.display = 'block';
                img.style.maxWidth = '{{this.max_width}}px';
                img.style.maxHeight = '{{this.max_height}}px';
                img.style.margin = '0 auto 4px';
                var caption = L.DomUtil.create('div', '', box);
                var nav = L.DomUtil.create('div', '', box);
                nav.style.textAlign = 'center';
                var prev = L.DomUtil.create('a', '', nav);
                prev.href = '#';
                prev.setAttribute('role', 'button');
                prev.textContent = '\u2039 Previous';
                var count = L.DomUtil.create('span', '', nav);
                count.style.margin = '0 8px';
                var next = L.DomUtil.create('a', '', nav);
                next.href = '#';
                next.setAttribute('role', 'button');
                next.textContent = 'Next \u203A';
                function show() {
                    img.src = images[at].url;
                    caption.textContent = images[at].caption;
                    count.textContent = (at + 1) + ' / ' + images.length;
                }
                L.DomEvent.disableClickPropagation(box);
                L.DomEvent.on(prev, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    at = (at - 1 + images.length) % images.length;
                    show();
                });
                L.DomEvent.on(next, 'click', function (e) {
                    L.DomEvent.preventDefault(e);
                    at = (at + 1) % images.length;
                    show();
                });
                show();
                return box;
            };
            {{this.get_name()}}_control.addTo({{this._parent.get_name()}});
        {% endmacro %}
        """)  # noqa

    def render(self, **kwargs):
        super(ImageGallery, self).render()

        figure = self.get_root()
        assert isinstance(figure, Figure), ('You cannot render this Element '
                                            'if it is not in a Figure.')
