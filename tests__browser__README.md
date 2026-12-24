# Browser smoke tests

These tests load generated maps in headless Chromium and fail on any
JavaScript error. They need:

    pip install playwright pytest
    python -m playwright install chromium

and the Leaflet files vendored locally, so the tests run offline and use
exact versions. Put these files in `tests/browser/vendor/`:

    leaflet.js, leaflet.css                         (Leaflet 1.9.4)
    leaflet-heat.js                                 (leaflet-heat 0.2.0)
    leaflet.markercluster.js, MarkerCluster.css, MarkerCluster.Default.css
    leaflet-routing-machine.js, leaflet-routing-machine.css   (3.2.12)
    Control.MiniMap.js, Control.MiniMap.css         (leaflet-minimap 3.6.1)
    leaflet.awesome-markers.js, leaflet.awesome-markers.css
    Control.FullScreen.min.js, Control.FullScreen.min.css   (leaflet.fullscreen 1.4.2)

Requests to cdn.jsdelivr.net and cdnjs.cloudflare.com are answered from that
folder. Without it, the browser tests are skipped with a message.
