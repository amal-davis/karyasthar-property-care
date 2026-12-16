from datetime import timedelta
from urllib.parse import quote

from django.db import DatabaseError
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from . import content
from .forms import COUNTRY_CODES, EnquiryForm, new_form_timestamp
from .models import Enquiry


def home(request):
    context = {
        'hero_slides': content.HERO_SLIDES,
        'services': content.SERVICES,
        'steps': content.STEPS,
        'reasons': content.REASONS,
        'service_areas': content.SERVICE_AREAS,
        'testimonials': content.TESTIMONIALS,
        'faqs': content.FAQS,
        'property_types': content.PROPERTY_TYPES,
        'frequencies': content.FREQUENCIES,
        # Enquiry storage is not built yet (phase 2). A POST without JavaScript
        # lands here and the page shows a notice instead of a false confirmation.
        'enquiry_not_connected': request.method == 'POST',
    }
    return render(request, 'home.html', context)


def about(request):
    context = {
        'challenges': content.ABOUT_CHALLENGES,
        'approach': content.ABOUT_APPROACH,
        'values': content.ABOUT_VALUES,
        'services': content.SERVICES,
    }
    return render(request, 'about.html', context)


def services(request):
    context = {
        'catalogue': content.SERVICE_CATALOGUE,
        'maintenance_reasons': content.MAINTENANCE_REASONS,
        'steps': content.SERVICE_STEPS,
        'service_areas': content.SERVICE_AREAS,
        'areas_confirmed': content.SERVICE_AREAS_CONFIRMED,
        'faqs': content.SERVICE_FAQS,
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
        'faqs': content.HOW_FAQS,
    }
    return render(request, 'how_it_works.html', context)


def why_choose_us(request):
    faqs = [dict(f) for f in content.WHY_FAQS]
    if content.SERVICE_AREAS_CONFIRMED and content.SERVICE_AREAS:
        names = ', '.join(a['name'] for a in content.SERVICE_AREAS)
        faqs[-1]['answer'] = (f'We currently cover {names} in Thiruvananthapuram. Property elsewhere in the city? '
                              'Mention its location in your enquiry and our team will confirm whether we can help.')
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


def privacy_policy(request):
    return render(request, 'privacy_policy.html')


def contact(request):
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
                        )
                    except DatabaseError:
                        saved = False
            if saved:
                # Post/Redirect/Get: refreshing the page cannot send the enquiry twice
                request.session['enquiry_sent'] = data['full_name'].split()[0]
                return redirect(reverse('contact') + '#enquiry-form')
            save_failed = True
    else:
        # "Request This Service" links (e.g. /contact/?service=plumbing) tick that service.
        valid = dict(Enquiry.SERVICES)
        preselected = [v for v in request.GET.getlist('service') if v in valid][:3]
        form = EnquiryForm(initial={'form_ts': new_form_timestamp(), 'services': preselected})

    whatsapp = content.CONTACT.get('whatsapp_number', '')
    context = {
        'form': form,
        'selected_services': form['services'].value() or [],
        'preselected_labels': [dict(Enquiry.SERVICES)[v] for v in form.initial.get('services', [])] if not form.is_bound else [],
        'save_failed': save_failed,
        'sent_name': request.session.pop('enquiry_sent', None),
        'country_codes': COUNTRY_CODES,
        'property_types': Enquiry.PROPERTY_TYPES,
        'enquiry_services': Enquiry.SERVICES,
        'frequencies': Enquiry.FREQUENCIES,
        'contact_methods': Enquiry.CONTACT_METHODS,
        'whatsapp_chat_url': f'https://wa.me/{whatsapp}?text={quote(content.WHATSAPP_MESSAGE)}' if whatsapp else '',
        'whatsapp_message': content.WHATSAPP_MESSAGE,
        'service_areas': content.SERVICE_AREAS,
        'faqs': content.CONTACT_FAQS,
    }
    return render(request, 'contact.html', context)
