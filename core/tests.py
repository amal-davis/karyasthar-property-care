import time
from unittest import mock

from django.core import signing
from django.test import Client, TestCase
from django.urls import reverse

from . import locations
from .forms import _TS_SALT
from .models import Enquiry


def opened_seconds_ago(seconds):
    return signing.dumps(time.time() - seconds, salt=_TS_SALT)


VALID = {
    'full_name': '  Anil   Kumar ',
    'email': 'anil@example.com',
    'phone_country_code': '+971',
    'phone_number': '50 123 4567',
    'country': 'United Arab Emirates',
    'property_location': 'Pattom, Thiruvananthapuram',
    'property_type': 'villa',
    'district': 'Thiruvananthapuram',
    'taluk': 'Thiruvananthapuram',
    'village': 'Pattom',
    'house_number': 'TC 12/345',
    'local_body_type': 'corporation',
    'local_body_name': 'Thiruvananthapuram',
    'ward_number': '14',
    'residents_association_number': 'PRA-27',
    'local_contact_name': 'Suresh Nair',
    'local_contact_phone': '+91 98765 43210',
    'services': ['plumbing', 'deep-cleaning'],
    'frequency': 'one-time',
    'contact_method': 'whatsapp',
    'message': 'House closed for six months.',
    'consent': 'on',
    'website': '',
}


class HomeEnquiryFormTests(TestCase):
    """The home page shows the same enquiry form as the Contact page and saves it the same way."""

    def post(self, **overrides):
        data = {**VALID, 'form_ts': opened_seconds_ago(30), **overrides}
        return self.client.post(reverse('home'), data)

    def test_home_renders_the_shared_form_posting_to_itself(self):
        html = self.client.get(reverse('home')).content.decode()
        contact = self.client.get(reverse('contact')).content.decode()
        self.assertIn('action="/#enquiry-form"', html)
        for marker in ['id="enquiry-form"', 'data-contact-form', 'id="f-district"', 'id="f-body-name"', 'id="f-ra"',
                       '04</span> Local Contact Person', 'id="f-bills"', 'Submit Enquiry']:
            self.assertEqual(html.count(marker), 1, marker)
            self.assertIn(marker, contact)
        self.assertIn('js/contact.js', html)
        self.assertIn('css/pages/contact.css', html)
        self.assertNotIn('not connected yet', html)

    def test_home_enquiry_is_saved_and_returns_to_home(self):
        response = self.post()
        self.assertRedirects(response, reverse('home') + '#enquiry-form', fetch_redirect_response=False)
        enquiry = Enquiry.objects.get()
        self.assertEqual((enquiry.full_name, enquiry.local_body_name), ('Anil Kumar', 'Thiruvananthapuram'))
        self.assertContains(self.client.get(reverse('home')), 'Your enquiry has been received.')

    def test_home_shows_errors_on_the_home_page(self):
        response = self.post(email='bad')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        self.assertContains(response, 'Please check the highlighted fields')
        self.assertFalse(Enquiry.objects.exists())

    def test_home_service_links_tick_a_real_form_option(self):
        html = self.client.get(reverse('home')).content.decode()
        from .content import SERVICES
        for service in SERVICES:
            self.assertIn(f'data-preselect-service="{service["enquiry_value"]}"', html)
            self.assertIn(f'name="services" value="{service["enquiry_value"]}"', html)


class ContactPageTests(TestCase):
    def post(self, **overrides):
        data = {**VALID, 'form_ts': opened_seconds_ago(30), **overrides}
        return self.client.post(reverse('contact'), data)

    def test_page_renders_with_shared_layout(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="site-header"')
        self.assertContains(response, 'class="site-footer"')
        self.assertContains(response, 'aria-current="page" href="/contact/"')
        self.assertContains(response, 'Submit Enquiry')

    def test_header_request_button_opens_contact_form_from_every_page(self):
        names = ['home', 'about', 'services', 'how_it_works', 'why_choose_us', 'service_areas',
                 'privacy_policy', 'terms_conditions']
        for name in names:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, 'href="/contact/#enquiry-form">Request a Service</a>', count=2)
        # On the Contact page itself the button scrolls to the form without reloading.
        self.assertContains(self.client.get(reverse('contact')), 'href="#enquiry-form">Request a Service</a>', count=2)

    def test_valid_enquiry_is_saved_and_redirects(self):
        response = self.post()
        self.assertRedirects(response, reverse('contact') + '#enquiry-form', fetch_redirect_response=False)
        enquiry = Enquiry.objects.get()
        self.assertEqual(enquiry.full_name, 'Anil Kumar')
        self.assertEqual(enquiry.services, ['plumbing', 'deep-cleaning'])
        self.assertEqual(enquiry.full_phone, '+971 50 123 4567')
        self.assertTrue(enquiry.consent)
        follow = self.client.get(reverse('contact'))
        self.assertContains(follow, 'Thank you, Anil. Your enquiry has been received.')
        # The confirmation shows once only
        self.assertNotContains(self.client.get(reverse('contact')), 'Your enquiry has been received')

    def test_invalid_enquiry_shows_errors_and_keeps_values(self):
        response = self.post(email='not-an-email', services=[], consent='')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Enquiry.objects.count(), 0)
        self.assertContains(response, 'Please enter a valid email address')
        self.assertContains(response, 'Please select at least one service.')
        self.assertContains(response, 'Please agree to the Privacy Policy')
        self.assertContains(response, 'value="Pattom, Thiruvananthapuram"')

    def test_phone_validation(self):
        self.assertContains(self.post(phone_number='abc123'), 'Please use digits only')
        self.assertContains(self.post(phone_number='123'), 'Please enter a valid phone number.')
        self.assertContains(self.post(phone_country_code='other', phone_number='470 12 34 56'), 'Please start the number with your country code')
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_honeypot_is_dropped_silently(self):
        response = self.post(website='http://spam.example')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_instant_submission_is_dropped_silently(self):
        response = self.post(form_ts=opened_seconds_ago(0))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_duplicate_submission_is_saved_once(self):
        self.post()
        self.post()
        self.assertEqual(Enquiry.objects.count(), 1)

    def test_csrf_is_enforced(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(reverse('contact'), {**VALID, 'form_ts': opened_seconds_ago(30)})
        self.assertEqual(response.status_code, 403)


class LocationDataTests(TestCase):
    """core/locations.py holds exactly the data the client supplied."""

    def test_districts(self):
        self.assertEqual(len(locations.DISTRICTS), 14)
        self.assertEqual(locations.DISTRICTS[0], 'Thiruvananthapuram')
        self.assertEqual(locations.DISTRICTS[-1], 'Kasaragod')

    def test_thiruvananthapuram_taluks_and_village_counts(self):
        expected = {'Thiruvananthapuram': 31, 'Nedumangadu': 28, 'Chirayinkeezhu': 17, 'Kattakada': 13,
                    'Neyyattinkara': 21, 'Varkala': 12}
        self.assertEqual(locations.taluks_for('Thiruvananthapuram'), list(expected))
        for taluk, count in expected.items():
            with self.subTest(taluk=taluk):
                villages = locations.villages_for('Thiruvananthapuram', taluk)
                self.assertEqual(len(villages), count)
                self.assertEqual(len(set(villages)), count, 'no duplicates within a taluk')

    def test_shared_villages_and_spelling_variants_are_kept(self):
        for name in ['Mannoorkara', 'Perumkulam', 'Veeranakavu']:
            self.assertIn(name, locations.villages_for('Thiruvananthapuram', 'Nedumangadu'))
            self.assertIn(name, locations.villages_for('Thiruvananthapuram', 'Kattakada'))
        self.assertIn('Karipooru / Karippooru', locations.villages_for('Thiruvananthapuram', 'Nedumangadu'))
        self.assertIn('Attingal – Avanavancheri', locations.villages_for('Thiruvananthapuram', 'Chirayinkeezhu'))
        self.assertIn('Varkala (M)', locations.villages_for('Thiruvananthapuram', 'Varkala'))

    def test_no_data_is_invented_for_other_districts(self):
        self.assertEqual(list(locations.TALUKS), ['Thiruvananthapuram'])
        self.assertEqual(list(locations.LOCAL_BODIES), ['Thiruvananthapuram'])
        self.assertEqual(locations.taluks_for('Ernakulam'), [])

    def test_local_bodies(self):
        panchayats = locations.local_bodies_for('Thiruvananthapuram', 'panchayat')
        self.assertEqual(len(panchayats), 73)
        self.assertEqual(len(set(panchayats)), 73)
        self.assertEqual((panchayats[0], panchayats[-1]), ('ANJUTENGU', 'VELLARADA'))
        self.assertEqual(locations.local_bodies_for('Thiruvananthapuram', 'municipality'),
                         ['Attingal', 'Nedumangadu', 'Neyyattinkara', 'Varkala'])
        self.assertEqual(locations.local_bodies_for('Thiruvananthapuram', 'corporation'), ['Thiruvananthapuram'])


class LocationFormTests(TestCase):
    def post(self, **overrides):
        data = {**VALID, 'form_ts': opened_seconds_ago(30), **overrides}
        return self.client.post(reverse('contact'), data)

    def test_every_location_field_is_saved(self):
        self.assertEqual(self.post().status_code, 302)
        e = Enquiry.objects.get()
        self.assertEqual((e.district, e.taluk, e.village), ('Thiruvananthapuram', 'Thiruvananthapuram', 'Pattom'))
        self.assertEqual((e.local_body_type, e.local_body_name), ('corporation', 'Thiruvananthapuram'))
        self.assertEqual((e.ward_number, e.house_number, e.residents_association_number), ('14', 'TC 12/345', 'PRA-27'))
        self.assertEqual((e.local_contact_name, e.local_contact_phone), ('Suresh Nair', '+91 98765 43210'))
        self.assertEqual(e.get_local_body_type_display(), 'Corporation')

    def test_names_with_variants_are_saved_as_supplied(self):
        self.post(taluk='Chirayinkeezhu', village='Elamba – Mudakkal', local_body_type='panchayat',
                  local_body_name='MUDAKKAL')
        e = Enquiry.objects.get()
        self.assertEqual((e.village, e.local_body_name), ('Elamba – Mudakkal', 'MUDAKKAL'))

    def test_optional_fields_can_be_left_empty(self):
        self.post(residents_association_number='', local_contact_name='', local_contact_phone='')
        self.assertEqual(Enquiry.objects.get().local_contact_phone, '')

    def test_required_location_fields(self):
        response = self.post(district='', house_number='', local_body_type='', ward_number='')
        for message in ['Please select the district.', 'Please enter the house number.',
                        'Please select the local body type.', 'Please enter the ward number.']:
            self.assertContains(response, message)
        response = self.post(taluk='', local_body_name='')
        self.assertContains(response, 'Please select the taluk.')
        self.assertContains(response, 'Please select the local body name.')
        self.assertContains(self.post(village=''), 'Please select the village.')
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_mismatched_choices_are_rejected(self):
        cases = [
            ({'taluk': 'Kochi'}, 'Please select a taluk in the chosen district.'),
            ({'taluk': 'Varkala', 'village': 'Pattom'}, 'Please select a village in the chosen taluk.'),
            ({'local_body_type': 'panchayat', 'local_body_name': 'Attingal'}, 'Please select a local body of the chosen type'),
            ({'local_body_type': 'municipality', 'local_body_name': 'Thiruvananthapuram'}, 'Please select a local body of the chosen type'),
            ({'district': 'Atlantis'}, 'Please select a district from the list.'),
            ({'local_body_type': 'township'}, 'Please select a local body type from the list.'),
            ({'local_contact_phone': 'call me'}, 'Please use digits only'),
        ]
        for overrides, message in cases:
            with self.subTest(overrides=overrides):
                self.assertContains(self.post(**overrides), message)
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_district_without_supplied_lists_needs_no_taluk_village_or_local_body_name(self):
        # Thiruvananthapuram names cannot be chosen for another district
        response = self.post(district='Kollam', taluk='Varkala')
        self.assertContains(response, 'Please select a taluk in the chosen district.')
        self.assertContains(response, 'Please select a local body of the chosen type in this district.')
        self.post(district='Ernakulam', taluk='', village='', local_body_type='municipality', local_body_name='')
        e = Enquiry.objects.get()
        self.assertEqual((e.district, e.taluk, e.village, e.local_body_name), ('Ernakulam', '', '', ''))

    def test_form_lists_every_option_grouped_by_parent(self):
        html = self.client.get(reverse('contact')).content.decode()
        for district in locations.DISTRICTS:
            self.assertIn(f'<option value="{district}">', html)
        for district, taluk, villages in locations.village_groups():
            self.assertIn(f'data-parent="{district}|{taluk}"', html)
            for village in villages:
                self.assertIn(f'<option value="{village}">', html)
        for district, key, _, names in locations.local_body_groups():
            self.assertIn(f'data-parent="{district}|{key}"', html)
        for placeholder in ['Select District', 'Select Taluk', 'Select Village', 'Select Local Body Type',
                            'Select Local Body Name']:
            self.assertIn(f'>{placeholder}</option>', html)

    def test_location_and_address_fields_follow_the_client_order(self):
        html = self.client.get(reverse('contact')).content.decode()
        order = ['id="f-district"', 'id="f-taluk"', 'id="f-village"', 'id="f-body-name"', 'id="f-ward"',
                 'id="f-house"', 'id="f-ra"', '04</span> Local Contact Person']
        for marker in order + ['id="f-body-type"', 'id="f-location"', 'id="f-type"']:
            self.assertEqual(html.count(marker), 1, marker)
        positions = [html.index(marker) for marker in order]
        self.assertEqual(positions, sorted(positions))

    def test_choices_are_kept_after_a_validation_error(self):
        response = self.post(taluk='Kattakada', village='Mannoorkara', email='bad')
        html = response.content.decode()
        self.assertIn('<option value="Kattakada" selected>', html)
        # Mannoorkara is listed under two taluks: only the chosen taluk's entry is selected
        self.assertEqual(html.count('<option value="Mannoorkara" selected>'), 1)
        self.assertLess(html.index('data-parent="Thiruvananthapuram|Kattakada"'),
                        html.index('<option value="Mannoorkara" selected>'))


class BillPaymentsTests(TestCase):
    def post(self, **overrides):
        data = {**VALID, 'form_ts': opened_seconds_ago(30), **overrides}
        return self.client.post(reverse('contact'), data)

    def test_bill_types_are_saved_with_the_service(self):
        self.post(services=['bill-payments'], bill_types=['land-tax', 'electricity', 'other'],
                  other_bill_details='  Building   tax ')
        e = Enquiry.objects.get()
        self.assertEqual(e.services, ['bill-payments'])
        self.assertEqual(e.bill_types, ['land-tax', 'electricity', 'other'])
        self.assertEqual(e.other_bill_details, 'Building tax')
        self.assertEqual(e.bills_display(), 'Land Tax, Electricity Bill, Other Bills')

    def test_service_needs_at_least_one_bill(self):
        self.assertContains(self.post(services=['bill-payments']), 'Please select the bills you would like us to pay.')
        self.assertContains(self.post(services=['bill-payments'], bill_types=['other']),
                            'Please tell us which other bills you would like us to pay.')
        self.assertContains(self.post(services=['bill-payments'], bill_types=['gas']), 'Select a valid choice')
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_bills_are_dropped_without_the_service(self):
        self.post(bill_types=['water'], other_bill_details='x')
        e = Enquiry.objects.get()
        self.assertEqual((e.bill_types, e.other_bill_details), ([], ''))

    def test_listed_everywhere_services_are_shown(self):
        self.assertContains(self.client.get(reverse('home')), 'Bill Payments')
        services = self.client.get(reverse('services'))
        self.assertContains(services, 'href="/contact/?service=bill-payments#enquiry-form"')
        self.assertContains(services, '7 service categories')
        contact = self.client.get(reverse('contact') + '?service=bill-payments')
        self.assertContains(contact, 'value="bill-payments" checked')
        for label in ['Land Tax', 'Property Tax', 'Electricity Bill', 'Water Bill', 'Other Bills']:
            self.assertContains(contact, label)

    def test_terms_explain_bill_payments_until_confirmed(self):
        self.assertContains(self.client.get(reverse('terms_conditions')), 'Bill payments:')


class EnquiryAdminTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_superuser('admin', 'admin@example.com', 'pw')
        self.client.force_login(user)

    def test_change_page_shows_location_details(self):
        self.client.post(reverse('contact'), {**VALID, 'form_ts': opened_seconds_ago(30)})
        e = Enquiry.objects.get()
        response = self.client.get(reverse('admin:core_enquiry_change', args=[e.pk]))
        for text in ['Local body', 'Local contact person', 'Pattom', 'TC 12/345', 'PRA-27', 'Suresh Nair',
                     '+91 98765 43210', "Residents&#x27; association number"]:
            self.assertContains(response, text)
        self.assertContains(self.client.get(reverse('admin:core_enquiry_changelist')), 'Pattom')

    def test_older_enquiry_without_location_details_still_opens(self):
        e = Enquiry.objects.create(full_name='Old Enquiry', email='old@example.com', phone_country_code='+91',
                                   phone_number='98765 43210', country='India', property_location='Kowdiar',
                                   property_type='villa', services=['plumbing'], frequency='one-time',
                                   contact_method='email', consent=True)
        self.assertEqual(self.client.get(reverse('admin:core_enquiry_change', args=[e.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:core_enquiry_changelist')).status_code, 200)


class SharedNavigationTests(TestCase):
    def test_about_link_active_only_on_about(self):
        self.assertContains(self.client.get(reverse('about')), 'aria-current="page" href="/about/"')
        self.assertNotContains(self.client.get(reverse('contact')), 'aria-current="page" href="/about/"')

    def test_pages_render(self):
        for name in ('home', 'about', 'services', 'how_it_works', 'why_choose_us', 'service_areas', 'contact', 'privacy_policy', 'terms_conditions'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)


class ServicesPageTests(TestCase):
    def test_renders_with_shared_layout_and_active_nav(self):
        from . import content
        response = self.client.get(reverse('services'))
        self.assertContains(response, '<h1', count=1)
        self.assertContains(response, 'Complete Home Care, Under One Roof.')
        self.assertContains(response, 'aria-current="page" href="/services/"')
        self.assertContains(response, 'class="site-footer')
        for service in content.SERVICE_CATALOGUE:
            self.assertContains(response, f'id="{service["slug"]}"')
            self.assertContains(response, f'/contact/?service={service["enquiry_value"]}#enquiry-form', count=2)

    def test_every_request_link_matches_an_enquiry_service(self):
        from . import content
        valid = dict(Enquiry.SERVICES)
        for service in content.SERVICE_CATALOGUE:
            self.assertIn(service['enquiry_value'], valid, service['slug'])

    def test_unconfirmed_areas_are_not_listed_as_coverage(self):
        response = self.client.get(reverse('services'))
        self.assertContains(response, 'Coverage areas are being finalised.')
        self.assertNotContains(response, 'Areas we currently cover')


class ServicePreselectionTests(TestCase):
    def test_service_link_ticks_that_service(self):
        response = self.client.get(reverse('contact') + '?service=garden')
        self.assertContains(response, 'value="garden" checked')
        self.assertContains(response, 'Garden Maintenance is selected for you.')

    def test_unknown_service_is_ignored(self):
        response = self.client.get(reverse('contact') + '?service=<script>')
        self.assertNotContains(response, ' checked')
        self.assertContains(response, 'Select all that apply.')

    def test_plain_contact_page_has_nothing_selected(self):
        self.assertNotContains(self.client.get(reverse('contact')), 'is selected for you')


class WhyChooseUsPageTests(TestCase):
    def test_renders_all_sections_with_active_nav(self):
        response = self.client.get(reverse('why_choose_us'))
        self.assertContains(response, '<h1', count=1)
        self.assertContains(response, 'aria-current="page" href="/why-choose-us/"')
        for heading in ('Why Your Home Deserves Karyasthar.', 'More Than Maintenance.', 'What Makes Karyasthar Different?',
                        'Thousands of Miles Away', 'Care That Begins With Understanding Your Home.',
                        'Clear Communication. Informed Decisions.', 'Your Home Matters. And So Does Its Care.',
                        'Questions About Choosing Karyasthar?', 'Let Us Take Care of Your Home in Kerala.'):
            self.assertContains(response, heading)
        self.assertContains(response, 'class="site-footer')

    def test_unconfirmed_claims_are_not_shown(self):
        response = self.client.get(reverse('why_choose_us'))
        self.assertNotContains(response, 'Work Updates')
        for claim in ('24/7', 'guarantee', 'insured', 'certified', 'years of experience'):
            self.assertNotContains(response, claim)


class HowItWorksPageTests(TestCase):
    def test_renders_steps_in_order_with_active_nav(self):
        response = self.client.get(reverse('how_it_works'))
        html = response.content.decode()
        self.assertContains(response, '<h1', count=1)
        self.assertContains(response, 'aria-current="page" href="/how-it-works/"')
        self.assertContains(response, 'class="site-footer')
        order = [html.index(f'<h3 class="journey-title">{t}</h3>') for t in (
            'Submit Your Enquiry', 'Discuss Your Requirements', 'Review and Approve the Proposal', 'Get Your Property Maintained')]
        self.assertEqual(order, sorted(order))
        self.assertContains(response, 'href="/contact/#enquiry-form"')

    def test_no_unconfirmed_features_are_promised(self):
        response = self.client.get(reverse('how_it_works'))
        self.assertNotContains(response, 'Work Updates')
        for claim in ('24/7', 'real-time', 'live tracking', 'guarantee'):
            self.assertNotContains(response, claim)


class HomeHowWeWorkTests(TestCase):
    def test_four_steps_in_order_then_long_term_care(self):
        html = self.client.get(reverse('home')).content.decode()
        self.assertIn('>How We Work.</h2>', html)
        self.assertIn('We follow a systematic process to inspect, improve and maintain your property', html)
        order = ['Registration &amp; Property Inspection', 'Detailed Inspection Report',
                 'Discussion, Estimation &amp; Work Execution', 'Final Inspection &amp; Report',
                 'Monthly Inspection &amp; Long-Term Maintenance', 'id="enquiry-form"']
        positions = [html.index(text) for text in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('includes video documentation', html)
        self.assertIn('prepare a detailed cost estimate', html)
        self.assertIn('potential issues are identified early', html)

    def test_every_step_icon_exists_in_the_sprite(self):
        from .content import STEPS
        html = self.client.get(reverse('home')).content.decode()
        for icon in [step['icon'] for step in STEPS] + ['calendar']:
            self.assertIn(f'<symbol id="i-{icon}"', html)


class HomeLinkTests(TestCase):
    def test_home_link_is_a_clean_url_everywhere(self):
        for name in ('home', 'about', 'services', 'how_it_works', 'why_choose_us', 'service_areas', 'contact'):
            response = self.client.get(reverse(name))
            self.assertNotContains(response, '#top')
            self.assertContains(response, 'href="/">Home</a>')

    def test_home_link_active_only_on_homepage(self):
        self.assertContains(self.client.get(reverse('home')), 'aria-current="page" href="/">Home</a>')
        self.assertNotContains(self.client.get(reverse('about')), 'aria-current="page" href="/">Home</a>')


CONFIRMED_PATTOM = [
    {'slug': 'pattom', 'name': 'Pattom', 'district': 'Thiruvananthapuram', 'confirmed': True,
     'lat': 8.5222, 'lng': 76.9420, 'x': 318, 'y': 226, 'description': 'Test description.',
     'image': 'images/about/vision', 'alt': 'Test alt'},
    {'slug': 'kowdiar', 'name': 'Kowdiar', 'district': 'Thiruvananthapuram', 'confirmed': False,
     'lat': 8.5212, 'lng': 76.9600, 'x': 400, 'y': 204, 'description': 'Hidden.',
     'image': 'images/about/who-we-are', 'alt': 'Test alt'},
]


class ServiceAreasPageTests(TestCase):
    def test_renders_all_sections_with_shared_layout(self):
        response = self.client.get('/service-areas/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<title>Service Areas | Karyasthar Property Care</title>', html=False)
        self.assertContains(response, 'Explore the service locations of Karyasthar Property Care in Kerala.')
        self.assertContains(response, '<link rel="canonical" href="http://testserver/service-areas/">')
        self.assertContains(response, '<h1', count=1)
        self.assertContains(response, 'aria-current="page" href="/service-areas/"')
        self.assertContains(response, '<span aria-current="page">Service Areas</span>')
        self.assertContains(response, 'class="site-footer')
        for heading in ('Areas We Serve Across Kerala.', 'Local Property Care, Wherever You Need Us.',
                        'Find Your Property Location.', 'Property Care Across Our Service Network.',
                        'Complete Property Care in Our Service Areas.',
                        'Living Abroad? Your Kerala Home Still Deserves the Best Care.',
                        "Don't See Your Location Listed?", 'Your Home in Kerala. Our Responsibility.'):
            self.assertContains(response, heading)

    def test_links_to_every_service_on_the_services_page(self):
        from . import content
        response = self.client.get(reverse('service_areas'))
        for service in content.SERVICE_CATALOGUE:
            self.assertContains(response, f'href="/services/#{service["slug"]}"')

    def test_unconfirmed_locations_are_hidden(self):
        from . import content
        response = self.client.get(reverse('service_areas'))
        self.assertContains(response, 'Coverage areas are being finalised.')
        self.assertNotContains(response, 'class="area-cards"')
        self.assertNotContains(response, 'class="kerala-pin"')
        self.assertNotContains(response, 'kerala-key--area')
        for area in content.SERVICE_AREAS:
            self.assertFalse(area['confirmed'], 'update this test once locations are confirmed')
            self.assertNotContains(response, area['name'])

    def test_confirmed_location_gets_a_card_marker_and_enquiry_link(self):
        from . import content
        with mock.patch.object(content, 'SERVICE_AREAS', CONFIRMED_PATTOM):
            response = self.client.get(reverse('service_areas'))
        self.assertContains(response, '<h3 class="area-card-title">Pattom</h3>')
        self.assertContains(response, 'href="/contact/?location=Pattom%2C+Thiruvananthapuram#enquiry-form"')
        self.assertContains(response, 'class="kerala-pin"', count=1)
        self.assertContains(response, 'We currently serve Pattom, Thiruvananthapuram.')
        self.assertNotContains(response, 'Kowdiar')
        self.assertNotContains(response, 'Coverage areas are being finalised.')

    def test_location_link_fills_in_the_contact_form(self):
        response = self.client.get(reverse('contact') + '?location=Pattom%2C+Thiruvananthapuram')
        self.assertContains(response, 'value="Pattom, Thiruvananthapuram"')

    def test_location_prefill_is_escaped_and_trimmed(self):
        response = self.client.get(reverse('contact') + '?location=' + '"><script>x</script>' + 'a' * 300)
        self.assertNotContains(response, '<script>x</script>')
        self.assertContains(response, 'value="&quot;&gt;&lt;script&gt;x&lt;/script&gt;' + 'a' * 140 + '"')

    def test_location_box_opens_the_existing_enquiry_form(self):
        response = self.client.get(reverse('service_areas'))
        self.assertContains(response, 'action="/contact/#enquiry-form" method="get"')
        self.assertContains(response, 'name="location"')

    def test_no_unconfirmed_claims(self):
        response = self.client.get(reverse('service_areas'))
        for claim in ('24/7', 'real-time', 'live tracking', 'guarantee', 'monitoring'):
            self.assertNotContains(response, claim)

    def test_no_template_comments_leak_into_pages(self):
        for name in ('home', 'about', 'services', 'how_it_works', 'why_choose_us', 'service_areas', 'contact'):
            self.assertNotContains(self.client.get(reverse(name)), '{#', msg_prefix=name)


class SmoothScrollTests(TestCase):
    PAGES = ['home', 'about', 'services', 'how_it_works', 'why_choose_us', 'service_areas', 'contact', 'privacy_policy', 'terms_conditions']

    def test_every_page_gets_the_single_shared_setup(self):
        for name in self.PAGES:
            html = self.client.get(reverse(name)).content.decode()
            self.assertEqual(html.count('vendor/lenis/lenis.css'), 1, name)
            self.assertEqual(html.count('data-lenis-src="/static/vendor/lenis/lenis.min.js"'), 1, name)
            # main.js loads the script on demand, so it is never a blocking <script> on the page
            self.assertNotIn('<script src="/static/vendor/lenis/lenis.min.js"', html, name)

    def test_vendored_files_are_served(self):
        from django.contrib.staticfiles import finders
        for path in ('vendor/lenis/lenis.min.js', 'vendor/lenis/lenis.css', 'vendor/lenis/LICENSE'):
            self.assertIsNotNone(finders.find(path), path)

    def test_main_js_keeps_native_scrolling_for_touch_and_reduced_motion(self):
        from django.contrib.staticfiles import finders
        js = open(finders.find('js/main.js'), encoding='utf-8').read()
        self.assertIn("'(any-pointer: fine) and (prefers-reduced-motion: no-preference)'", js)
        self.assertEqual(js.count('new Lenis('), 1)


class LegalPageTests(TestCase):
    """Privacy Policy and Terms & Conditions. Several tests pin the facts the wording relies on, so the
    policy cannot silently drift from what the website actually does."""

    PAGES = {
        'privacy_policy': ('Privacy Policy | Karyasthar Property Care', 'PRIVACY_SECTIONS'),
        'terms_conditions': ('Terms &amp; Conditions | Karyasthar Property Care', 'TERMS_SECTIONS'),
    }
    ALL_PAGES = ['home', 'about', 'services', 'how_it_works', 'why_choose_us', 'service_areas', 'contact',
                 'privacy_policy', 'terms_conditions']

    def setUp(self):
        from . import content
        self.content = content

    def test_pages_render_with_seo_basics(self):
        for name, (title, _) in self.PAGES.items():
            url = reverse(name)
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, f'<title>{title}</title>')
            self.assertContains(response, '<h1', count=1)
            self.assertContains(response, f'<link rel="canonical" href="http://testserver{url}">')
            self.assertContains(response, '"@type": "BreadcrumbList"')
            self.assertContains(response, 'href="/">Home</a></li>')
            self.assertContains(response, 'css/pages/legal.css')
        self.assertEqual(reverse('terms_conditions'), '/terms-and-conditions/')

    def test_meta_descriptions(self):
        self.assertContains(self.client.get(reverse('privacy_policy')), '<meta name="description" content="Read the Privacy Policy of Karyasthar Property Care to understand how we collect, use, store and protect your personal information when you use our website or submit an enquiry.">')
        self.assertContains(self.client.get(reverse('terms_conditions')), '<meta name="description" content="Review the Terms and Conditions governing the use of the Karyasthar Property Care website, service enquiries, maintenance coordination and customer responsibilities.">')

    def test_contents_match_the_section_headings_in_order(self):
        import re
        for name, (_, attr) in self.PAGES.items():
            html = self.client.get(reverse(name)).content.decode()
            sections = getattr(self.content, attr)
            headings = re.findall(r'<section class="legal-section[^"]*" id="([^"]+)"[^>]*>\s*<h2 id="\1-title">([^<]+)</h2>', html)
            self.assertEqual([(i, t.replace('&#x27;', "'")) for i, t in headings], sections, name)
            for anchor, title in sections:
                self.assertIn(f'<li><a href="#{anchor}">{title.replace(chr(39), "&#x27;")}</a></li>', html)

    def test_pages_link_to_each_other_and_footer_links_both(self):
        privacy = self.client.get(reverse('privacy_policy'))
        terms = self.client.get(reverse('terms_conditions'))
        self.assertContains(privacy, 'href="/terms-and-conditions/"')
        self.assertContains(terms, 'href="/privacy-policy/"')
        for name in self.ALL_PAGES:
            response = self.client.get(reverse(name))
            self.assertContains(response, '<li><a href="/privacy-policy/">Privacy Policy</a></li>', msg_prefix=name)
            self.assertContains(response, '<li><a href="/terms-and-conditions/">Terms &amp; Conditions</a></li>', msg_prefix=name)

    def test_unconfirmed_details_are_never_shown(self):
        for name in self.PAGES:
            html = self.client.get(reverse(name)).content.decode()
            main = html[html.index('<main'):html.index('</main>')]
            for text in ('info@example.com', 'XXXXX', 'None', 'PLACEHOLDER', 'placeholder', 'Last updated', 'governed by'):
                self.assertNotIn(text, main, f'{name}: {text}')
            self.assertIn('Karyasthar Property Care', main)

    def test_confirmed_details_appear_once_set(self):
        import datetime
        confirmed = {
            'privacy_last_updated': datetime.date(2027, 1, 15), 'terms_last_updated': datetime.date(2027, 1, 20),
            'legal_entity_name': 'Karyasthar Example LLP', 'privacy_email': 'privacy@karyasthar.test',
            'hosting_location': 'India', 'payment_terms': 'Payment is due on completion.',
            'governing_law': 'the laws of India',
        }
        with mock.patch.dict(self.content.LEGAL, confirmed):
            privacy = self.client.get(reverse('privacy_policy'))
            self.assertContains(privacy, 'Last updated <time datetime="2027-01-15">15 January 2027</time>')
            self.assertContains(privacy, 'href="mailto:privacy@karyasthar.test"')
            self.assertContains(privacy, 'hosted on servers located in India')
            self.assertContains(privacy, 'Karyasthar Example LLP')
            terms = self.client.get(reverse('terms_conditions'))
            self.assertContains(terms, '<time datetime="2027-01-20">')
            self.assertContains(terms, 'Payment is due on completion.')
            self.assertContains(terms, 'These Terms are governed by the laws of India.')

    def test_no_invented_commercial_or_compliance_claims(self):
        for name in self.PAGES:
            html = self.client.get(reverse(name)).content.decode().lower()
            html = html[html.index('<main'):html.index('</main>')]
            for claim in ('24/7', '₹', ' rs. ', ' inr ', '% advance', 'refund within', 'insured', 'certified', 'iso ',
                          'fully compliant', 'we guarantee', 'pay online', 'book online'):
                self.assertNotIn(claim, html, f'{name}: {claim}')

    # --- Facts the Privacy Policy states about the website ---

    def test_no_analytics_or_advertising_tools_anywhere(self):
        for name in self.ALL_PAGES:
            html = self.client.get(reverse(name)).content.decode()
            for tool in ('googletagmanager', 'google-analytics', 'gtag(', 'fbq(', 'connect.facebook.net', 'hotjar', 'clarity.ms'):
                self.assertNotIn(tool, html, f'{name}: {tool}')

    def test_google_map_pages_match_the_policy(self):
        maps = [name for name in self.ALL_PAGES if 'map-embed-frame' in self.client.get(reverse(name)).content.decode()]
        self.assertEqual(maps, ['home', 'services', 'contact'])
        self.assertContains(self.client.get(reverse('privacy_policy')), 'our Home, Our Services and Contact pages include an embedded Google Map')

    def test_enquiry_form_fields_match_the_policy(self):
        from .forms import EnquiryForm
        self.assertEqual(
            [f for f in EnquiryForm.base_fields if f not in ('website', 'form_ts')],
            ['full_name', 'email', 'phone_country_code', 'phone_number', 'country', 'property_location',
             'property_type', 'district', 'taluk', 'village', 'house_number', 'local_body_type', 'local_body_name',
             'ward_number', 'residents_association_number', 'local_contact_name', 'local_contact_phone',
             'services', 'bill_types', 'other_bill_details', 'frequency', 'contact_method', 'message', 'consent'],
            'The enquiry form changed: update "Information We Collect" in the Privacy Policy.')

    def test_deploy_check_lists_unconfirmed_legal_details(self):
        from .checks import legal_pages_confirmed
        warnings = legal_pages_confirmed()
        self.assertTrue(any('privacy_last_updated' in w.msg for w in warnings))
        with mock.patch.dict(self.content.LEGAL, {k: 'x' for k in self.content.LEGAL}), \
                mock.patch.dict(self.content.CONTACT, {'is_placeholder': False}):
            self.assertEqual(legal_pages_confirmed(), [])


class StaticSiteBuildTests(TestCase):
    """GitHub Pages preview export (manage.py build_static_site)."""

    def test_live_site_is_not_marked_as_preview(self):
        home = self.client.get(reverse('home')).content.decode()
        self.assertNotIn('noindex', home)
        self.assertNotIn('data-preview', self.client.get(reverse('contact')).content.decode())

    def test_build_writes_every_page_under_the_base_path(self):
        import shutil
        from io import StringIO
        from pathlib import Path

        from django.conf import settings
        from django.core.management import call_command

        out = Path(settings.BASE_DIR) / '_site_test'
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        call_command('build_static_site', out=str(out), base_path='/preview-repo/', host='example.github.io',
                     stdout=StringIO())

        for page in ['', 'about/', 'services/', 'how-it-works/', 'why-choose-us/', 'service-areas/', 'contact/',
                     'privacy-policy/', 'terms-and-conditions/']:
            self.assertTrue((out / page / 'index.html').exists(), page)
        self.assertTrue((out / 'static' / 'css' / 'style.css').exists())
        self.assertTrue((out / '.nojekyll').exists())

        about = (out / 'about' / 'index.html').read_text(encoding='utf-8')
        self.assertIn('href="/preview-repo/contact/#enquiry-form"', about)
        self.assertIn('src="/preview-repo/static/', about)
        self.assertIn('<link rel="canonical" href="https://example.github.io/preview-repo/about/">', about)
        self.assertIn('<meta name="robots" content="noindex, nofollow">', about)
        self.assertNotRegex(about, r'(href|src|action)="/(?!preview-repo/)[a-z]')
        self.assertIn('data-preview', (out / 'contact' / 'index.html').read_text(encoding='utf-8'))
        # Rendering under a base path must not leak into later requests.
        self.assertContains(self.client.get(reverse('about')), 'href="/contact/#enquiry-form"')
