from datetime import date
from urllib.parse import quote_plus

from django.conf import settings

from . import content
from .models import Service


def map_links():
    """Google Maps links for the business location. No API key needed."""
    c = content.CONTACT
    query = quote_plus(c.get('map_query') or 'Thiruvananthapuram, Kerala, India')
    return {
        'view': c.get('maps_url') or f'https://www.google.com/maps/search/?api=1&query={query}',
        'embed': c.get('map_embed_url') or f'https://maps.google.com/maps?q={query}&z={c.get("map_zoom", 12)}&hl=en&output=embed',
        'label': c.get('map_query') or 'Thiruvananthapuram, Kerala, India',
    }


def site(request):
    """Business details shared by every template (header, footer, contact)."""
    return {
        'map_links': map_links(),
        'contact': content.CONTACT,
        'social_links': content.SOCIAL_LINKS,
        # Footer list: services shown on the website (admin: Website content > Services)
        'nav_services': Service.objects.on_website().only('title', 'home_title', 'slug'),
        'current_year': date.today().year,
        # Bump when CSS/JS change so browsers fetch the new files (phase 2: ManifestStaticFilesStorage).
        'asset_version': '42',
        'static_preview': getattr(settings, 'STATIC_PREVIEW', False),
        'csrf_cookie_name': settings.CSRF_COOKIE_NAME,   # read by static/js/contact.js
    }
