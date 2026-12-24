# -*- coding: utf-8 -*-
"""Safe embedding of Python values inside generated JavaScript."""

import json


def js_json(value):
    """Return value as a JavaScript literal, safe inside a <script> block."""
    text = json.dumps(value, ensure_ascii=False)
    return (text.replace('<', '\\u003c')
                .replace('>', '\\u003e')
                .replace('&', '\\u0026'))


def js_str(value):
    """Return a Python string as a quoted, escaped JavaScript string literal."""
    return js_json(str(value))
