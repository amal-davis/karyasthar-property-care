"""Move the services that were hard-coded in core/content.py (SERVICES for the home page, SERVICE_CATALOGUE for
the Services page) and the enquiry form's options (Enquiry.SERVICES) into the database.

Seven services are shown on the website and offered in the form. Four options (Deep Cleaning, Carpentry, Painting,
Other) are only offered in the enquiry form, as before. Enquiry keys and the order of the form's options are
unchanged, so older enquiries keep their services. Photos are copied from static/images/ into MEDIA_ROOT/services/
(the original 1200 px file plus the ready-made 1200 px and 640 px WebP copies).
Generated from core/content.py before those lists were removed. Unapplying removes these services and their photos.
"""
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import migrations

SERVICES = [{'slug': 'plumbing',
  'title': 'Plumbing Services',
  'home_title': '',
  'short_name': 'Plumbing',
  'icon': 'droplet',
  'description': 'Leaks, blocked drains, taps, tanks and pump checks. The small issues that grow quietly in a closed '
                 'house.',
  'includes': 'Leak detection and repair\n'
              'Taps, fittings and drains\n'
              'Water tank and pump checks\n'
              'Bathroom and kitchen plumbing',
  'card_photo': 'images/services/plumbing',
  'card_alt': 'Close-up of a chrome kitchen tap and basin',
  'summary': "From everyday plumbing repairs to essential water system maintenance, we help keep your home's "
             'plumbing systems in proper working condition.',
  'intro': 'Leaks and blocked drains tend to grow quietly, especially in a home that stays closed for long periods. '
           'We help you arrange plumbing repairs and routine attention, so small issues are looked at before they '
           'become bigger ones.',
  'activities': 'Tap and faucet repairs\n'
                'Pipe leakage repairs\n'
                'Drainage maintenance\n'
                'Bathroom plumbing\n'
                'Water supply system maintenance',
  'detail_photo': 'images/services-page/detail-plumbing',
  'detail_alt': 'Water pipes, valves and a meter mounted on a brick wall',
  'enquiry_key': 'plumbing',
  'form_label': 'Plumbing',
  'is_published': True,
  'in_enquiry_form': True,
  'order': 10},
 {'slug': 'electrical',
  'title': 'Electrical Maintenance',
  'home_title': 'Electrical Services',
  'short_name': 'Electrical',
  'icon': 'zap',
  'description': 'Safe checks and repairs for wiring, switchboards, lighting and fixtures, carried out by skilled '
                 'electricians.',
  'includes': 'Switch, socket and light repairs\n'
              'Fan and fixture installation\n'
              'Wiring and distribution board checks\n'
              'Inverter and appliance points',
  'card_photo': 'images/services/electrical',
  'card_alt': 'Electrician in a safety helmet working on an electrical panel',
  'summary': 'Get support for common residential electrical maintenance requirements, including lighting, switches, '
             'wiring and electrical repairs.',
  'intro': 'Lighting, switches and wiring all need attention from time to time. We help you arrange common '
           'residential electrical repairs and maintenance, and the work is discussed with you before anything '
           'begins.',
  'activities': 'Switch and socket repairs\n'
                'Lighting installation and repairs\n'
                'Electrical wiring maintenance\n'
                'Electrical fault inspection\n'
                'General residential electrical maintenance',
  'detail_photo': 'images/services-page/detail-electrical',
  'detail_alt': 'A residential distribution board with rows of circuit breakers',
  'enquiry_key': 'electrical',
  'form_label': 'Electrical Maintenance',
  'is_published': True,
  'in_enquiry_form': True,
  'order': 20},
 {'slug': 'cleaning',
  'title': 'Home Cleaning',
  'home_title': '',
  'short_name': 'Cleaning',
  'icon': 'sparkle',
  'description': 'Routine and deep cleaning to keep an occupied or unoccupied home fresh, dust-free and ready to '
                 'live in.',
  'includes': 'Regular home cleaning\n'
              'Deep cleaning before a visit\n'
              'Kitchen and bathroom cleaning\n'
              'Dusting and airing closed rooms',
  'card_photo': 'images/services/cleaning',
  'card_alt': 'Cleaner wiping down window shutters with gloved hands',
  'summary': 'Keep your property fresh, clean and comfortable with regular home cleaning and deep cleaning services.',
  'intro': 'Whether your home is lived in every day or waiting for your next visit, we help keep it clean, fresh and '
           'ready, with regular cleaning or a thorough deep clean.',
  'activities': 'Regular home cleaning\n'
                'Deep cleaning\n'
                'Kitchen cleaning\n'
                'Bathroom cleaning\n'
                'Cleaning for unoccupied properties',
  'detail_photo': 'images/services-page/detail-cleaning',
  'detail_alt': 'A gloved hand spraying cleaning solution onto a wooden surface',
  'enquiry_key': 'home-cleaning',
  'form_label': 'Home Cleaning',
  'is_published': True,
  'in_enquiry_form': True,
  'order': 30},
 {'slug': 'deep-cleaning',
  'title': 'Deep Cleaning',
  'home_title': '',
  'short_name': 'Deep Cleaning',
  'icon': 'home',
  'enquiry_key': 'deep-cleaning',
  'form_label': 'Deep Cleaning',
  'is_published': False,
  'in_enquiry_form': True,
  'order': 40},
 {'slug': 'repairs',
  'title': 'General Repairs',
  'home_title': '',
  'short_name': 'Repairs',
  'icon': 'hammer',
  'description': 'Carpentry, doors, windows, fittings and minor civil work, coordinated by one point of contact.',
  'includes': 'Carpentry and furniture repair\n'
              'Doors, windows and locks\n'
              'Minor masonry and tiling\n'
              'Painting and touch-ups',
  'card_photo': 'images/services/repairs',
  'card_alt': 'Cordless drill resting on a workshop floor',
  'summary': 'Take care of everyday household repair requirements, including carpentry, doors, windows, painting and '
             'other minor maintenance work.',
  'intro': 'A sticking door, a loose fitting, a wall that needs fresh paint. We help take care of the everyday '
           "repairs every home needs, so the small jobs don't pile up.",
  'activities': 'Door and window repairs\n'
                'Carpentry work\n'
                'Minor household repairs\n'
                'Painting and touch-ups\n'
                'General fixture maintenance',
  'detail_photo': 'images/services-page/detail-repairs',
  'detail_alt': 'A paint roller applying a fresh coat of light blue paint to a wall',
  'enquiry_key': 'general-repairs',
  'form_label': 'General Repairs',
  'is_published': True,
  'in_enquiry_form': True,
  'order': 50},
 {'slug': 'carpentry',
  'title': 'Carpentry',
  'home_title': '',
  'short_name': 'Carpentry',
  'icon': 'home',
  'enquiry_key': 'carpentry',
  'form_label': 'Carpentry',
  'is_published': False,
  'in_enquiry_form': True,
  'order': 60},
 {'slug': 'painting',
  'title': 'Painting',
  'home_title': '',
  'short_name': 'Painting',
  'icon': 'home',
  'enquiry_key': 'painting',
  'form_label': 'Painting',
  'is_published': False,
  'in_enquiry_form': True,
  'order': 70},
 {'slug': 'garden',
  'title': 'Garden Maintenance',
  'home_title': '',
  'short_name': 'Garden',
  'icon': 'leaf',
  'description': 'Lawns, hedges, plants and compound clearing, so the garden stays tidy in every monsoon.',
  'includes': 'Lawn and hedge trimming\n'
              'Weeding and compound clearing\n'
              'Plant care and watering\n'
              'Seasonal garden clean-up',
  'card_photo': 'images/services/garden',
  'card_alt': 'Gardener pruning a green shrub with hand shears',
  'summary': 'Maintain the beauty and condition of your outdoor spaces through garden cleaning, lawn upkeep, '
             'trimming and plant care.',
  'intro': "Kerala's climate keeps gardens growing fast. We help look after lawns, plants and outdoor areas, so your "
           'compound stays neat and cared for through every season.',
  'activities': 'Lawn maintenance\nPlant care\nTrimming and pruning\nGarden cleaning\nOutdoor property upkeep',
  'detail_photo': 'images/services-page/detail-garden',
  'detail_alt': 'A garden trowel, potting soil and a young plant ready for planting',
  'enquiry_key': 'garden',
  'form_label': 'Garden Maintenance',
  'is_published': True,
  'in_enquiry_form': True,
  'order': 80},
 {'slug': 'property-maintenance',
  'title': 'General Property Maintenance',
  'home_title': 'Property Maintenance',
  'short_name': 'Property care',
  'icon': 'home',
  'description': 'Planned upkeep for your whole property. We coordinate the work you need, one-time or on a regular '
                 'basis.',
  'includes': 'Periodic property visits\n'
              'Upkeep of unoccupied homes\n'
              'Coordinating multiple services\n'
              'Updates shared with you',
  'card_photo': 'images/services/property',
  'card_alt': 'The tiled verandah and courtyard of a traditional Kerala home',
  'summary': "Support your property's overall upkeep through general maintenance, condition checks and coordination "
             'of essential repair requirements.',
  'intro': 'For homeowners who want one point of contact for the whole property, we help with general upkeep, '
           'condition checks and coordinating the repairs your home needs.',
  'activities': 'General property condition checks\n'
                'Preventive maintenance\n'
                'General upkeep\n'
                'Minor maintenance coordination\n'
                'General property care',
  'detail_photo': 'images/services-page/detail-property',
  'detail_alt': 'House keys resting beside a small model of a home',
  'enquiry_key': 'property-maintenance',
  'form_label': 'General Property Maintenance',
  'is_published': True,
  'in_enquiry_form': True,
  'order': 90},
 {'slug': 'bill-payments',
  'title': 'Bill Payments',
  'home_title': '',
  'short_name': 'Bill payments',
  'icon': 'receipt',
  'description': 'Land tax, property tax, electricity, water and other property bills, paid on your behalf so '
                 'nothing is missed while you are away.',
  'includes': 'Land tax\nProperty tax\nElectricity bills\nWater bills\nOther property-related bills',
  'card_photo': 'images/services/bill-payments',
  'card_alt': 'A person at a laptop holding a smartphone, managing tasks online',
  'summary': 'Keep your property dues up to date. We pay land tax, property tax, electricity, water and other bills '
             'on your behalf.',
  'intro': 'Taxes and utility bills keep arriving even when nobody is living in the house. Tell us which bills you '
           'would like us to handle, and how they are paid and the receipts shared with you are agreed with you '
           'before we pay anything on your behalf.',
  'activities': 'Land tax\nProperty tax\nElectricity bill\nWater bill\nOther property-related bills',
  'detail_photo': 'images/services-page/detail-bill-payments',
  'detail_alt': 'A person at a laptop holding a smartphone, managing tasks online',
  'enquiry_key': 'bill-payments',
  'form_label': 'Bill Payments',
  'is_published': True,
  'in_enquiry_form': True,
  'order': 100},
 {'slug': 'other',
  'title': 'Other',
  'home_title': '',
  'short_name': 'Other',
  'icon': 'home',
  'enquiry_key': 'other',
  'form_label': 'Other',
  'is_published': False,
  'in_enquiry_form': True,
  'order': 110}]


def put(field, name, data):
    """Store a file as services/<name>, replacing an earlier copy (re-running never piles up duplicates)."""
    field.storage.delete(f'services/{name}')   # the field's upload_to adds the services/ folder
    field.save(name, ContentFile(data), save=False)


def add_services(apps, schema_editor):
    Service = apps.get_model('core', 'Service')
    static = Path(settings.BASE_DIR) / 'static'
    for data in SERVICES:
        data = dict(data)
        card, detail = data.pop('card_photo', ''), data.pop('detail_photo', '')
        if Service.objects.filter(enquiry_key=data['enquiry_key']).exists():
            continue
        service = Service(**data)
        for photo, source, large, small in ((card, 'card_image', 'card_large', 'card_small'),
                                            (detail, 'detail_image', 'detail_large', 'detail_small')):
            if not photo:
                continue
            stem = Path(photo).name
            large_bytes = (static / f'{photo}-1200.webp').read_bytes()
            put(getattr(service, source), f'{stem}.webp', large_bytes)
            put(getattr(service, large), f'{stem}-1200.webp', large_bytes)
            put(getattr(service, small), f'{stem}-640.webp', (static / f'{photo}-640.webp').read_bytes())
        service.save()


def remove_services(apps, schema_editor):
    Service = apps.get_model('core', 'Service')
    for service in Service.objects.filter(enquiry_key__in=[data['enquiry_key'] for data in SERVICES]):
        for name in ('card_image', 'card_large', 'card_small', 'detail_image', 'detail_large', 'detail_small'):
            file = getattr(service, name)
            if file:
                file.storage.delete(file.name)
        service.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0008_service'),
    ]

    operations = [
        migrations.RunPython(add_services, remove_services),
    ]
