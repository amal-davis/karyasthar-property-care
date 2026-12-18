from django.db import models

from .locations import LOCAL_BODY_TYPES


class Enquiry(models.Model):
    """A service enquiry sent from the Contact page.

    Enquiry preferences only: nothing here creates a booking, subscription or payment.
    """

    PROPERTY_TYPES = [
        ('independent-house', 'Independent House'),
        ('villa', 'Villa'),
        ('apartment', 'Apartment'),
        ('flat', 'Flat'),
        ('other', 'Other'),
    ]
    SERVICES = [
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical Maintenance'),
        ('home-cleaning', 'Home Cleaning'),
        ('deep-cleaning', 'Deep Cleaning'),
        ('general-repairs', 'General Repairs'),
        ('carpentry', 'Carpentry'),
        ('painting', 'Painting'),
        ('garden', 'Garden Maintenance'),
        ('property-maintenance', 'General Property Maintenance'),
        ('bill-payments', 'Bill Payments'),
        ('other', 'Other'),
    ]
    # Bills the customer would like paid on their behalf (only with the 'bill-payments' service).
    BILL_TYPES = [
        ('land-tax', 'Land Tax'),
        ('property-tax', 'Property Tax'),
        ('electricity', 'Electricity Bill'),
        ('water', 'Water Bill'),
        ('other', 'Other Bills'),
    ]
    FREQUENCIES = [
        ('one-time', 'One-Time Service'),
        ('weekly', 'Weekly Maintenance'),
        ('monthly', 'Monthly Maintenance'),
        ('custom', 'Custom Requirement'),
    ]
    CONTACT_METHODS = [
        ('phone', 'Phone Call'),
        ('whatsapp', 'WhatsApp'),
        ('email', 'Email'),
    ]
    STATUSES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('closed', 'Closed'),
    ]

    full_name = models.CharField(max_length=120)
    email = models.EmailField(max_length=160)
    phone_country_code = models.CharField('country code', max_length=8)
    phone_number = models.CharField(max_length=24)
    country = models.CharField('country of residence', max_length=80)
    property_location = models.CharField(max_length=160)
    property_type = models.CharField(max_length=24, choices=PROPERTY_TYPES)

    # Structured location (core/locations.py). Blank on enquiries sent before these fields existed.
    district = models.CharField(max_length=40, blank=True)
    taluk = models.CharField(max_length=60, blank=True)
    village = models.CharField(max_length=80, blank=True)
    local_body_type = models.CharField(max_length=16, choices=LOCAL_BODY_TYPES, blank=True)
    local_body_name = models.CharField(max_length=80, blank=True)
    ward_number = models.CharField(max_length=20, blank=True)
    house_number = models.CharField(max_length=40, blank=True)
    residents_association_number = models.CharField("residents' association number", max_length=40, blank=True)
    local_contact_name = models.CharField("local contact person's name", max_length=120, blank=True)
    local_contact_phone = models.CharField("local contact person's phone", max_length=24, blank=True)

    services = models.JSONField(default=list, help_text='Service keys selected by the customer.')
    bill_types = models.JSONField('bills to pay', default=list, blank=True, help_text='Bill keys, for the Bill Payments service.')
    other_bill_details = models.CharField('other bills', max_length=120, blank=True)
    frequency = models.CharField('service frequency', max_length=16, choices=FREQUENCIES)
    contact_method = models.CharField('preferred contact method', max_length=16, choices=CONTACT_METHODS)
    message = models.TextField('additional requirements', blank=True)
    consent = models.BooleanField('consent to be contacted', default=False)
    status = models.CharField(max_length=16, choices=STATUSES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'enquiries'

    def __str__(self):
        return f'{self.full_name} ({self.created_at:%d %b %Y})'

    @property
    def full_phone(self):
        if self.phone_country_code == 'other':
            return self.phone_number
        return f'{self.phone_country_code} {self.phone_number}'

    def services_display(self):
        labels = dict(self.SERVICES)
        return ', '.join(labels.get(key, key) for key in self.services)
    services_display.short_description = 'Services'

    def bills_display(self):
        labels = dict(self.BILL_TYPES)
        return ', '.join(labels.get(key, key) for key in self.bill_types) or '-'
    bills_display.short_description = 'Bills to pay'
