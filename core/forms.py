import re
import time

from django import forms
from django.core import signing

from . import locations
from .country_codes import COUNTRIES, POPULAR
from .models import Enquiry, Service

# Country codes for the phone field: every country and territory (core/country_codes.py), the common ones first.
# The form sends the ISO code (e.g. "IN"), so the chosen flag survives a validation error, and +1 or +44 stay
# distinct countries; the enquiry stores the dialling code (e.g. "+91").
_POPULAR = [c for code in POPULAR for c in COUNTRIES if c[0] == code]
PHONE_COUNTRY_GROUPS = [
    ('Popular', _POPULAR),
    ('All countries', [c for c in COUNTRIES if c[0] not in POPULAR]),
]
DIAL_CODES = {code: dial for code, _name, dial in COUNTRIES}
COUNTRY_CODE_CHOICES = [(code, f'{name} ({dial})') for code, name, dial in COUNTRIES] + [('other', 'Other (type the code)')]

MIN_FILL_SECONDS = 3   # bots usually submit instantly
_TS_SALT = 'karyasthar.enquiry.ts'


def new_form_timestamp():
    return signing.dumps(time.time(), salt=_TS_SALT)


def check_phone(value):
    if not re.fullmatch(r'\+?[\d\s()\-]+', value):
        raise forms.ValidationError('Please use digits only, e.g. 50 123 4567.')
    if not 6 <= len(re.sub(r'\D', '', value)) <= 15:
        raise forms.ValidationError('Please enter a valid phone number.')


class EnquiryForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['services'].choices = Service.enquiry_choices()

    full_name = forms.CharField(max_length=120, error_messages={'required': 'Please enter your full name.'})
    email = forms.EmailField(max_length=160, error_messages={
        'required': 'Please enter your email address.',
        'invalid': 'Please enter a valid email address, e.g. name@example.com.',
    })
    phone_country_code = forms.ChoiceField(choices=COUNTRY_CODE_CHOICES, error_messages={
        'required': 'Please choose a country code.', 'invalid_choice': 'Please choose a country code from the list.'})
    phone_number = forms.CharField(max_length=24, error_messages={'required': 'Please enter your phone or WhatsApp number.'})
    country = forms.CharField(max_length=80, error_messages={'required': 'Please tell us which country you live in.'})
    property_location = forms.CharField(max_length=160, error_messages={'required': 'Please enter the area or address of the property.'})
    property_type = forms.ChoiceField(choices=Enquiry.PROPERTY_TYPES, error_messages={'required': 'Please select the property type.'})
    # Property location and local body (dependent dropdowns; options come from core/locations.py)
    district = forms.ChoiceField(choices=[(d, d) for d in locations.DISTRICTS],
                                 error_messages={'required': 'Please select the district.',
                                                 'invalid_choice': 'Please select a district from the list.'})
    taluk = forms.CharField(max_length=60, required=False)
    village = forms.CharField(max_length=80, required=False)
    house_number = forms.CharField(max_length=40, error_messages={'required': 'Please enter the house number.'})
    local_body_type = forms.ChoiceField(choices=locations.LOCAL_BODY_TYPES,
                                        error_messages={'required': 'Please select the local body type.',
                                                        'invalid_choice': 'Please select a local body type from the list.'})
    local_body_name = forms.CharField(max_length=80, required=False)
    ward_number = forms.CharField(max_length=20, error_messages={'required': 'Please enter the ward number.'})
    residents_association_number = forms.CharField(max_length=40, required=False)
    local_contact_name = forms.CharField(max_length=120, required=False)
    local_contact_phone = forms.CharField(max_length=24, required=False)

    # Choices: services with "offer in enquiry form" ticked in the admin (set in __init__, so changes apply at once)
    services = forms.MultipleChoiceField(choices=[], error_messages={'required': 'Please select at least one service.'})
    bill_types = forms.MultipleChoiceField(choices=Enquiry.BILL_TYPES, required=False)
    other_bill_details = forms.CharField(max_length=120, required=False)
    frequency = forms.ChoiceField(choices=Enquiry.FREQUENCIES, error_messages={'required': 'Please choose how often you need the service.'})
    contact_method = forms.ChoiceField(choices=Enquiry.CONTACT_METHODS, error_messages={'required': 'Please choose how we should contact you.'})
    message = forms.CharField(max_length=1500, required=False)
    consent = forms.BooleanField(error_messages={'required': 'Please agree to the Privacy Policy so we can contact you.'})

    # Spam protection: a field people never see, and the time the form was opened.
    website = forms.CharField(required=False)
    form_ts = forms.CharField(required=False)

    is_spam = False

    def clean_full_name(self):
        value = ' '.join(self.cleaned_data['full_name'].split())
        if len(value) < 2:
            raise forms.ValidationError('Please enter your full name.')
        return value

    def clean_country(self):
        return ' '.join(self.cleaned_data['country'].split())

    def clean_property_location(self):
        return ' '.join(self.cleaned_data['property_location'].split())

    def clean_house_number(self):
        return ' '.join(self.cleaned_data['house_number'].split())

    def clean_ward_number(self):
        return ' '.join(self.cleaned_data['ward_number'].split())

    def clean_residents_association_number(self):
        return ' '.join(self.cleaned_data['residents_association_number'].split())

    def clean_local_contact_name(self):
        return ' '.join(self.cleaned_data['local_contact_name'].split())

    def clean_local_contact_phone(self):
        value = self.cleaned_data['local_contact_phone'].strip()
        if value:
            check_phone(value)
        return value

    def clean_phone_country_code(self):
        code = self.cleaned_data['phone_country_code']
        return DIAL_CODES.get(code, code)   # "IN" becomes "+91"; "other" stays

    def clean_phone_number(self):
        value = self.cleaned_data['phone_number'].strip()
        check_phone(value)
        return value

    def clean(self):
        cleaned = super().clean()
        code = cleaned.get('phone_country_code')
        number = cleaned.get('phone_number', '')
        if code == 'other' and number and not number.startswith('+'):
            self.add_error('phone_number', 'Please start the number with your country code, e.g. +32 470 12 34 56.')

        self.check_location(cleaned)
        self.check_bills(cleaned)

        if self.data.get('website'):
            self.is_spam = True
        try:
            opened = signing.loads(self.data.get('form_ts', ''), salt=_TS_SALT)
            if time.time() - float(opened) < MIN_FILL_SECONDS:
                self.is_spam = True
        except (signing.BadSignature, TypeError, ValueError):
            self.is_spam = True
        return cleaned

    def check_location(self, cleaned):
        """Each dependent choice must belong to its parent. A level is required only when its list exists
        (detailed data has been supplied for Thiruvananthapuram district so far)."""
        district = cleaned.get('district')
        taluk = cleaned.get('taluk', '')
        village = cleaned.get('village', '')
        body_type = cleaned.get('local_body_type')
        body_name = cleaned.get('local_body_name', '')
        if not district:
            return  # the district error is already shown

        taluks = locations.taluks_for(district)
        if taluks and not taluk:
            self.add_error('taluk', 'Please select the taluk.')
        elif taluk and taluk not in taluks:
            self.add_error('taluk', 'Please select a taluk in the chosen district.')
            cleaned['village'] = village = ''

        villages = locations.villages_for(district, taluk) if taluk in taluks else []
        if villages and not village:
            self.add_error('village', 'Please select the village.')
        elif village and village not in villages:
            self.add_error('village', 'Please select a village in the chosen taluk.')

        if body_type:
            names = locations.local_bodies_for(district, body_type)
            if names and not body_name:
                self.add_error('local_body_name', 'Please select the local body name.')
            elif body_name and body_name not in names:
                self.add_error('local_body_name', 'Please select a local body of the chosen type in this district.')

    def check_bills(self, cleaned):
        """Bill choices belong to the Bill Payments service: required with it, dropped without it."""
        services = cleaned.get('services') or []
        bills = cleaned.get('bill_types') or []
        other = ' '.join(cleaned.get('other_bill_details', '').split())
        if 'bill-payments' not in services:
            cleaned['bill_types'], cleaned['other_bill_details'] = [], ''
            return
        if not bills:
            self.add_error('bill_types', 'Please select the bills you would like us to pay.')
        if 'other' in bills and not other:
            self.add_error('other_bill_details', 'Please tell us which other bills you would like us to pay.')
        cleaned['other_bill_details'] = other if 'other' in bills else ''
