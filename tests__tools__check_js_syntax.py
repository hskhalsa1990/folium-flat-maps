"""Render every plugin script block and run `node --check` on it.

Needs Node.js and Jinja2. Does NOT need branca: the branca classes are stubbed,
so this checks JavaScript syntax only, not Leaflet behaviour. Run: python tests/tools/check_js_syntax.py
"""
import importlib.util, sys, types, pathlib, subprocess, glob, os

ROOT = pathlib.Path(__file__).resolve().parents[2]
os.chdir(ROOT)

# --- stub only the branca pieces the plugins use (branca is not installed here)
class _Base:
    def __init__(self, *a, **k):
        self._parent = types.SimpleNamespace(get_name=lambda: 'map_1')
        self._children = {}
    def get_name(self):
        return getattr(self, '_name', 'el') + '_1'
    def get_root(self):
        return _Root()
    def add_to(self, parent, **kw):
        return self
    def add_child(self, *a, **k):
        return self
    def render(self, **kw):
        return None
class _Root: pass
class _Figure(_Base):
    def __init__(self):
        self.header = self.script = self.html = _Base()
class _Asset(_Base):
    def __init__(self, url): self.url = url
    def __call__(self, *a): return self

be = types.ModuleType('branca.element')
be.MacroElement = _Base
be.Figure = _Figure
be.Element = _Base
be.JavascriptLink = _Asset
be.CssLink = _Asset
branca = types.ModuleType('branca'); branca.element = be
sys.modules['branca'] = branca
sys.modules['branca.element'] = be

# make 'folium' a package without running folium/__init__.py
pkg = types.ModuleType('folium'); pkg.__path__ = [str(ROOT / 'folium')]
sys.modules['folium'] = pkg
plug = types.ModuleType('folium.plugins'); plug.__path__ = [str(ROOT / 'folium/plugins')]
sys.modules['folium.plugins'] = plug

from jinja2 import Template

def load(name):
    spec = importlib.util.spec_from_file_location('folium.plugins.' + name,
                                                  ROOT / 'folium/plugins' / (name + '.py'))
    m = importlib.util.module_from_spec(spec); sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m

def render_script(obj):
    """Render only the {% macro script %} block of a plugin's template."""
    t = obj._template
    return t.module.script(obj, {})

# plugin name -> constructor (lambda taking the loaded module)
cases = {
 'category_legend': lambda m: m.CategoryLegend({'Park': '#22c55e'}),
 'cluster_toggle': lambda m: m.ClusterToggle(_Base()),
 'cluster_groups': lambda m: m.ClusterGroups({'A': _Base()}),
 'control_panel': lambda m: m.ControlPanel([_Base()]),
 'geocoder': lambda m: m.Geocoder(email='a@b.c'),
 'group_presets': lambda m: m.GroupPresets({'A': _Base()}, presets={'P': ['A']}),
 'group_search': lambda m: m.GroupSearch({'A': [{'label': "it's", 'lat': 1, 'lon': 2}]}),
 'heatmap_sliders': lambda m: m.HeatMapSliders(_Base()),
 'image_gallery': lambda m: m.ImageGallery([{'url': 'https://a.example/x.jpg', 'caption': 'q"\'</script>'}]),
 'layer_opacity': lambda m: m.LayerOpacity(_Base()),
 'locate': lambda m: m.Locate(),
 'marker_export': lambda m: m.MarkerExport(fmt='geojson'),
 'marker_filter': lambda m: m.MarkerFilter({'A': _Base()}),
 'measure_area': lambda m: m.MeasureArea(export=True),
 'measure_distance': lambda m: m.MeasureDistance(),
 'print_view': lambda m: m.PrintView(),
 'route_tool': lambda m: m.RouteTool(),
 'share_view': lambda m: m.ShareView(),
 'text_search': lambda m: m.TextSearch([{'label': "Bob's </script>", 'lat': 1, 'lon': 2}]),
 'minimap': lambda m: m.MiniMap(),
 'fullscreen': None,
}

results = {}
for name, make in cases.items():
    if make is None:
        continue
    try:
        mod = load(name)
        obj = make(mod)
        js = render_script(obj)
        import tempfile; out = pathlib.Path(tempfile.gettempdir()) / (name + '.js')
        out.write_text(js, encoding='utf-8')
        r = subprocess.run(['node', '--check', str(out)], capture_output=True, text=True)
        results[name] = 'OK' if r.returncode == 0 else 'SYNTAX ERROR: ' + r.stderr.strip().splitlines()[-1]
    except Exception as e:
        results[name] = 'RENDER FAILED: %r' % e
for k, v in results.items():
    print('%-18s %s' % (k, v))
