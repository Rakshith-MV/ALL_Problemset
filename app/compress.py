"""Gzip responses for browsers that accept it: pages, styles, scripts and JSON shrink 5-10x.

Python's standard gzip, so there is nothing extra to install on the server. Only text worth
compressing is touched; images and fonts are compressed already. Static files are compressed once
and kept in memory until the file changes, so serving them stays as cheap as before.
"""

import gzip
import os
import threading

from flask import request

MIN_BYTES = 1024
LEVEL = 6
COMPRESSIBLE = ("text/", "application/json", "application/javascript", "image/svg+xml")
_static = {}                     # (path, mtime, size) -> gzipped bytes
_lock = threading.Lock()


def _wanted(response):
    if response.status_code != 200 or "Content-Encoding" in response.headers:
        return False
    if response.is_streamed and not response.direct_passthrough:      # a generator: leave it alone
        return False
    if "gzip" not in request.headers.get("Accept-Encoding", "").lower():
        return False
    return (response.mimetype or "").startswith(COMPRESSIBLE)


def compress(response):
    if not _wanted(response):
        return response
    static_key = None
    if response.direct_passthrough:                 # a static file streamed from disk
        filename = getattr(response.response, "file", None)
        name = getattr(filename, "name", None)
        if name is None:
            return response
        st = os.stat(name)
        static_key = (name, st.st_mtime_ns, st.st_size)
        if static_key in _static:
            body = _static[static_key]
            response.response.close()
            response.direct_passthrough = False
            response.response = [body]
            return _headers(response, body)
        response.direct_passthrough = False
    data = response.get_data()
    if len(data) < MIN_BYTES:
        return response
    body = gzip.compress(data, compresslevel=LEVEL)
    if static_key:
        with _lock:
            _static[static_key] = body
    response.set_data(body)
    return _headers(response, body)


def _headers(response, body):
    response.headers["Content-Encoding"] = "gzip"
    response.headers["Content-Length"] = str(len(body))
    response.vary.add("Accept-Encoding")
    etag, weak = response.get_etag()
    if etag and not weak:                          # same content, different bytes: a weak tag, as nginx does,
        response.set_etag(etag, weak=True)         # so "not modified" replies keep working
    return response


def init_app(app):
    app.after_request(compress)
