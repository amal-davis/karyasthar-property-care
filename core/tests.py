import time
from unittest import mock

from django.conf import settings
from django.core import signing
from django.test import Client, TestCase
from django.urls import reverse
from django.utils.html import escape

from . import locations
from .forms import _TS_SALT
from .models import Enquiry


def opened_seconds_ago(seconds):
    return signing.dumps(time.time() - seconds, salt=_TS_SALT)


VALID = {
    'full_name': '  Anil   Kumar ',
    'email': 'anil@example.com',
    'phone_country_code': 'AE',   # the form sends the ISO code; the enquiry stores +971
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
                       '03</span> Local Contact Person', 'id="f-bills"', 'Submit Enquiry']:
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
        from .models import Service
        for key in Service.objects.on_website().values_list('enquiry_key', flat=True):
            self.assertIn(f'data-preselect-service="{key}"', html)
            self.assertIn(f'name="services" value="{key}"', html)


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

    def test_every_country_code_is_offered(self):
        from .country_codes import COUNTRIES
        response = self.client.get(reverse('contact'))
        self.assertGreater(len(COUNTRIES), 240)
        self.assertContains(response, '<option value="IN" data-dial="+91"')
        self.assertContains(response, 'Brazil (+55)')
        self.assertContains(response, 'vendor/flag-icons/')
        for code, _name, _dial in COUNTRIES:   # a flag for every country
            self.assertTrue((settings.BASE_DIR / 'static' / 'vendor' / 'flag-icons' / f'{code.lower()}.svg').exists(), code)

    def test_country_code_is_stored_as_dialling_code(self):
        self.post(phone_country_code='CA', phone_number='416 555 0199')
        self.assertEqual(Enquiry.objects.get().full_phone, '+1 416 555 0199')

    def test_country_code_must_come_from_the_list(self):
        self.assertContains(self.post(phone_country_code='+91'), 'Please choose a country code from the list.')
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_choice_is_kept_after_an_error(self):
        response = self.post(phone_country_code='GB', email='not-an-email')
        self.assertContains(response, '<option value="GB" data-dial="+44" selected>')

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

    def test_property_details_is_one_section_in_the_client_order(self):
        for page in ['home', 'contact']:
            html = self.client.get(reverse(page)).content.decode()
            order = ['02</span> Property Details', 'id="f-type"', 'id="f-district"', 'id="f-taluk"', 'id="f-village"',
                     'id="f-body-type"', 'id="f-body-name"', 'id="f-ward"', 'id="f-house"', 'id="f-ra"',
                     'id="f-location"', '03</span> Local Contact Person', '04</span> Services Needed',
                     '05</span> How Should We Reach You?']
            for marker in order:
                self.assertEqual(html.count(marker), 1, (page, marker))
            positions = [html.index(marker) for marker in order]
            self.assertEqual(positions, sorted(positions), page)
            self.assertNotIn('Property Location and Address Details', html)
            # one fieldset holds every Property Details field
            section = html[html.index('02</span> Property Details'):html.index('03</span> Local Contact Person')]
            self.assertEqual(section.count('</fieldset>'), 1, page)

    def test_local_body_names_match_the_client_lists(self):
        bodies = locations.LOCAL_BODIES['Thiruvananthapuram']
        self.assertEqual([k for k, _ in locations.LOCAL_BODY_TYPES], ['panchayat', 'municipality', 'corporation'])
        self.assertEqual(len(bodies['panchayat']), 73)
        self.assertEqual(len(set(bodies['panchayat'])), 73)
        self.assertEqual((bodies['panchayat'][0], bodies['panchayat'][-1]), ('ANJUTENGU', 'VELLARADA'))
        self.assertEqual(bodies['municipality'], ['Attingal', 'Nedumangadu', 'Neyyattinkara', 'Varkala'])
        self.assertEqual(bodies['corporation'], ['Thiruvananthapuram'])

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

    def test_admin_uses_the_unfold_theme(self):
        from django.contrib import admin
        from unfold.sites import UnfoldAdminSite
        self.assertIsInstance(admin.site, UnfoldAdminSite)
        Enquiry.objects.create(full_name='Waiting', email='w@example.com', phone_country_code='+91',
                               phone_number='98765 43210', country='India', property_location='Kowdiar',
                               property_type='villa', services=['plumbing'], frequency='one-time',
                               contact_method='email', consent=True)
        response = self.client.get(reverse('admin:core_enquiry_changelist'))
        self.assertContains(response, 'unfold/')
        self.assertContains(response, 'Karyasthar Property Care')
        self.assertContains(response, 'All enquiries')
        from .admin import environment_callback, new_enquiries_badge
        self.assertEqual(new_enquiries_badge(None), 1)
        with self.settings(DEBUG=True):
            self.assertEqual(environment_callback(None), ['Development', 'warning'])
        self.assertIsNone(environment_callback(None))   # the live site (DEBUG off) shows no label

    def test_filters_and_user_pages_open(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.get(username='admin')
        for url in [reverse('admin:core_enquiry_changelist') + '?status=new&created_at__gte=2026-01-01',
                    reverse('admin:core_enquiry_add'),
                    reverse('admin:auth_user_changelist'),
                    reverse('admin:auth_user_add'),
                    reverse('admin:auth_user_change', args=[user.pk]),
                    reverse('admin:auth_user_password_change', args=[user.pk]),
                    reverse('admin:auth_group_changelist'),
                    reverse('admin:auth_group_add'),
                    reverse('admin:index')]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_login_page_is_themed(self):
        self.client.logout()
        response = self.client.get(reverse('admin:login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'unfold/')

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
        from .models import Service
        for service in Service.objects.on_website():
            self.assertContains(response, f'id="{service.slug}"')
            self.assertContains(response, f'/contact/?service={service.enquiry_key}#enquiry-form', count=2)

    def test_every_request_link_matches_an_enquiry_service(self):
        from . import content
        from .models import Service
        valid = dict(Service.enquiry_choices())
        for service in Service.objects.on_website():
            self.assertIn(service.enquiry_key, valid, service.slug)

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
        from .models import Service
        response = self.client.get(reverse('service_areas'))
        for slug in Service.objects.on_website().values_list('slug', flat=True):
            self.assertContains(response, f'href="/services/#{slug}"')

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
        # Hero slide photos (uploaded media) are exported and linked under the base path.
        home = (out / 'index.html').read_text(encoding='utf-8')
        self.assertIn('src="/preview-repo/media/hero/hero-villa-1920.webp"', home)
        self.assertTrue((out / 'media' / 'hero' / 'hero-villa-1920.webp').exists())
        self.assertIn('src="/preview-repo/media/services/plumbing-640.webp"', home)
        self.assertTrue((out / 'media' / 'services' / 'detail-plumbing-1200.webp').exists())
        # Rendering under a base path must not leak into later requests.
        self.assertContains(self.client.get(reverse('about')), 'href="/contact/#enquiry-form"')


class CsrfTests(TestCase):
    """The enquiry form keeps Django's CSRF protection and survives a login in another tab."""

    TOKEN = r'name="csrfmiddlewaretoken" value="([^"]+)'

    def setUp(self):
        import re
        self.re = re
        self.client = Client(enforce_csrf_checks=True)

    def open_form(self, url):
        html = self.client.get(url).content.decode()
        return self.re.search(self.TOKEN, html).group(1)

    def login_in_another_tab(self):
        from django.contrib.auth import get_user_model
        get_user_model().objects.create_superuser('staff', 'staff@example.com', 'pw-Staff-123')
        token = self.open_form(reverse('admin:login'))
        self.client.post(reverse('admin:login'), {'username': 'staff', 'password': 'pw-Staff-123',
                                                  'csrfmiddlewaretoken': token})

    def post(self, url, token):
        return self.client.post(url, {**VALID, 'form_ts': opened_seconds_ago(30), 'csrfmiddlewaretoken': token})

    def test_pages_with_the_form_set_a_readable_csrf_cookie(self):
        for url in (reverse('home'), reverse('contact')):
            with self.subTest(url=url):
                self.client.cookies.clear()
                response = self.client.get(url)
                self.assertIn('csrftoken', response.cookies)
                self.assertFalse(response.cookies['csrftoken']['httponly'])   # contact.js reads it
                self.assertContains(response, 'data-csrf-cookie="csrftoken"')
                self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_valid_enquiry_with_the_page_token_is_saved(self):
        for url in (reverse('home'), reverse('contact')):
            with self.subTest(url=url):
                Enquiry.objects.all().delete()
                self.client = Client(enforce_csrf_checks=True)   # a fresh visitor for each page
                response = self.post(url, self.open_form(url))
                self.assertRedirects(response, url + '#enquiry-form', fetch_redirect_response=False)
                self.assertEqual(Enquiry.objects.count(), 1)

    def test_invalid_enquiry_still_shows_validation_errors(self):
        url = reverse('contact')
        token = self.open_form(url)
        response = self.client.post(url, {**VALID, 'email': 'bad', 'form_ts': opened_seconds_ago(30),
                                          'csrfmiddlewaretoken': token})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please check the highlighted fields')
        self.assertFalse(Enquiry.objects.exists())

    def test_login_in_another_tab_makes_the_printed_token_stale(self):
        """The reported bug: without the fix in contact.js, this is the 403 'CSRF token from POST incorrect'."""
        url = reverse('home')
        stale = self.open_form(url)
        self.login_in_another_tab()
        with self.assertLogs('django.security.csrf', 'WARNING') as logs:
            response = self.post(url, stale)
        self.assertEqual(response.status_code, 403)
        self.assertIn('CSRF token from POST incorrect', logs.output[0])
        # Friendly page instead of Django's bare 403, with the way back to the form. Nothing saved.
        self.assertContains(response, 'Please Try Again.', status_code=403)
        self.assertContains(response, 'href="/#enquiry-form"', status_code=403)
        self.assertNotContains(response, 'CSRF verification failed', status_code=403)
        self.assertFalse(Enquiry.objects.exists())

    def test_token_copied_from_the_current_cookie_is_accepted(self):
        """What contact.js does before sending: use the browser's current csrftoken cookie."""
        url = reverse('contact')
        self.open_form(url)
        self.login_in_another_tab()
        response = self.post(url, self.client.cookies['csrftoken'].value)
        self.assertRedirects(response, url + '#enquiry-form', fetch_redirect_response=False)
        self.assertEqual(Enquiry.objects.count(), 1)

    def test_csrf_protection_is_not_weakened(self):
        from django.conf import settings
        from . import views
        self.assertIn('django.middleware.csrf.CsrfViewMiddleware', settings.MIDDLEWARE)
        for view in (views.home, views.contact):
            self.assertFalse(getattr(view, 'csrf_exempt', False))
        self.assertNotIn('*', ''.join(settings.CSRF_TRUSTED_ORIGINS))
        url = reverse('contact')
        self.open_form(url)
        for token in ('', 'x' * 64):   # missing or forged token is still refused
            with self.subTest(token=token), self.assertLogs('django.security.csrf', 'WARNING'):
                self.assertEqual(self.post(url, token).status_code, 403)
        self.assertFalse(Enquiry.objects.exists())

    def test_real_deployment_turns_debug_off_and_secures_cookies(self):
        import json
        import os
        import subprocess
        import sys
        code = ('import json, django; from django.conf import settings as s; django.setup(); '
                'print(json.dumps([s.DEBUG, s.CSRF_COOKIE_SECURE, s.SESSION_COOKIE_SECURE, s.ALLOWED_HOSTS]))')
        env = {**os.environ, 'DJANGO_SETTINGS_MODULE': 'config.settings', 'DJANGO_SECRET_KEY': 'test-only-key',
               'DJANGO_ALLOWED_HOSTS': 'example.com, www.example.com'}
        env.pop('DJANGO_DEBUG', None)
        out = subprocess.run([sys.executable, '-c', code], env=env, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.stdout), [False, True, True, ['example.com', 'www.example.com']])


class TestimonialTests(TestCase):
    """Home page testimonials come from the database and are managed in the admin."""

    def add(self, **fields):
        from .models import Testimonial
        data = {'name': 'Priya V.', 'detail': 'NRI homeowner, Muscat', 'quote': 'Real review text.', 'rating': 4,
                'is_sample': False, 'is_published': True, 'order': 1}
        return Testimonial.objects.create(**{**data, **fields})

    def test_sample_testimonials_are_added_by_the_migration(self):
        from .models import Testimonial
        samples = Testimonial.objects.filter(is_sample=True, is_published=True)
        self.assertEqual(samples.count(), 6)
        html = self.client.get(reverse('home')).content.decode()
        self.assertEqual(html.count('<span class="sample-tag">Sample</span>'), 6)
        self.assertIn('Reviews marked "Sample" are placeholders', html)
        self.assertIn('Rahul M.', html)
        self.assertIn('aria-label="Rated 5 out of 5"', html)

    def test_admin_added_testimonial_shows_in_order_and_hidden_ones_do_not(self):
        from .models import Testimonial
        Testimonial.objects.all().delete()
        self.add(name='Second', order=20)
        self.add(name='First', order=10, rating=None)
        self.add(name='Hidden', is_published=False)
        html = self.client.get(reverse('home')).content.decode()
        self.assertLess(html.index('<strong>First</strong>'), html.index('<strong>Second</strong>'))
        self.assertNotIn('Hidden', html)
        self.assertNotIn('sample-tag', html)
        self.assertNotIn('Reviews marked "Sample"', html)   # no sample note when only real reviews are shown
        self.assertEqual(html.count('class="testimonial-rating"'), 1)   # no stars without a rating
        self.assertIn('aria-label="2 of 2"', html)

    def test_section_is_left_out_when_nothing_is_published(self):
        from .models import Testimonial
        Testimonial.objects.update(is_published=False)
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'id="testimonials"')

    def test_quote_is_escaped(self):
        self.add(name='<b>X</b>', quote='<script>alert(1)</script>')
        html = self.client.get(reverse('home')).content.decode()
        self.assertNotIn('<script>alert(1)</script>', html)
        self.assertIn('&lt;script&gt;', html)

    def test_admin_can_manage_testimonials(self):
        from django.contrib.auth import get_user_model
        from .models import Testimonial
        self.client.force_login(get_user_model().objects.create_superuser('admin', 'a@example.com', 'pw'))
        changelist = self.client.get(reverse('admin:core_testimonial_changelist'))
        self.assertContains(changelist, 'Rahul M.')
        self.assertContains(changelist, 'Testimonials')
        self.assertEqual(self.client.get(reverse('admin:core_testimonial_add')).status_code, 200)
        response = self.client.post(reverse('admin:core_testimonial_add'), {
            'name': 'Admin Added', 'detail': 'Homeowner, Kowdiar', 'quote': 'Added from the admin.', 'rating': '5',
            'is_published': 'on', 'order': '1'})
        self.assertEqual(response.status_code, 302)
        added = Testimonial.objects.get(name='Admin Added')
        self.assertFalse(added.is_sample)
        self.assertContains(self.client.get(reverse('home')), 'Added from the admin.')


class HeroSlideTests(TestCase):
    """The home page hero slider comes from the database and is managed in the admin."""

    @staticmethod
    def photo(width=2400, height=1600, fmt='JPEG', name='photo.jpg'):
        from io import BytesIO
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        buffer = BytesIO()
        Image.new('RGB', (width, height), (40, 120, 60)).save(buffer, fmt)
        return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/jpeg')

    def setUp(self):
        import tempfile
        self.media = tempfile.mkdtemp()
        self.addCleanup(__import__('shutil').rmtree, self.media, ignore_errors=True)

    def test_the_original_three_slides_are_migrated(self):
        from .models import HeroSlide
        self.assertEqual(HeroSlide.objects.count(), 3)
        html = self.client.get(reverse('home')).content.decode()
        self.assertEqual(html.count('id="hero-slide-'), 3)
        self.assertIn('src="/media/hero/hero-villa-1920.webp"', html)
        self.assertIn('imagesrcset="/media/hero/hero-villa-960.webp 960w', html)      # preload of slide 1
        self.assertIn('data-src="/media/hero/hero-interior-1920.webp"', html)         # later slides deferred
        self.assertIn('<h1 class="hero-title hero-anim" lang="en">Are you abroad?<br> Your home is safe with us.</h1>', html)
        self.assertIn('hero-title--ml" lang="ml">', html)
        self.assertIn('hero-slide--strong-shade', html)
        self.assertIn('href="#enquiry-form">Request a Service', html)
        self.assertIn('href="/contact/">Contact Us</a>', html)        # was a broken #contact link
        self.assertNotIn('href="#contact"', html)
        self.assertEqual(html.count('data-hero-dot='), 3)

    def test_order_publishing_and_single_or_no_slide(self):
        from .models import HeroSlide
        HeroSlide.objects.filter(indicator='NRI homeowners').update(order=1)
        html = self.client.get(reverse('home')).content.decode()
        self.assertLess(html.index('/media/hero/hero-roof-care-1920'), html.index('/media/hero/hero-villa-1920'))
        HeroSlide.objects.exclude(indicator='Home care').update(is_published=False)
        html = self.client.get(reverse('home')).content.decode()
        self.assertEqual(html.count('id="hero-slide-'), 1)
        self.assertNotIn('hero-controls', html)                    # no arrows or dots for a single slide
        HeroSlide.objects.update(is_published=False)
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-hero-slider')
        self.assertContains(response, 'assurance-bar')

    def test_links_resolve_and_custom_link_wins(self):
        from .models import HeroSlide
        slide = HeroSlide(primary_link='services', secondary_link='#about', secondary_url='https://example.com/x')
        self.assertEqual(slide.primary_href, '/services/')
        self.assertEqual(slide.secondary_href, 'https://example.com/x')

    def test_upload_in_admin_makes_web_copies_and_shows_on_home(self):
        from django.contrib.auth import get_user_model
        from PIL import Image
        from .models import HeroSlide
        self.client.force_login(get_user_model().objects.create_superuser('admin', 'a@example.com', 'pw'))
        with self.settings(MEDIA_ROOT=self.media):
            self.assertEqual(self.client.get(reverse('admin:core_heroslide_add')).status_code, 200)
            response = self.client.post(reverse('admin:core_heroslide_add'), {
                'indicator': 'Gardens', 'label': 'Garden care', 'title_line_1': 'Green and tidy',
                'title_line_2': '', 'title_language': 'en', 'text': 'Lawns and plants looked after.',
                'image': self.photo(), 'image_alt': 'A tidy garden', 'image_position': '50% 50%',
                'overlay': 'standard', 'primary_label': 'Ask about garden care', 'primary_link': '#enquiry-form',
                'primary_url': '', 'secondary_label': '', 'secondary_link': '#services', 'secondary_url': '',
                'is_published': 'on', 'order': '5'})
            self.assertEqual(response.status_code, 302, response.content[:2000])
            slide = HeroSlide.objects.get(indicator='Gardens')
            for field, width in (('image_large', 1920), ('image_small', 960)):
                with Image.open(getattr(slide, field).path) as image:
                    self.assertEqual((image.format, image.width), ('WEBP', width))
            html = self.client.get(reverse('home')).content.decode()
            self.assertLess(html.index('Green and tidy'), html.index('Are you abroad?'))   # order 5 comes first
            self.assertIn(f'src="{slide.image_large.url}"', html)
            self.assertNotIn('hero-btn-secondary', html)
            changelist = self.client.get(reverse('admin:core_heroslide_changelist'))
            self.assertContains(changelist, slide.image_small.url)

    def test_replacing_and_deleting_a_photo_removes_old_files(self):
        import os
        from django.core.files.base import ContentFile
        from .models import HeroSlide
        with self.settings(MEDIA_ROOT=self.media):
            slide = HeroSlide(indicator='T', title_line_1='T', image_alt='x', primary_label='Go')
            slide.image.save('first.jpg', ContentFile(self.photo().read()), save=False)
            slide.save()
            old = [slide.image.path, slide.image_large.path, slide.image_small.path]
            self.assertTrue(all(os.path.exists(p) for p in old))
            slide.image.save('second.png', ContentFile(self.photo(2000, 1200, 'PNG').read()), save=False)
            slide.save()
            self.assertFalse(any(os.path.exists(p) for p in old))
            new = [slide.image.path, slide.image_large.path, slide.image_small.path]
            self.assertTrue(all(os.path.exists(p) for p in new))
            HeroSlide.objects.filter(pk=slide.pk).delete()        # bulk delete, as from the admin list
            self.assertFalse(any(os.path.exists(p) for p in new))

    def test_photo_must_be_wide_and_landscape(self):
        from django.core.exceptions import ValidationError
        from .images import validate_hero_photo
        validate_hero_photo(self.photo(1920, 1080))
        for size, message in (((800, 500), 'at least 1200 px wide'), ((1400, 2000), 'landscape')):
            with self.subTest(size=size), self.assertRaisesMessage(ValidationError, message):
                validate_hero_photo(self.photo(*size))


class ServiceTests(TestCase):
    """Services come from the database and are managed in the admin (Website content > Services)."""

    def setUp(self):
        import shutil, tempfile
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media, ignore_errors=True)

    def test_the_original_services_are_migrated(self):
        from .models import Service
        self.assertEqual(Service.objects.on_website().count(), 7)
        self.assertEqual(list(Service.objects.in_enquiry_form().values_list('enquiry_key', flat=True)), [
            'plumbing', 'electrical', 'home-cleaning', 'deep-cleaning', 'general-repairs', 'carpentry', 'painting',
            'garden', 'property-maintenance', 'bill-payments', 'other'])        # same options, same order as before
        plumbing = Service.objects.get(slug='plumbing')
        self.assertEqual(plumbing.activities_list[0], 'Tap and faucet repairs')
        self.assertEqual(len(plumbing.includes_list), 4)
        self.assertEqual(Service.objects.get(slug='electrical').card_title, 'Electrical Services')

    def test_pages_show_database_services(self):
        home = self.client.get(reverse('home')).content.decode()
        self.assertIn('src="/media/services/plumbing-640.webp"', home)
        self.assertIn('<h3 class="service-title">Electrical Services</h3>', home)
        self.assertIn('Request bill payments', home)
        services = self.client.get(reverse('services')).content.decode()
        self.assertIn('srcset="/media/services/detail-garden-640.webp 640w, /media/services/detail-garden-1200.webp 1200w"', services)
        self.assertIn('id="property-maintenance"', services)
        self.assertIn('Tap and faucet repairs', services)
        self.assertIn('href="/services/#plumbing">Plumbing Services</a>', home)        # footer
        self.assertNotIn('id="carpentry"', services)                                    # form-only option
        contact = self.client.get(reverse('contact')).content.decode()
        self.assertIn('name="services" value="carpentry"', contact)

    def test_hiding_editing_and_reordering(self):
        from .models import Service
        Service.objects.filter(slug='garden').update(is_published=False)
        Service.objects.filter(slug='bill-payments').update(order=1, title='Bills Paid For You')
        services = self.client.get(reverse('services')).content.decode()
        self.assertNotIn('id="garden"', services)
        self.assertLess(services.index('id="bill-payments"'), services.index('id="plumbing"'))
        self.assertIn('Bills Paid For You', services)
        contact = self.client.get(reverse('contact')).content.decode()
        self.assertIn('name="services" value="garden"', contact)          # still offered in the form
        self.assertLess(contact.index('value="bill-payments"'), contact.index('value="plumbing"'))
        Service.objects.filter(slug='garden').update(in_enquiry_form=False)
        contact = self.client.get(reverse('contact')).content.decode()
        self.assertNotIn('value="garden"', contact)
        response = self.client.post(reverse('contact'), {**VALID, 'form_ts': opened_seconds_ago(30), 'services': ['garden']})
        self.assertContains(response, 'Please check the highlighted fields')    # retired keys are refused

    def test_retired_services_keep_their_name_in_old_enquiries(self):
        from .models import Service
        enquiry = Enquiry.objects.create(full_name='A', email='a@example.com', services=['carpentry', 'gone'])
        Service.objects.filter(enquiry_key='carpentry').update(in_enquiry_form=False, form_label='Carpentry work')
        self.assertEqual(enquiry.services_display(), 'Carpentry work, gone')

    def test_published_service_needs_its_website_content(self):
        from django.core.exceptions import ValidationError
        from .models import Service
        service = Service(title='Pest Control', short_name='Pest control', slug='pest-control',
                          enquiry_key='pest-control', form_label='Pest Control', is_published=True)
        with self.assertRaises(ValidationError) as caught:
            service.full_clean()
        self.assertIn('card_image', caught.exception.message_dict)
        service.is_published = False
        service.full_clean()                                    # a form-only option needs no photos

    def add_in_admin(self, **extra):
        from django.contrib.auth import get_user_model
        self.client.force_login(get_user_model().objects.create_superuser('admin', 'a@example.com', 'pw'))
        data = {
            'title': 'Pest Control Services', 'home_title': '', 'short_name': 'Pest control', 'slug': 'pest-control',
            'icon': 'search', 'description': 'Termite and pest checks.', 'includes': 'Termite inspection\nAnt control',
            'card_image': HeroSlideTests.photo(1600, 1200, name='card.jpg'), 'card_alt': 'A pest inspection',
            'summary': 'Keep pests away.', 'intro': 'We arrange pest checks.', 'activities': 'Termites\nRodents',
            'detail_image': HeroSlideTests.photo(1600, 1200, name='detail.jpg'), 'detail_alt': 'A sprayer',
            'form_label': 'Pest Control', 'enquiry_key': 'pest-control', 'is_published': 'on',
            'in_enquiry_form': 'on', 'order': '35', **extra}
        return self.client.post(reverse('admin:core_service_add'), data)

    def test_add_a_service_in_the_admin(self):
        from PIL import Image
        from .models import Service
        with self.settings(MEDIA_ROOT=self.media):
            self.assertEqual(self.client.get(reverse('admin:core_service_changelist')).status_code, 302)  # login needed
            response = self.add_in_admin()
            self.assertEqual(response.status_code, 302, response.content[:3000])
            service = Service.objects.get(slug='pest-control')
            for field, width in (('card_large', 1200), ('card_small', 640), ('detail_large', 1200), ('detail_small', 640)):
                with Image.open(getattr(service, field).path) as image:
                    self.assertEqual((image.format, image.width), ('WEBP', width))
            home = self.client.get(reverse('home')).content.decode()
            self.assertIn('Pest Control Services', home)
            self.assertIn('data-preselect-service="pest-control">Request pest control', home)
            self.assertIn('href="/services/#pest-control"', home)                   # footer
            self.assertLess(home.index('value="home-cleaning"'), home.index('value="pest-control"'))   # order 35
            self.assertLess(home.index('value="pest-control"'), home.index('value="deep-cleaning"'))
            services = self.client.get(reverse('services')).content.decode()
            self.assertIn('<li><svg class="icon" aria-hidden="true"><use href="#i-check"></use></svg>Rodents</li>', services)
            # The new service can be requested in the enquiry form
            self.client.logout()
            response = self.client.post(reverse('contact'), {**VALID, 'form_ts': opened_seconds_ago(30), 'services': ['pest-control']})
            self.assertEqual(response.status_code, 302)
            self.assertEqual(Enquiry.objects.get().services_display(), 'Pest Control')

    def test_admin_edit_page_locks_the_key_and_guards_deleting(self):
        from .models import Service
        with self.settings(MEDIA_ROOT=self.media):
            self.add_in_admin()
            service = Service.objects.get(slug='pest-control')
            page = self.client.get(reverse('admin:core_service_change', args=[service.pk])).content.decode()
            self.assertNotIn('name="enquiry_key"', page)                 # shown, but not editable
            self.assertIn('/media/services/card-640.webp', page)
            delete_url = reverse('admin:core_service_delete', args=[service.pk])
            self.assertEqual(self.client.get(delete_url).status_code, 200)             # unused: can be deleted
            used = Service.objects.get(enquiry_key='plumbing')
            Enquiry.objects.create(full_name='A', email='a@example.com', services=['plumbing'])
            self.assertEqual(self.client.get(reverse('admin:core_service_delete', args=[used.pk])).status_code, 403)
            changelist = self.client.get(reverse('admin:core_service_changelist')).content.decode()
            self.assertNotIn('value="delete_selected"', changelist)
            paths = [service.card_image.path, service.card_small.path, service.detail_large.path]
            self.client.post(delete_url, {'post': 'yes'})
            import os
            self.assertFalse(any(os.path.exists(p) for p in paths))     # photos removed with the service


class FAQTests(TestCase):
    """FAQ sections come from the database and are managed in the admin (Website content > FAQs)."""

    PAGES = {'home': 'home', 'services': 'services', 'how_it_works': 'how_it_works',
             'why_choose_us': 'why_choose_us', 'service_areas': 'service_areas', 'contact': 'contact'}

    def test_the_original_faqs_are_migrated(self):
        from .models import FAQ
        counts = {page: FAQ.objects.for_page(page).count() for page, _ in FAQ.PAGES}
        self.assertEqual(counts, {'home': 6, 'services': 7, 'how_it_works': 8, 'why_choose_us': 6,
                                  'service_areas': 5, 'contact': 6})
        self.assertEqual(list(FAQ.objects.filter(lists_coverage=True).values_list('page', flat=True).order_by('page')),
                         ['service_areas', 'why_choose_us'])

    def test_every_page_shows_its_own_faqs_in_order(self):
        from .models import FAQ
        for page, url_name in self.PAGES.items():
            with self.subTest(page=page):
                html = self.client.get(reverse(url_name)).content.decode()
                questions = list(FAQ.objects.for_page(page).values_list('question', flat=True))
                positions = [html.index(f'<span>{escape(q)}</span>') for q in questions]   # the accordion
                self.assertEqual(positions, sorted(positions))

    def test_edit_hide_add_and_reorder(self):
        from .models import FAQ
        first = FAQ.objects.for_page('home').first()
        FAQ.objects.filter(pk=first.pk).update(question='Is my key kept safe?', answer='Yes.\nIn a locked box.')
        FAQ.objects.create(page='home', question='Do you work on Sundays?', answer='By arrangement.', order=1)
        hidden = FAQ.objects.for_page('home').last()
        FAQ.objects.filter(pk=hidden.pk).update(is_published=False)
        html = self.client.get(reverse('home')).content.decode()
        self.assertIn('<p>Yes.<br>In a locked box.</p>', html)
        self.assertLess(html.index('Do you work on Sundays?'), html.index('Is my key kept safe?'))
        self.assertNotIn(escape(hidden.question), html)
        self.assertNotIn('Do you work on Sundays?', self.client.get(reverse('contact')).content.decode())

    def test_page_without_faqs_leaves_the_section_and_structured_data_out(self):
        import json, re
        from .models import FAQ
        FAQ.objects.filter(page='how_it_works').update(is_published=False)
        html = self.client.get(reverse('how_it_works')).content.decode()
        self.assertNotIn('data-accordion', html)
        self.assertNotIn('FAQPage', html)
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, flags=re.S):
            json.loads(block)                                    # still valid JSON
        html = self.client.get(reverse('why_choose_us')).content.decode()          # with FAQs: valid too
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, flags=re.S)
        self.assertTrue(any('FAQPage' in block for block in blocks))
        for block in blocks:
            json.loads(block)

    def test_coverage_answer_follows_the_flag_not_the_position(self):
        from . import content
        from .models import FAQ
        flagged = FAQ.objects.get(page='service_areas', lists_coverage=True)
        FAQ.objects.filter(pk=flagged.pk).update(order=999)          # moved to the end
        with mock.patch.object(content, 'SERVICE_AREAS', CONFIRMED_PATTOM):
            html = self.client.get(reverse('service_areas')).content.decode()
            why = self.client.get(reverse('why_choose_us')).content.decode()
        self.assertIn('We currently serve Pattom, Thiruvananthapuram.', html)
        self.assertGreater(html.index('We currently serve Pattom'), html.index(escape(flagged.question)))
        self.assertIn('We currently cover Pattom in Thiruvananthapuram.', why)
        self.assertNotIn('We currently serve Pattom', self.client.get(reverse('service_areas')).content.decode())

    def test_admin_add_and_copy_to_another_page(self):
        from django.contrib.auth import get_user_model
        from .models import FAQ
        self.client.force_login(get_user_model().objects.create_superuser('admin', 'a@example.com', 'pw'))
        changelist = reverse('admin:core_faq_changelist')
        self.assertContains(self.client.get(changelist + '?page__exact=contact'), 'Can I discuss my property')
        add = self.client.get(reverse('admin:core_faq_add') + '?_changelist_filters=page__exact%3Dcontact')
        self.assertContains(add, '<option value="contact" selected>')
        response = self.client.post(reverse('admin:core_faq_add'), {
            'page': 'services', 'question': 'Do you clean water tanks?', 'answer': 'Yes, on request.',
            'is_published': 'on', 'order': '5'})
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(reverse('services')), 'Do you clean water tanks?')
        faq = FAQ.objects.get(question='Do you clean water tanks?')
        step_one = self.client.post(changelist, {'action': 'copy_to_page', '_selected_action': [faq.pk]})
        self.assertContains(step_one, 'name="target_page"')
        response = self.client.post(changelist, {'action': 'copy_to_page', '_selected_action': [faq.pk],
                                                 'target_page': 'contact'})
        self.assertRedirects(response, changelist + '?page__exact=contact', fetch_redirect_response=False)
        copy = FAQ.objects.get(page='contact', question='Do you clean water tanks?')
        self.assertFalse(copy.is_published)                           # hidden until checked
        self.assertGreater(copy.order, 60)                            # after the page's existing questions
