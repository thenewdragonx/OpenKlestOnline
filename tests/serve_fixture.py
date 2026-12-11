"""Django + статический тестовый каталог, только для CI."""
import os, sys, tempfile, threading
from pathlib import Path
from wsgiref.simple_server import make_server
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tests.test_reader import sample
from okformat.catalog import build
from okformat.compact import compact
os.environ.update(OPENKLEST_DEBUG='1',DJANGO_SETTINGS_MODULE='webapp.settings')
from django.core.wsgi import get_wsgi_application
from django.contrib.staticfiles.handlers import StaticFilesHandler
with tempfile.TemporaryDirectory() as d:
    root=Path(d);src=root/'src';src.mkdir()
    (src/'a.ok').write_bytes(sample());(src/'b.ok').write_bytes(sample().replace('КОТ'.encode('utf-16-le'),'КИТ'.encode('utf-16-le')))
    catalog=root/'openklest-catalog';build(src,catalog);compact(catalog)
    app=StaticFilesHandler(get_wsgi_application())
    from django.core.handlers.wsgi import WSGIHandler
    from django.views.static import serve
    from django.urls import path
    from webapp import urls
    urls.urlpatterns.append(path('openklest-catalog/<path:path>',serve,{'document_root':str(catalog)}))
    make_server('127.0.0.1',8765,app).serve_forever()
