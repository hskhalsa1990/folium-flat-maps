# -*- coding: utf-8 -*-
"""Popup HTML with an image or link, safe to pass to Marker(popup=...)."""

import html as _html
from urllib.parse import urlparse

_ALLOWED_SCHEMES = ('http', 'https')


def _safe_url(url):
    """Return url if it is a plain http(s) URL or an inline PNG/JPEG/GIF/WebP
    data URI; otherwise raise ValueError. This blocks javascript: and other
    unsafe schemes."""
    if url.startswith('data:image/'):
        if url.split(';', 1)[0] in ('data:image/png', 'data:image/jpeg',
                                    'data:image/gif', 'data:image/webp'):
            return url
        raise ValueError('unsupported image data URI')
    if urlparse(url).scheme not in _ALLOWED_SCHEMES:
        raise ValueError('only http, https or image data URIs are allowed')
    return url


def image_popup(image_url=None, text='', link_url=None, link_text='More',
                max_width=200, max_height=200):
    """
    Build popup HTML with an optional image, text and link.

    The image is scaled down to fit max_width by max_height pixels and never
    enlarged beyond its natural size.

    Parameters
    ----------
    image_url : str, optional
          http(s) URL or image data URI.
    text : str
          plain text, HTML-escaped automatically.
    link_url : str, optional
          http(s) URL to link to.
    link_text : str
          text of the link, default: 'More'
    max_width, max_height : int
          size limit for the image in pixels, default: 200

    Returns
    -------
    str: HTML for folium.Popup or Marker(popup=...).
    """
    if max_width < 1 or max_height < 1:
        raise ValueError('max_width and max_height must be positive')
    parts = ['<div style="max-width:%dpx;font:13px Arial,sans-serif;">'
             % int(max_width)]
    if image_url:
        src = _html.escape(_safe_url(image_url), quote=True)
        parts.append('<img src="%s" alt="" style="max-width:%dpx;max-height:%dpx;'
                     'width:auto;height:auto;display:block;margin-bottom:6px;">'
                     % (src, int(max_width), int(max_height)))
    if text:
        parts.append('<div>%s</div>' % _html.escape(str(text)))
    if link_url:
        href = _html.escape(_safe_url(link_url), quote=True)
        parts.append('<div><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></div>'
                     % (href, _html.escape(str(link_text))))
    parts.append('</div>')
    return ''.join(parts)


def validate_images(images):
    """
    Check a gallery list before it is embedded in a page.

    Each item must be a dict with a 'url' (http, https or image data URI) and
    an optional 'caption'. Returns a new list of {'url', 'caption'} dicts.
    """
    if not images:
        raise ValueError('images must contain at least one image')
    clean = []
    for item in images:
        if not isinstance(item, dict) or 'url' not in item:
            raise ValueError("each image needs a 'url'")
        clean.append({'url': _safe_url(str(item['url'])),
                      'caption': str(item.get('caption', ''))})
    return clean
