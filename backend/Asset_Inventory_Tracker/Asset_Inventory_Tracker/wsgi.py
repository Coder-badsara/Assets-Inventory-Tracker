"""
WSGI config for Asset_Inventory_Tracker project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from a2wsgi import ASGIMiddleware

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Asset_Inventory_Tracker.settings')

from .asgi import application as asgi_application

application = ASGIMiddleware(asgi_application)
