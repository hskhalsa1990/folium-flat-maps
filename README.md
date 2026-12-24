# folium (flat edition)

Python data, Leaflet.js maps. Manipulate your data in Python, then visualise it on an interactive Leaflet map.

> Based on [python-visualization/folium](https://github.com/python-visualization/folium) by Rob Story and contributors, MIT License (see [LICENSE.txt](LICENSE.txt)). This copy is reorganised into a single folder.

## Run it

Requires Python 3.10+.

```bash
python restore.py
cd build_tree
pip install .
```

```python
import folium

m = folium.Map(location=[30.9010, 75.8573], zoom_start=12)
folium.Marker([30.9010, 75.8573], popup="Ludhiana").add_to(m)
m.save("map.html")
```

Files are named `folder__file`; `flat_manifest.json` records each original path.

## Diagrams

### How folium works

![How folium works](docs___static__architecture_dark.svg)

### 3D processing pipeline

![3D processing pipeline](docs___static__3d__diagram_3d_pipeline.png)

### Pipeline, 360° view

![Pipeline, 360° view](docs___static__rotation__pipeline_360.gif)

### Module metrics in 3D

![Module metrics in 3D](docs___static__3d__chart_3d_module_metrics.png)

### 3D scatter graph

![3D scatter graph](docs___static__3d__graph_3d_scatter.png)

### 3D graph, 360° view

![3D graph, 360° view](docs___static__3d__graph_3d_360.gif)

### Lines of code per module

![Lines of code per module](docs___static__module_size_3d_dark.png)

### Module size, 360° view

![Module size, 360° view](docs___static__rotation__module_size_360.gif)

## Release history

See [CHANGES.txt](CHANGES.txt).
