"""
ASGI config for Asset_Inventory_Tracker project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from starlette.applications import Starlette
from starlette.routing import Mount

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Asset_Inventory_Tracker.settings')

django_asgi_app = get_asgi_application()

from .api import api

application = Starlette(
	routes=[
		Mount('/api/v1', app=api),
		Mount('/', app=django_asgi_app),
	]
)
