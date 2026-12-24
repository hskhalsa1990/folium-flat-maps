import pytest

from folium.popups import image_popup


def test_image_is_size_limited():
    html = image_popup('https://x.example/a.jpg', max_width=120, max_height=90)
    assert 'max-width:120px' in html
    assert 'max-height:90px' in html


def test_text_is_escaped():
    html = image_popup(text='<script>alert(1)</script>')
    assert '<script>' not in html
    assert '&lt;script&gt;' in html


def test_link_has_safe_attributes():
    html = image_popup(link_url='https://x.example/page', link_text='Read')
    assert 'rel="noopener noreferrer"' in html
    assert '>Read</a>' in html


@pytest.mark.parametrize('bad', ['javascript:alert(1)', 'data:text/html,x',
                                 'file:///etc/passwd'])
def test_unsafe_urls_rejected(bad):
    with pytest.raises(ValueError):
        image_popup(image_url=bad)
    with pytest.raises(ValueError):
        image_popup(link_url=bad)


def test_png_data_uri_allowed():
    assert 'data:image/png;base64,AAA' in image_popup(image_url='data:image/png;base64,AAA')


def test_bad_size_rejected():
    with pytest.raises(ValueError):
        image_popup(max_width=0)
