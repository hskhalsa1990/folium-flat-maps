# -*- coding: utf-8 -*-
"""
Export marker data from Python as CSV or GeoJSON.

Map images (PNG, PDF) need a browser and are not included here.
"""

import csv
import io
import json


def _rows(points, popups=None):
    popups = list(popups) if popups is not None else [None] * len(points)
    if len(popups) != len(points):
        raise ValueError('popups must have the same length as points')
    for (lat, lon), popup in zip(points, popups):
        yield float(lat), float(lon), popup


def markers_to_csv(points, path=None, popups=None):
    """
    Write marker coordinates (and optional popup text) as CSV.

    Parameters
    ----------
    points : list of (latitude, longitude) pairs
    path : str or None
          file to write. If None, the CSV text is returned instead.
    popups : list of str, optional
          one label per point, written in a 'label' column.

    Returns
    -------
    str or None: CSV text when path is None, otherwise None.
    """
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(['latitude', 'longitude', 'label'])
    for lat, lon, label in _rows(points, popups):
        writer.writerow([lat, lon, '' if label is None else label])
    text = buf.getvalue()
    if path is None:
        return text
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    return None


def markers_to_geojson(points, path=None, popups=None, properties=None):
    """
    Write markers as a GeoJSON FeatureCollection. Coordinates are written in
    (longitude, latitude) order, as the GeoJSON spec requires.

    Parameters
    ----------
    points : list of (latitude, longitude) pairs
    path : str or None
          file to write. If None, the GeoJSON string is returned instead.
    popups : list of str, optional
          one label per point, stored in the 'label' property.
    properties : list of dict, optional
          extra properties per point, merged into each feature.

    Returns
    -------
    str or None: GeoJSON text when path is None, otherwise None.
    """
    if properties is not None and len(properties) != len(points):
        raise ValueError('properties must have the same length as points')
    features = []
    for i, (lat, lon, label) in enumerate(_rows(points, popups)):
        props = dict(properties[i]) if properties is not None else {}
        if label is not None:
            props['label'] = label
        features.append({
            'type': 'Feature',
            'geometry': {'type': 'Point', 'coordinates': [lon, lat]},
            'properties': props,
        })
    text = json.dumps({'type': 'FeatureCollection', 'features': features},
                      ensure_ascii=False, indent=2)
    if path is None:
        return text
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return None
