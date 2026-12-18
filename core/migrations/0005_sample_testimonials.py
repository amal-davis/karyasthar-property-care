"""Temporary sample testimonials for the home page slider.

They are placeholders, not real reviews: each is marked is_sample, so the website shows a "Sample" tag on it.
Replace them in the admin (Website content > Testimonials) with real, approved client reviews, then delete or
hide these. Unapplying this migration removes only these sample entries.
"""
from django.db import migrations

SAMPLES = [
    ('Rahul M.', 'NRI homeowner, Dubai', 5,
     'Our house in Kowdiar was closed for almost two years. The team inspected it, sent us a video report and '
     'handled the plumbing and cleaning while we were abroad. We always knew what was happening.'),
    ('Lakshmi N.', 'Property owner, Pattom', 5,
     'The inspection report was clear and honest. They explained every issue, gave an estimate first and only '
     'started work once we approved it.'),
    ('Joseph T.', 'NRI homeowner, London', 4,
     'Monthly inspections give us real peace of mind. The garden is kept tidy and small problems are fixed '
     'before they turn into big repairs.'),
    ('Anitha S.', 'Homeowner, Kazhakkoottam', 5,
     'They coordinated electrical repairs and a deep clean before my family visited. Communication on WhatsApp '
     'was quick and the house was ready on time.'),
    ('Faisal K.', 'NRI homeowner, Doha', 5,
     'Paying the property tax and electricity bills from abroad used to be a worry. Now it is handled every '
     'month and I get the receipts.'),
    ('Meera & Arun', 'Apartment owners, Vazhuthacaud', 4,
     'A reliable local team for a flat we rarely visit. The final report with photos after each job is very useful.'),
]


def add_samples(apps, schema_editor):
    Testimonial = apps.get_model('core', 'Testimonial')
    for order, (name, detail, rating, quote) in enumerate(SAMPLES, start=1):
        Testimonial.objects.get_or_create(
            name=name, is_sample=True,
            defaults={'detail': detail, 'rating': rating, 'quote': quote, 'order': order * 10},
        )


def remove_samples(apps, schema_editor):
    Testimonial = apps.get_model('core', 'Testimonial')
    Testimonial.objects.filter(is_sample=True, name__in=[name for name, *_ in SAMPLES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0004_testimonial'),
    ]

    operations = [
        migrations.RunPython(add_samples, remove_samples),
    ]
