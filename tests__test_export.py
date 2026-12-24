import csv
import io
import json

import pytest

from folium.export import markers_to_csv, markers_to_geojson


PTS = [(45.5, -122.6), (40.7, -74.0)]


def test_csv_text():
    rows = list(csv.reader(io.StringIO(markers_to_csv(PTS, popups=['a', 'b']))))
    assert rows[0] == ['latitude', 'longitude', 'label']
    assert rows[1] == ['45.5', '-122.6', 'a']
    assert len(rows) == 3


def test_csv_file(tmp_path):
    out = tmp_path / 'm.csv'
    assert markers_to_csv(PTS, path=str(out)) is None
    assert 'latitude,longitude,label' in out.read_text(encoding='utf-8')


def test_csv_popup_length_mismatch():
    with pytest.raises(ValueError):
        markers_to_csv(PTS, popups=['only one'])


def test_geojson_order_and_type():
    data = json.loads(markers_to_geojson(PTS))
    assert data['type'] == 'FeatureCollection'
    first = data['features'][0]
    assert first['geometry']['coordinates'] == [-122.6, 45.5]  # lon, lat
    assert first['geometry']['type'] == 'Point'


def test_geojson_properties_merge():
    data = json.loads(markers_to_geojson(
        PTS, popups=['x', 'y'], properties=[{'id': 1}, {'id': 2}]))
    assert data['features'][1]['properties'] == {'id': 2, 'label': 'y'}


def test_geojson_file(tmp_path):
    out = tmp_path / 'm.geojson'
    markers_to_geojson(PTS, path=str(out))
    assert json.loads(out.read_text(encoding='utf-8'))['features'][0]
