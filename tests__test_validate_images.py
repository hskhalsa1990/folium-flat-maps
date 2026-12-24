import pytest

from folium.popups import validate_images


def test_keeps_url_and_caption():
    out = validate_images([{'url': 'https://a.example/1.jpg', 'caption': 'one'}])
    assert out == [{'url': 'https://a.example/1.jpg', 'caption': 'one'}]


def test_caption_defaults_empty():
    assert validate_images([{'url': 'https://a.example/1.jpg'}])[0]['caption'] == ''


def test_rejects_empty_list():
    with pytest.raises(ValueError):
        validate_images([])


def test_rejects_missing_url():
    with pytest.raises(ValueError):
        validate_images([{'caption': 'no url'}])


@pytest.mark.parametrize('bad', ['javascript:alert(1)', 'data:text/html,x'])
def test_rejects_unsafe(bad):
    with pytest.raises(ValueError):
        validate_images([{'url': bad}])
