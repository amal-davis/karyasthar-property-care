"""Move the FAQ lists that were hard-coded in core/content.py (FAQS, SERVICE_FAQS, HOW_FAQS, WHY_FAQS, AREA_FAQS
and CONTACT_FAQS) into the database, with the same wording and order. Generated from core/content.py before those
lists were removed. Unapplying removes exactly these questions.
"""
from django.db import migrations

FAQS = [{'page': 'home',
  'order': 10,
  'question': 'Can I request home maintenance services while living abroad?',
  'answer': 'Yes. Karyasthar is designed for homeowners who live outside Kerala. Send an enquiry from anywhere and '
            'we will contact you by phone, WhatsApp or email to discuss what your home needs.',
  'lists_coverage': False},
 {'page': 'home',
  'order': 20,
  'question': 'Do you maintain houses that remain unoccupied?',
  'answer': 'Yes. Unoccupied homes benefit from regular cleaning, airing and inspection. We can arrange periodic '
            'upkeep so small problems are spotted and handled early.',
  'lists_coverage': False},
 {'page': 'home',
  'order': 30,
  'question': 'Can I request a one-time service?',
  'answer': 'Of course. Whether it is a deep clean before a family visit or a single repair, you can request a '
            'one-time service.',
  'lists_coverage': False},
 {'page': 'home',
  'order': 40,
  'question': 'Do you provide regular maintenance services?',
  'answer': 'Yes. We can coordinate weekly, monthly or custom maintenance schedules based on your property and '
            'requirements.',
  'lists_coverage': False},
 {'page': 'home',
  'order': 50,
  'question': 'Can I request multiple services together?',
  'answer': 'Yes. You can select several services in a single enquiry, such as cleaning, plumbing checks and garden '
            'maintenance, and we will coordinate them together.',
  'lists_coverage': False},
 {'page': 'home',
  'order': 60,
  'question': 'Which areas in Thiruvananthapuram do you cover?',
  'answer': 'We are based in Thiruvananthapuram and are confirming our coverage areas. If your property is in or '
            'around the city, send an enquiry and we will let you know.',
  'lists_coverage': False},
 {'page': 'services',
  'order': 10,
  'question': 'Can I request multiple maintenance services together?',
  'answer': 'Yes. You can select as many services as you need in a single enquiry, and our team will discuss them '
            'with you together.',
  'lists_coverage': False},
 {'page': 'services',
  'order': 20,
  'question': 'Do you provide one-time maintenance services?',
  'answer': 'Yes. You can request a one-time service, such as a single repair or a deep clean, with no ongoing '
            'commitment.',
  'lists_coverage': False},
 {'page': 'services',
  'order': 30,
  'question': 'Can I request regular home maintenance?',
  'answer': 'Yes. Let us know if you would like weekly, monthly or custom maintenance, and our team will discuss a '
            'suitable arrangement with you. There are no online subscriptions; everything is agreed directly with '
            'our team.',
  'lists_coverage': False},
 {'page': 'services',
  'order': 40,
  'question': 'Do you maintain unoccupied properties?',
  'answer': 'Yes. Our services are designed with unoccupied homes in mind. Cleaning, garden upkeep and general '
            'maintenance can be arranged while you are away.',
  'lists_coverage': False},
 {'page': 'services',
  'order': 50,
  'question': 'Can I enquire about services while living abroad?',
  'answer': 'Yes. You can send an enquiry from anywhere and choose to be contacted by phone, WhatsApp or email. The '
            'work itself is coordinated locally in Thiruvananthapuram.',
  'lists_coverage': False},
 {'page': 'services',
  'order': 60,
  'question': 'How can I request a quotation?',
  'answer': 'Send an enquiry with your property details and the services you need. Our team will contact you to '
            'understand the work and discuss the scope and estimated cost before anything proceeds.',
  'lists_coverage': False},
 {'page': 'services',
  'order': 70,
  'question': 'Which areas do you currently cover?',
  'answer': 'We are based in Thiruvananthapuram and serve homes within our operational service areas. Mention your '
            "property's location in your enquiry and our team will confirm whether we can help.",
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 10,
  'question': 'How do I get started with Karyasthar?',
  'answer': 'Send an enquiry through our Contact page with your property details and the services you need. You can '
            'also reach our team by phone or WhatsApp.',
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 20,
  'question': 'Can I submit an enquiry while living abroad?',
  'answer': 'Yes. The enquiry form works from anywhere, and you can choose to be contacted by phone, WhatsApp or '
            'email.',
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 30,
  'question': 'What happens after submitting the enquiry?',
  'answer': 'Our team contacts you through your preferred method to understand the property and the work required, '
            'then discusses the proposed scope and estimated cost with you.',
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 40,
  'question': 'Will I receive an estimate before the work begins?',
  'answer': 'Yes. The proposed work and its estimated cost are discussed with you before anything begins, and work '
            'only proceeds once you approve it.',
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 50,
  'question': 'Can I approve the work remotely?',
  'answer': 'Yes. You can review and confirm the proposed work by phone, WhatsApp or email, without needing to be in '
            'Kerala.',
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 60,
  'question': 'Can I request multiple maintenance services?',
  'answer': 'Yes. You can select several services in a single enquiry, and our team will discuss them with you '
            'together.',
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 70,
  'question': 'Do I need to be present at the property during maintenance?',
  'answer': 'Not always, but it depends on the work. Access to the property, such as keys or a trusted local '
            'contact, is discussed and agreed with you along with the service requirements before the work is '
            'arranged.',
  'lists_coverage': False},
 {'page': 'how_it_works',
  'order': 80,
  'question': 'Can I request one-time or recurring maintenance?',
  'answer': 'Yes. You can request a single job or discuss regular maintenance. These are enquiry preferences agreed '
            'with our team; there are no online subscriptions, automatic bookings or online payments.',
  'lists_coverage': False},
 {'page': 'why_choose_us',
  'order': 10,
  'question': 'Why should I choose Karyasthar for my property maintenance?',
  'answer': 'Karyasthar brings essential home maintenance services together through one local point of contact in '
            'Thiruvananthapuram. Your requirements, the work scope and the estimated cost are discussed with you '
            'before anything proceeds.',
  'lists_coverage': False},
 {'page': 'why_choose_us',
  'order': 20,
  'question': 'Can I request services while living abroad?',
  'answer': 'Yes. You can send an enquiry from anywhere and choose to be contacted by phone, WhatsApp or email. The '
            'work itself is coordinated locally in Thiruvananthapuram.',
  'lists_coverage': False},
 {'page': 'why_choose_us',
  'order': 30,
  'question': 'Do you offer one-time and recurring maintenance?',
  'answer': 'Yes. You can request a single job or discuss weekly, monthly or custom maintenance. Arrangements are '
            'agreed directly with our team; there are no online subscriptions or automatic bookings.',
  'lists_coverage': False},
 {'page': 'why_choose_us',
  'order': 40,
  'question': 'Can I request multiple home maintenance services?',
  'answer': 'Yes. You can select several services in one enquiry, such as cleaning, plumbing and garden upkeep, and '
            'our team will discuss them with you together.',
  'lists_coverage': False},
 {'page': 'why_choose_us',
  'order': 50,
  'question': 'How are service requirements and quotations discussed?',
  'answer': 'After you send an enquiry, our team contacts you to understand the property and the work required. The '
            'proposed scope and estimated cost are discussed with you, and work only goes ahead once you agree.',
  'lists_coverage': False},
 {'page': 'why_choose_us',
  'order': 60,
  'question': 'Which areas in Thiruvananthapuram do you cover?',
  'answer': 'We are based in Thiruvananthapuram and serve homes within our operational service areas. Mention your '
            "property's location in your enquiry and our team will confirm whether we can help.",
  'lists_coverage': True},
 {'page': 'service_areas',
  'order': 10,
  'question': 'Which locations does Karyasthar Property Care currently serve?',
  'answer': 'Karyasthar is based in Thiruvananthapuram, and our confirmed service locations are being finalised. '
            'Tell us where your property is located in your enquiry, and our team will confirm whether we can help.',
  'lists_coverage': True},
 {'page': 'service_areas',
  'order': 20,
  'question': 'Can I enquire if my property is outside the listed locations?',
  'answer': 'Yes. Send an enquiry with the property location and our team will let you know whether assistance is '
            'available there. We will not arrange any work until coverage and requirements are confirmed with you.',
  'lists_coverage': False},
 {'page': 'service_areas',
  'order': 30,
  'question': 'Do you provide property maintenance for NRIs?',
  'answer': 'Yes. Many homeowners who contact us live outside Kerala or abroad. You can enquire, discuss your '
            'requirements and approve the proposed work remotely, by phone, WhatsApp or email.',
  'lists_coverage': False},
 {'page': 'service_areas',
  'order': 40,
  'question': 'Can I request multiple maintenance services for the same property?',
  'answer': 'Yes. You can select several services in a single enquiry, such as cleaning, plumbing and garden upkeep, '
            'and our team will discuss them with you together.',
  'lists_coverage': False},
 {'page': 'service_areas',
  'order': 50,
  'question': 'How do I confirm whether my property is within your service area?',
  'answer': "Enter your property's location in the enquiry form, or mention it when you contact us. Our team will "
            'check the location and confirm whether we can help before discussing the work.',
  'lists_coverage': False},
 {'page': 'contact',
  'order': 10,
  'question': 'Can I enquire about home maintenance services while living abroad?',
  'answer': 'Yes. Karyasthar is designed for homeowners who live outside Kerala or abroad. Send an enquiry from '
            'anywhere and we will discuss your requirements by phone, WhatsApp or email.',
  'lists_coverage': False},
 {'page': 'contact',
  'order': 20,
  'question': 'Do you accept one-time maintenance requests?',
  'answer': 'Yes. You can request a one-time job, such as a repair or a deep clean before a family visit, as well as '
            'regular maintenance. Choose the option that suits you in the form.',
  'lists_coverage': False},
 {'page': 'contact',
  'order': 30,
  'question': 'Can I request multiple services together?',
  'answer': 'Yes. Select every service you need in the enquiry form. We will look at your requirements together and '
            'help coordinate the work.',
  'lists_coverage': False},
 {'page': 'contact',
  'order': 40,
  'question': 'How will your team contact me after submitting an enquiry?',
  'answer': 'We will reach you through the contact method you choose in the form: a phone call, WhatsApp or email. '
            'Please include your country code so we can contact you abroad.',
  'lists_coverage': False},
 {'page': 'contact',
  'order': 50,
  'question': 'Which areas in Thiruvananthapuram do you cover?',
  'answer': 'We are based in Thiruvananthapuram and our service areas are being finalised. Share your property '
            'location in the form and we will confirm whether we can help.',
  'lists_coverage': False},
 {'page': 'contact',
  'order': 60,
  'question': 'Can I discuss my property requirements through WhatsApp?',
  'answer': 'Yes. You can message us on WhatsApp to ask questions or describe what your property needs before '
            'sending a formal enquiry.',
  'lists_coverage': False}]


def add_faqs(apps, schema_editor):
    FAQ = apps.get_model('core', 'FAQ')
    for data in FAQS:
        if not FAQ.objects.filter(page=data['page'], question=data['question']).exists():
            FAQ.objects.create(**data)


def remove_faqs(apps, schema_editor):
    FAQ = apps.get_model('core', 'FAQ')
    for data in FAQS:
        FAQ.objects.filter(page=data['page'], question=data['question']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0010_faq'),
    ]

    operations = [
        migrations.RunPython(add_faqs, remove_faqs),
    ]
