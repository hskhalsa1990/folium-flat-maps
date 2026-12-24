import folium
from folium.plugins import ControlPanel, Fullscreen, ImageGallery, MiniMap, ShareView

import pytest


def test_gallery_renders_images_and_buttons():
    m = folium.Map()
    ImageGallery([{'url': 'https://a.example/1.jpg', 'caption': 'Pier'}]).add_to(m)
    out = m._parent.render()
    assert 'https://a.example/1.jpg' in out
    assert 'Previous' in out and 'Next' in out


def test_gallery_rejects_unsafe_image():
    with pytest.raises(ValueError):
        ImageGallery([{'url': 'javascript:x'}])


def test_share_view_syncs_hash():
    m = folium.Map()
    ShareView(decimals=3).add_to(m)
    out = m._parent.render()
    assert 'history.replaceState' in out
    assert 'toFixed(3)' in out


def test_share_view_rejects_bad_decimals():
    with pytest.raises(ValueError):
        ShareView(decimals=12)


def test_panel_groups_minimap_and_fullscreen():
    m = folium.Map()
    mini = MiniMap()
    full = Fullscreen()
    mini.add_to(m)
    full.add_to(m)
    ControlPanel([mini, full]).add_to(m)
    out = m._parent.render()
    assert '%s_control' % mini.get_name() in out
    assert '%s_control' % full.get_name() in out
