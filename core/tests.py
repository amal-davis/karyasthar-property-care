import time
from unittest import mock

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
             'property_type', 'services', 'frequency', 'contact_method', 'message', 'consent'],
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
