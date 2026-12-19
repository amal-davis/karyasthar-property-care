from datetime import timedelta
from urllib.parse import quote, urlencode

from django.db import DatabaseError
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from . import content, locations
from .forms import PHONE_COUNTRY_GROUPS, EnquiryForm, new_form_timestamp
from .models import FAQ, Enquiry, HeroSlide, Service, Testimonial


# Property location and local body fields, saved as given (display names from core/locations.py)
LOCATION_FIELDS = ['district', 'taluk', 'village', 'house_number', 'local_body_type', 'local_body_name',
                   'ward_number', 'residents_association_number', 'local_contact_name', 'local_contact_phone']


def page_faqs(page, coverage_answer=''):
    """A page's FAQs (admin: Website content > FAQs). Questions marked "answer with the confirmed service areas"
    get `coverage_answer` instead of their own answer, once there is one."""
    faqs = list(FAQ.objects.for_page(page))
    if coverage_answer:
        for faq in faqs:
            if faq.lists_coverage:
                faq.answer = coverage_answer
    return faqs


def confirmed_areas():
    """Service locations the business has confirmed. Unconfirmed ones are never shown as coverage."""
    return [area for area in content.SERVICE_AREAS if area.get('confirmed')]


# Kerala map projection, matching the outline path in
# templates/sections/areas_page/kerala_map.html (viewBox 0 0 310 490).
KERALA_MAP_ORIGIN = (74.55, 12.98)   # (longitude, latitude) of the viewBox's top-left corner
KERALA_MAP_SCALE = 100               # viewBox units per degree


def kerala_point(lat, lng):
    return {'x': round((lng - KERALA_MAP_ORIGIN[0]) * KERALA_MAP_SCALE, 1),
            'y': round((KERALA_MAP_ORIGIN[1] - lat) * KERALA_MAP_SCALE, 1)}


def location_enquiry_url(location):
    """Contact page form with the property location already filled in."""
    return f"{reverse('contact')}?{urlencode({'location': location})}#enquiry-form"


def home(request):
    context = {
        # Managed in the admin (Website content > Hero slides); only published ones are shown.
        'hero_slides': list(HeroSlide.objects.filter(is_published=True).exclude(image_large='')),
        # Managed in the admin (Website content > Services); only those shown on the website.
        'services': list(Service.objects.on_website()),
        'steps': content.STEPS,
        'long_term_care': content.LONG_TERM_CARE,
        'reasons': content.REASONS,
        'service_areas': content.SERVICE_AREAS,
        # Managed in the admin (Website content > Testimonials); only published ones are shown.
        'testimonials': list(Testimonial.objects.filter(is_published=True)),
        'faqs': page_faqs('home'),
    }
    context['testimonials_have_samples'] = any(t.is_sample for t in context['testimonials'])
    response, form_context = handle_enquiry(request, reverse('home'))
    if response:
        return response
    # The form's own keys come first; the page's FAQs and service areas keep the home page's content.
    return render(request, 'home.html', {**form_context, **context})


def about(request):
    context = {
        'challenges': content.ABOUT_CHALLENGES,
        'approach': content.ABOUT_APPROACH,
        'values': content.ABOUT_VALUES,
        'services': list(Service.objects.on_website()),
    }
    return render(request, 'about.html', context)


def services(request):
    context = {
        'catalogue': list(Service.objects.on_website()),
        'maintenance_reasons': content.MAINTENANCE_REASONS,
        'steps': content.SERVICE_STEPS,
        'service_areas': confirmed_areas(),
        'areas_confirmed': bool(confirmed_areas()),
        'faqs': page_faqs('services'),
    }
    return render(request, 'services.html', context)


def how_it_works(request):
    points = list(content.COORDINATION_POINTS)
    if content.WORK_REPORTS_CONFIRMED:
        points.append(content.WORK_UPDATES_POINT)
    context = {
        'steps': content.HOW_STEPS,
        'details': content.HOW_DETAILS,
        'abroad_points': content.ABROAD_POINTS,
        'coordination_points': points,
        'flex_options': content.FLEX_OPTIONS,
        'faqs': page_faqs('how_it_works'),
    }
    return render(request, 'how_it_works.html', context)


def why_choose_us(request):
    areas = confirmed_areas()
    coverage = ''
    if areas:
        names = ', '.join(a['name'] for a in areas)
        coverage = (f'We currently cover {names} in Thiruvananthapuram. Property elsewhere in the city? '
                    'Mention its location in your enquiry and our team will confirm whether we can help.')
    faqs = page_faqs('why_choose_us', coverage)
    points = list(content.TRANSPARENCY_POINTS)
    if content.WORK_REPORTS_CONFIRMED:
        points.append(content.WORK_REPORTS_POINT)
    context = {
        'reasons': content.WHY_REASONS,
        'nri_blocks': content.NRI_BLOCKS,
        'steps': content.PHILOSOPHY,
        'transparency_points': points,
        'faqs': faqs,
    }
    return render(request, 'why_choose_us.html', context)


def service_areas(request):
    areas = []
    for area in confirmed_areas():
        place = f"{area['name']}, {area['district']}"
        areas.append({**area, **kerala_point(area['lat'], area['lng']), 'place': place,
                      'enquiry_url': location_enquiry_url(place),
                      'has_city_pin': area.get('x') is not None and area.get('y') is not None})

    coverage = ''
    if areas:
        names = ', '.join(a['place'] for a in areas)
        coverage = (f'We currently serve {names}. Property somewhere else? Mention its location in your '
                    'enquiry and our team will confirm whether we can help.')
    faqs = page_faqs('service_areas', coverage)

    base = content.SERVICE_BASE
    context = {
        'areas': areas,
        # City-level map: only confirmed locations that have a pin position on it.
        'city_areas': [{'name': a['name'], 'x': a['x'], 'y': a['y']} for a in areas if a['has_city_pin']],
        'base': {**base, **kerala_point(base['lat'], base['lng'])},
        'base_enquiry_url': location_enquiry_url(base['name']),
        'services': list(Service.objects.on_website()),
        'nri_points': content.AREA_NRI_POINTS,
        'faqs': faqs,
    }
    return render(request, 'service_areas.html', context)


def legal_contact():
    """Contact details for the legal pages: only confirmed values, never placeholders."""
    legal, contact = content.LEGAL, content.CONTACT
    confirmed = not contact.get('is_placeholder')
    return {
        'entity': legal['legal_entity_name'] or 'Karyasthar Property Care',
        'person': legal['privacy_contact_name'],
        'email': legal['privacy_email'] or (contact.get('email') if confirmed else None),
        'phone': contact.get('phone_display') if confirmed and contact.get('phone_href') else None,
        'phone_href': contact.get('phone_href') if confirmed else None,
        'address': legal['business_address'] or contact.get('office_address') or None,
        'city': 'Thiruvananthapuram, Kerala, India',
    }


def legal_page(request, template, sections, last_updated):
    context = {
        'legal': content.LEGAL,
        'legal_contact': legal_contact(),
        'sections': sections,
        'last_updated': last_updated,
        # Pages that embed a Google Map, so the Privacy Policy names them accurately
        'map_pages': ['Home', 'Our Services', 'Contact'],
    }
    return render(request, template, context)


def privacy_policy(request):
    return legal_page(request, 'privacy_policy.html', content.PRIVACY_SECTIONS, content.LEGAL['privacy_last_updated'])


def terms_conditions(request):
    return legal_page(request, 'terms_conditions.html', content.TERMS_SECTIONS, content.LEGAL['terms_last_updated'])


def handle_enquiry(request, page_url):
    """The enquiry form shared by the Home and Contact pages (template: sections/contact/form.html).

    Returns (redirect, None) once an enquiry is saved, otherwise (None, context for the form).
    page_url is the page the form posts to and returns to, so visitors stay on the page they used.
    """
    save_failed = False
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            saved = True
            if not form.is_spam:  # spam is dropped silently so bots learn nothing
                recent = timezone.now() - timedelta(minutes=10)
                duplicate = Enquiry.objects.filter(
                    email__iexact=data['email'], phone_number=data['phone_number'], created_at__gte=recent,
                ).exists()
                if not duplicate:
                    try:
                        Enquiry.objects.create(
                            full_name=data['full_name'], email=data['email'],
                            phone_country_code=data['phone_country_code'], phone_number=data['phone_number'],
                            country=data['country'], property_location=data['property_location'],
                            property_type=data['property_type'], services=data['services'],
                            frequency=data['frequency'], contact_method=data['contact_method'],
                            message=data['message'], consent=data['consent'],
                            **{field: data[field] for field in LOCATION_FIELDS},
                            bill_types=data['bill_types'], other_bill_details=data['other_bill_details'],
                        )
                    except DatabaseError:
                        saved = False
            if saved:
                # Post/Redirect/Get: refreshing the page cannot send the enquiry twice
                request.session['enquiry_sent'] = data['full_name'].split()[0]
                return redirect(page_url + '#enquiry-form'), None
            save_failed = True
    else:
        # "Request This Service" links (e.g. /contact/?service=plumbing) tick that service.
        valid = dict(Service.enquiry_choices())
        preselected = [v for v in request.GET.getlist('service') if v in valid][:3]
        # "Enquire About This Location" links and the Service Areas location box fill in the property location.
        location = ' '.join(request.GET.get('location', '').split())[:160]
        form = EnquiryForm(initial={'form_ts': new_form_timestamp(), 'services': preselected,
                                    'property_location': location})

    return None, {
        'enquiry_url': page_url,
        'form': form,
        'selected_services': form['services'].value() or [],
        'preselected_labels': [dict(form.fields['services'].choices)[v] for v in form.initial.get('services', [])] if not form.is_bound else [],
        'save_failed': save_failed,
        'sent_name': request.session.pop('enquiry_sent', None),
        'phone_country_groups': PHONE_COUNTRY_GROUPS,
        'property_types': Enquiry.PROPERTY_TYPES,
        'enquiry_services': form.fields['services'].choices,
        'bill_types': Enquiry.BILL_TYPES,
        'selected_bills': form['bill_types'].value() or [],
        'frequencies': Enquiry.FREQUENCIES,
        'contact_methods': Enquiry.CONTACT_METHODS,
        'districts': locations.DISTRICTS,
        'taluk_groups': locations.taluk_groups(),
        'village_groups': locations.village_groups(),
        'local_body_types': locations.LOCAL_BODY_TYPES,
        'local_body_groups': locations.local_body_groups(),
    }


def contact(request):
    response, form_context = handle_enquiry(request, reverse('contact'))
    if response:
        return response
    whatsapp = content.CONTACT.get('whatsapp_number', '')
    context = {
        **form_context,
        'whatsapp_chat_url': f'https://wa.me/{whatsapp}?text={quote(content.WHATSAPP_MESSAGE)}' if whatsapp else '',
        'whatsapp_message': content.WHATSAPP_MESSAGE,
        'service_areas': content.SERVICE_AREAS,
        'faqs': page_faqs('contact'),
    }
    return render(request, 'contact.html', context)


def csrf_failure(request, reason=''):
    """settings.CSRF_FAILURE_VIEW: a friendly page instead of Django's bare 403 when a form's CSRF token is refused.

    Django still refuses the request (status 403, nothing is saved); this only explains what to do next.
    """
    form_pages = {reverse('home'), reverse('contact')}
    form_url = (request.path if request.path in form_pages else reverse('contact')) + '#enquiry-form'
    return render(request, '403_csrf.html', {'form_url': form_url}, status=403)
