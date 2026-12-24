# -*- coding: utf-8 -*-
"""Browser-side CSV and GeoJSON writer shared by GroupSearch.

Same columns and coordinate order as folium.export, plus a 'group' column.
MarkerExport keeps its own copy of this logic.
"""

EXPORT_JS = """
function foliumDownloadRows(rows, fmt, name) {
    var text, type, ext;
    if (fmt === 'csv') {
        var esc = function (v) {
            var s = String(v);
            return /[",\\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
        };
        var lines = ['latitude,longitude,label,group'];
        rows.forEach(function (r) {
            lines.push([r.lat, r.lon, esc(r.label), esc(r.group)].join(','));
        });
        text = lines.join('\\n');
        type = 'text/csv';
        ext = 'csv';
    } else {
        text = JSON.stringify({
            type: 'FeatureCollection',
            features: rows.map(function (r) {
                return {type: 'Feature',
                        geometry: {type: 'Point', coordinates: [r.lon, r.lat]},
                        properties: {label: r.label, group: r.group}};
            })
        }, null, 2);
        type = 'application/geo+json';
        ext = 'geojson';
    }
    var blob = new Blob([text], {type: type});
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name + '.' + ext;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
}
"""
