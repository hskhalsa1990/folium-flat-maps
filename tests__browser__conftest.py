import pathlib

import pytest

VENDOR = pathlib.Path(__file__).parent / 'vendor'
CDN_HOSTS = ('cdn.jsdelivr.net', 'cdnjs.cloudflare.com')


@pytest.fixture(scope='session')
def vendor_dir():
    if not VENDOR.is_dir() or not any(VENDOR.iterdir()):
        pytest.skip('Leaflet files not vendored in tests/browser/vendor '
                    '(see tests/browser/README.md)')
    return VENDOR


@pytest.fixture
def browser_page(vendor_dir):
    """A Chromium page that serves CDN requests from the local vendor folder
    and records every uncaught page error and console error."""
    sync_api = pytest.importorskip('playwright.sync_api')
    errors = []
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.on('pageerror', lambda exc: errors.append('pageerror: %s' % exc))
        page.on('console', lambda msg: errors.append('console: %s' % msg.text)
                if msg.type == 'error' else None)

        def serve_vendor(route):
            url = route.request.url
            name = url.rsplit('/', 1)[-1].split('?')[0]
            local = vendor_dir / name
            if local.is_file():
                ctype = ('text/css' if name.endswith('.css')
                         else 'application/javascript')
                route.fulfill(path=str(local), content_type=ctype)
            else:
                route.abort()

        for host in CDN_HOSTS:
            page.route('https://%s/**' % host, serve_vendor)
        page.errors = errors
        yield page
        browser.close()
