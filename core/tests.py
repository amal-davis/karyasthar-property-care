import time

from django.core import signing
from django.test import Client, TestCase
from django.urls import reverse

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
    'services': ['plumbing', 'deep-cleaning'],
    'frequency': 'one-time',
    'contact_method': 'whatsapp',
    'message': 'House closed for six months.',
    'consent': 'on',
    'website': '',
}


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


class SharedNavigationTests(TestCase):
    def test_about_link_active_only_on_about(self):
        self.assertContains(self.client.get(reverse('about')), 'aria-current="page" href="/about/"')
        self.assertNotContains(self.client.get(reverse('contact')), 'aria-current="page" href="/about/"')

    def test_pages_render(self):
        for name in ('home', 'about', 'services', 'how_it_works', 'why_choose_us', 'contact', 'privacy_policy'):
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


class HomeLinkTests(TestCase):
    def test_home_link_is_a_clean_url_everywhere(self):
        for name in ('home', 'about', 'services', 'how_it_works', 'why_choose_us', 'contact'):
            response = self.client.get(reverse(name))
            self.assertNotContains(response, '#top')
            self.assertContains(response, 'href="/">Home</a>')

    def test_home_link_active_only_on_homepage(self):
        self.assertContains(self.client.get(reverse('home')), 'aria-current="page" href="/">Home</a>')
        self.assertNotContains(self.client.get(reverse('about')), 'aria-current="page" href="/">Home</a>')
