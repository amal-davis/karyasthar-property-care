import re
import time

from django import forms
from django.core import signing

from .models import Enquiry

# Codes for the phone field. Common countries for Kerala's overseas families first.
COUNTRY_CODES = [
    ('+91', '+91 India'), ('+971', '+971 UAE'), ('+966', '+966 Saudi Arabia'), ('+974', '+974 Qatar'),
    ('+965', '+965 Kuwait'), ('+968', '+968 Oman'), ('+973', '+973 Bahrain'), ('+44', '+44 UK'),
    ('+1', '+1 USA / Canada'), ('+61', '+61 Australia'), ('+64', '+64 New Zealand'), ('+65', '+65 Singapore'),
    ('+60', '+60 Malaysia'), ('+49', '+49 Germany'), ('+353', '+353 Ireland'), ('+31', '+31 Netherlands'),
    ('+33', '+33 France'), ('+39', '+39 Italy'), ('+41', '+41 Switzerland'), ('+46', '+46 Sweden'),
    ('+852', '+852 Hong Kong'), ('+81', '+81 Japan'), ('+27', '+27 South Africa'),
    ('other', 'Other (type the code)'),
]

MIN_FILL_SECONDS = 3   # bots usually submit instantly
_TS_SALT = 'karyasthar.enquiry.ts'


def new_form_timestamp():
    return signing.dumps(time.time(), salt=_TS_SALT)


class EnquiryForm(forms.Form):
    full_name = forms.CharField(max_length=120, error_messages={'required': 'Please enter your full name.'})
    email = forms.EmailField(max_length=160, error_messages={
        'required': 'Please enter your email address.',
        'invalid': 'Please enter a valid email address, e.g. name@example.com.',
    })
    phone_country_code = forms.ChoiceField(choices=COUNTRY_CODES, error_messages={'required': 'Please choose a country code.'})
    phone_number = forms.CharField(max_length=24, error_messages={'required': 'Please enter your phone or WhatsApp number.'})
    country = forms.CharField(max_length=80, error_messages={'required': 'Please tell us which country you live in.'})
    property_location = forms.CharField(max_length=160, error_messages={'required': 'Please enter the area or address of the property.'})
    property_type = forms.ChoiceField(choices=Enquiry.PROPERTY_TYPES, error_messages={'required': 'Please select the property type.'})
    services = forms.MultipleChoiceField(choices=Enquiry.SERVICES, error_messages={'required': 'Please select at least one service.'})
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

    def clean_phone_number(self):
        value = self.cleaned_data['phone_number'].strip()
        if not re.fullmatch(r'\+?[\d\s()\-]+', value):
            raise forms.ValidationError('Please use digits only, e.g. 50 123 4567.')
        digits = re.sub(r'\D', '', value)
        if not 6 <= len(digits) <= 15:
            raise forms.ValidationError('Please enter a valid phone number.')
        return value

    def clean(self):
        cleaned = super().clean()
        code = cleaned.get('phone_country_code')
        number = cleaned.get('phone_number', '')
        if code == 'other' and number and not number.startswith('+'):
            self.add_error('phone_number', 'Please start the number with your country code, e.g. +32 470 12 34 56.')

        if self.data.get('website'):
            self.is_spam = True
        try:
            opened = signing.loads(self.data.get('form_ts', ''), salt=_TS_SALT)
            if time.time() - float(opened) < MIN_FILL_SECONDS:
                self.is_spam = True
        except (signing.BadSignature, TypeError, ValueError):
            self.is_spam = True
        return cleaned
