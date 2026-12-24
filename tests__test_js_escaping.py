import json

from folium._js import js_json, js_str


def test_quote_is_escaped_and_parses():
    label = 'Bob\'s "cafe"'
    literal = js_str(label)
    assert json.loads(literal) == label


def test_script_tag_cannot_break_out():
    literal = js_str('</script><b>x</b>')
    assert '<' not in literal and '>' not in literal
    assert json.loads(literal) == '</script><b>x</b>'


def test_ampersand_escaped():
    assert '&' not in js_str('a&b')


def test_js_json_round_trips_items():
    items = [{'label': "it's", 'lat': 1.5, 'lon': 2.5}]
    assert json.loads(js_json(items)) == items
