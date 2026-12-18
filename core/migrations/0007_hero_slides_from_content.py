"""Move the three hero slides that were hard-coded in core/content.py (HERO_SLIDES) into the database.

Their photos are copied from static/images/hero/ into MEDIA_ROOT/hero/ (the original 1920 px file plus the ready-made
1920 px and 960 px WebP copies), so every fresh database, including the GitHub Pages build, starts with them.
Two "Contact" buttons pointed at a #contact section that no longer exists on the home page; they now open the
Contact page. Unapplying this migration removes only these three slides and their copied photos.
"""
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import migrations

SLIDES = [
    {
        'stem': 'hero-villa', 'order': 10, 'indicator': 'Home care',
        'label': 'Property Care & Home Maintenance · Thiruvananthapuram',
        'title_line_1': 'Are you abroad?', 'title_line_2': 'Your home is safe with us.', 'title_language': 'en',
        'text': 'Wherever life takes you, we ensure your home receives the care and attention it deserves.',
        'image_alt': 'A traditional Kerala home with a sloping tiled roof, reached by a stone path through a '
                     'well-kept tropical garden',
        'image_position': '50% 45%', 'overlay': 'standard',
        'primary_label': 'Request a Service', 'primary_link': '#enquiry-form',
        'secondary_label': 'Explore Our Services', 'secondary_link': '#services',
    },
    {
        'stem': 'hero-interior', 'order': 20, 'indicator': 'Maintenance',
        'label': 'Plumbing · Electrical · Cleaning · Repairs',
        'title_line_1': 'നിങ്ങൾ വിദേശത്താണോ?', 'title_line_2': 'നിങ്ങളുടെ ഭവനം ഞങ്ങളുടെ കയ്യിൽ സുരക്ഷിതം',
        'title_language': 'ml',
        'text': "From plumbing and electrical repairs to cleaning and regular maintenance, we've got your property covered.",
        'image_alt': 'A bright, well-kept Kerala home interior with a timber dining table, open kitchen and garden doors',
        'image_position': '55% 50%', 'overlay': 'strong',
        'primary_label': 'Discover Our Services', 'primary_link': '#services',
        'secondary_label': 'Contact Us', 'secondary_link': 'contact',
    },
    {
        'stem': 'hero-roof-care', 'order': 30, 'indicator': 'NRI homeowners',
        'label': 'For Homeowners Living Abroad',
        'title_line_1': 'Karyasthar', 'title_line_2': 'The ultimate word in services', 'title_language': 'en',
        'text': 'Reliable local property care for homeowners living abroad. Your home stays in good hands.',
        'image_alt': 'A two-storey Kerala home with a red tiled roof, set among areca palms beside green paddy fields',
        'image_position': '50% 78%', 'overlay': 'standard',
        'primary_label': 'Talk to Our Team', 'primary_link': 'contact',
        'secondary_label': 'Learn More', 'secondary_link': '#about',
    },
]


def put(field, name, data):
    """Store a file as hero/<name>, replacing an earlier copy (so re-running never piles up duplicates)."""
    field.storage.delete(f'hero/{name}')   # the field's upload_to adds the hero/ folder
    field.save(name, ContentFile(data), save=False)


def add_slides(apps, schema_editor):
    HeroSlide = apps.get_model('core', 'HeroSlide')
    source = Path(settings.BASE_DIR) / 'static' / 'images' / 'hero'
    for data in SLIDES:
        data = dict(data)
        stem = data.pop('stem')
        if HeroSlide.objects.filter(indicator=data['indicator'], title_line_1=data['title_line_1']).exists():
            continue
        large = (source / f'{stem}-1920.webp').read_bytes()
        slide = HeroSlide(**data)
        put(slide.image, f'{stem}.webp', large)
        put(slide.image_large, f'{stem}-1920.webp', large)
        put(slide.image_small, f'{stem}-960.webp', (source / f'{stem}-960.webp').read_bytes())
        slide.save()


def remove_slides(apps, schema_editor):
    HeroSlide = apps.get_model('core', 'HeroSlide')
    for data in SLIDES:
        for slide in HeroSlide.objects.filter(indicator=data['indicator'], title_line_1=data['title_line_1']):
            for file in (slide.image, slide.image_large, slide.image_small):
                if file:
                    file.storage.delete(file.name)
            slide.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0006_heroslide'),
    ]

    operations = [
        migrations.RunPython(add_slides, remove_slides),
    ]
