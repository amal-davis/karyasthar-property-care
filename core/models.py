from pathlib import PurePath

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, RegexValidator
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.urls import reverse

from .images import validate_hero_photo, validate_service_photo, webp_copy
from .locations import LOCAL_BODY_TYPES


class WebCopiesMixin(models.Model):
    """Keeps web-ready WebP copies of uploaded photos in step with the photo itself.

    WEB_COPIES maps an uploaded image field to its copies: {'image': [('image_large', 1920), ('image_small', 960)]}.
    On save, copies are (re)made when the photo is new or replaced; a replaced or cleared photo's old files are
    deleted. Deleting the object (also in bulk) removes every file, via delete_web_copies below.
    """

    WEB_COPIES = {}

    class Meta:
        abstract = True

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._remember_photos()

    def _remember_photos(self):
        # Reads only loaded values: touching a deferred field (.only()/.defer()) would query the database again.
        loaded = self.__dict__
        self._saved_photos = {name: str(loaded[name] or '') for name in self.WEB_COPIES if name in loaded}

    def _file_names(self, source):
        return [getattr(self, source).name or ''] + [getattr(self, copy).name or '' for copy, _ in self.WEB_COPIES[source]]

    def save(self, *args, **kwargs):
        stale, rebuild = [], []
        for source, copies in self.WEB_COPIES.items():
            if source not in self._saved_photos:               # not loaded (deferred): left as it is
                continue
            before, now = self._saved_photos[source], getattr(self, source).name or ''
            if before and before != now:                       # replaced or cleared: old files go
                stale += [before] + [getattr(self, copy).name for copy, _ in copies]
                for copy, _ in copies:
                    setattr(self, copy, None)
            if now and (before != now or not all(getattr(self, copy) for copy, _ in copies)):
                rebuild.append(source)
        super().save(*args, **kwargs)
        for source in rebuild:
            self.make_web_copies(source)
        in_use = {name for source in self.WEB_COPIES for name in self._file_names(source)}
        for name in stale:
            if name and name not in in_use:
                default_storage_delete(self, name)
        self._remember_photos()

    def make_web_copies(self, source):
        photo = getattr(self, source)
        stem = PurePath(photo.name).stem
        for copy, width in self.WEB_COPIES[source]:
            current = getattr(self, copy)
            if current:
                current.storage.delete(current.name)
            current.save(f'{stem}-{width}.webp', webp_copy(photo, width), save=False)
        models.Model.save(self, update_fields=[copy for copy, _ in self.WEB_COPIES[source]])

    def delete_photo_files(self):
        for source in self.WEB_COPIES:
            for field in [source] + [copy for copy, _ in self.WEB_COPIES[source]]:
                file = getattr(self, field)
                if file:
                    file.storage.delete(file.name)


def default_storage_delete(instance, name):
    """Delete a stored file by name, using the storage of the model's first photo field."""
    source = next(iter(instance.WEB_COPIES))
    getattr(instance, source).storage.delete(name)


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
    # Service options are managed in the admin (Website content > Services): see the Service model below.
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
        labels = dict(Service.objects.filter(enquiry_key__in=self.services).values_list('enquiry_key', 'form_label'))
        return ', '.join(labels.get(key, key) for key in self.services)
    services_display.short_description = 'Services'

    def bills_display(self):
        labels = dict(self.BILL_TYPES)
        return ', '.join(labels.get(key, key) for key in self.bill_types) or '-'
    bills_display.short_description = 'Bills to pay'


class Testimonial(models.Model):
    """A client testimonial for the home page slider (templates/sections/testimonials.html). Managed in the admin."""

    RATINGS = [(5, '5 stars'), (4, '4 stars'), (3, '3 stars'), (2, '2 stars'), (1, '1 star')]

    name = models.CharField('client name', max_length=80,
                            help_text='As the client agreed to be named, e.g. "Anil K." or "Mrs. Lakshmi Nair".')
    detail = models.CharField('client detail', max_length=100, blank=True,
                              help_text='Shown under the name, e.g. "NRI homeowner, Dubai" or "Property owner, Kowdiar".')
    quote = models.TextField('testimonial', max_length=600,
                             help_text='Two or three sentences work best. Publish only with the client\'s permission.')
    rating = models.PositiveSmallIntegerField(choices=RATINGS, null=True, blank=True,
                                              help_text='Optional. Leave empty to show no stars.')
    is_sample = models.BooleanField('sample / placeholder', default=False,
                                    help_text='Shows a "Sample" tag on the website. Untick only for a real, approved client review.')
    is_published = models.BooleanField('show on website', default=True)
    order = models.PositiveIntegerField(default=0, help_text='Lower numbers appear first in the slider.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return f'{self.name}{" (sample)" if self.is_sample else ""}'

    @property
    def initial(self):
        return self.name.strip()[:1].upper()


class HeroSlide(WebCopiesMixin):
    """A slide in the home page hero slider (templates/sections/hero.html). Managed in the admin.

    The uploaded photo is kept as it is; 1920 px and 960 px WebP copies are made from it on save and served to
    visitors (see core/images.py).
    """

    # Where the slide's buttons can point. Section links (#...) are on the home page; page links use the URL names
    # in core/urls.py, so they also work on the GitHub Pages preview.
    LINK_TARGETS = [
        ('#enquiry-form', 'Enquiry form (home page)'),
        ('#services', 'Services section (home page)'),
        ('#about', 'About section (home page)'),
        ('#how-it-works', 'How We Work section (home page)'),
        ('#testimonials', 'Testimonials section (home page)'),
        ('services', 'Services page'),
        ('about', 'About Us page'),
        ('how_it_works', 'How It Works page'),
        ('why_choose_us', 'Why Choose Us page'),
        ('service_areas', 'Service Areas page'),
        ('contact', 'Contact page'),
    ]
    TITLE_LANGUAGES = [('en', 'English'), ('ml', 'Malayalam')]
    OVERLAYS = [('standard', 'Standard'), ('strong', 'Darker (for bright photos)')]
    FOCUS_POINTS = [
        ('50% 50%', 'Centre'), ('50% 25%', 'Upper part'), ('50% 75%', 'Lower part'),
        ('30% 50%', 'Left side'), ('70% 50%', 'Right side'),
    ]

    indicator = models.CharField('short name', max_length=30,
                                 help_text='Shown under the slider next to the slide number, e.g. "Home care".')
    label = models.CharField('small heading', max_length=100, blank=True,
                             help_text='The small line above the title, e.g. "For Homeowners Living Abroad".')
    title_line_1 = models.CharField('title, line 1', max_length=80)
    title_line_2 = models.CharField('title, line 2', max_length=80, blank=True)
    title_language = models.CharField(max_length=2, choices=TITLE_LANGUAGES, default='en',
                                      help_text='Choose Malayalam for a Malayalam title so it uses the Malayalam font.')
    text = models.TextField('description', max_length=300, blank=True)

    image = models.ImageField(
        'photo', upload_to='hero/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']), validate_hero_photo],
        help_text='A landscape photo, at least 1200 px wide (1920 px or more is best). JPG, PNG or WebP. '
                  'Web-ready copies are made automatically.')
    image_alt = models.CharField('photo description', max_length=200,
                                 help_text='Describe the photo for visitors using screen readers, '
                                           'e.g. "A Kerala home with a tiled roof and a tropical garden".')
    image_position = models.CharField(
        'photo focus', max_length=20, default='50% 50%',
        validators=[RegexValidator(r'^\d{1,3}% \d{1,3}%$', 'Use two percentages, e.g. "50% 50%".')],
        help_text='Which part of the photo stays in view on narrow screens. A preset from the list, or two '
                  'percentages (left/right, then top/bottom), e.g. "50% 45%".')
    overlay = models.CharField('text background', max_length=10, choices=OVERLAYS, default='standard',
                               help_text='The dark shade behind the text. Choose "Darker" if the text is hard to read.')
    image_large = models.ImageField(upload_to='hero/', blank=True, editable=False)   # 1920 px WebP, made on save
    image_small = models.ImageField(upload_to='hero/', blank=True, editable=False)   # 960 px WebP, made on save

    primary_label = models.CharField('main button text', max_length=40, default='Request a Service')
    primary_link = models.CharField('main button link', max_length=20, choices=LINK_TARGETS, default='#enquiry-form')
    primary_url = models.CharField('main button custom link', max_length=200, blank=True,
                                   help_text='Optional. Overrides the link above, e.g. a full https:// address.')
    secondary_label = models.CharField('second button text', max_length=40, blank=True,
                                       help_text='Leave empty to show only the main button.')
    secondary_link = models.CharField('second button link', max_length=20, choices=LINK_TARGETS, default='#services')
    secondary_url = models.CharField('second button custom link', max_length=200, blank=True)

    is_published = models.BooleanField('show on website', default=True)
    order = models.PositiveIntegerField(default=0, help_text='Lower numbers come first. The first slide loads first.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    WEB_COPIES = {'image': [('image_large', 1920), ('image_small', 960)]}

    class Meta:
        ordering = ['order', 'pk']
        verbose_name = 'hero slide'

    def __str__(self):
        return f'{self.indicator}: {self.title_line_1}'

    @staticmethod
    def resolve_link(target, custom):
        if custom:
            return custom
        return target if target.startswith('#') else reverse(target)

    @property
    def primary_href(self):
        return self.resolve_link(self.primary_link, self.primary_url)

    @property
    def secondary_href(self):
        return self.resolve_link(self.secondary_link, self.secondary_url)


@receiver(post_delete)
def delete_web_copies(sender, instance, **kwargs):
    """Deleting a slide or service (also in bulk from the admin list) removes its photo files."""
    if isinstance(instance, WebCopiesMixin):
        instance.delete_photo_files()


class ServiceQuerySet(models.QuerySet):
    def on_website(self):
        return self.filter(is_published=True)

    def in_enquiry_form(self):
        return self.filter(in_enquiry_form=True)


class Service(WebCopiesMixin):
    """A service: home page card, footer link, Services page card and detail section, and an enquiry form option.

    Managed in the admin (Website content > Services). "Show on website" controls the pages; "Offer in enquiry form"
    controls the form's checkboxes, so an option such as "Carpentry" can be in the form without a page of its own.
    With both unticked a service is retired: hidden everywhere, but older enquiries still show its name.
    """

    # Icons available in templates/partials/icons.html
    ICONS = [
        ('droplet', 'Water drop (plumbing)'), ('zap', 'Lightning (electrical)'), ('sparkle', 'Sparkle (cleaning)'),
        ('hammer', 'Hammer (repairs)'), ('leaf', 'Leaf (garden)'), ('home', 'House'), ('receipt', 'Receipt (bills)'),
        ('clipboard', 'Clipboard'), ('calendar', 'Calendar'), ('search', 'Magnifier (inspection)'),
        ('layers', 'Layers'), ('sliders', 'Sliders'), ('heart', 'Heart'), ('map-pin', 'Map pin'), ('globe', 'Globe'),
        ('clock', 'Clock'), ('video', 'Video camera'), ('star', 'Star'), ('check', 'Tick'),
    ]
    PHOTO_HELP = 'A landscape photo, at least 800 px wide (1200 px or more is best). Web-ready copies are made automatically.'

    # Basics
    title = models.CharField(max_length=80, help_text='E.g. "Plumbing Services". Used on the Services and Service Areas pages.')
    home_title = models.CharField('short title', max_length=80, blank=True,
                                  help_text='Optional. A different title for the home page card, the footer and the About '
                                            'page; leave empty to use the title.')
    short_name = models.CharField(max_length=40, help_text='Used in "Request plumbing" links, e.g. "Plumbing".')
    slug = models.SlugField(unique=True, max_length=60,
                            help_text='Part of the web address of the service\'s section, e.g. /services/#plumbing.')
    icon = models.CharField(max_length=20, choices=ICONS, default='home')

    # Home page card
    description = models.TextField('home card text', max_length=300, blank=True)
    includes = models.TextField('typically includes', blank=True,
                                help_text='Shown under "Learn more" on the home page card. One item per line.')
    card_image = models.ImageField('card photo', upload_to='services/', blank=True,
                                   validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']), validate_service_photo],
                                   help_text=PHOTO_HELP + ' Used on the home page and Services page cards.')
    card_alt = models.CharField('card photo description', max_length=200, blank=True)
    card_large = models.ImageField(upload_to='services/', blank=True, editable=False)   # 1200 px WebP
    card_small = models.ImageField(upload_to='services/', blank=True, editable=False)   # 640 px WebP

    # Services page
    summary = models.TextField('Services page card text', max_length=300, blank=True)
    intro = models.TextField('detail introduction', max_length=800, blank=True,
                             help_text='The paragraph in the service\'s detail section on the Services page.')
    activities = models.TextField('examples of what we can help with', blank=True, help_text='One item per line.')
    detail_image = models.ImageField('detail photo', upload_to='services/', blank=True,
                                     validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']), validate_service_photo],
                                     help_text=PHOTO_HELP + ' Used in the detail section on the Services page.')
    detail_alt = models.CharField('detail photo description', max_length=200, blank=True)
    detail_large = models.ImageField(upload_to='services/', blank=True, editable=False)   # 1200 px WebP
    detail_small = models.ImageField(upload_to='services/', blank=True, editable=False)   # 640 px WebP

    # Enquiry form
    enquiry_key = models.SlugField(
        'enquiry key', unique=True, max_length=40,
        help_text='Saved with each enquiry. Cannot be changed later, so older enquiries keep their service. '
                  '"bill-payments" switches on the bill questions in the form.')
    form_label = models.CharField('enquiry form label', max_length=60,
                                  help_text='The checkbox text in the enquiry form, e.g. "Plumbing".')

    is_published = models.BooleanField('show on website', default=True,
                                       help_text='Home page, footer, Services page and Service Areas page.')
    in_enquiry_form = models.BooleanField('offer in enquiry form', default=True)
    order = models.PositiveIntegerField(default=0, help_text='Lower numbers come first, on the pages and in the form.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    WEB_COPIES = {
        'card_image': [('card_large', 1200), ('card_small', 640)],
        'detail_image': [('detail_large', 1200), ('detail_small', 640)],
    }
    # Needed before a service can be shown on the website (a form-only option needs none of them)
    WEBSITE_FIELDS = ['description', 'card_image', 'card_alt', 'summary', 'intro', 'activities', 'detail_image',
                      'detail_alt']

    objects = ServiceQuerySet.as_manager()

    class Meta:
        ordering = ['order', 'pk']

    def __str__(self):
        return self.title

    def clean(self):
        if self.is_published:
            missing = {name: 'Needed to show the service on the website.'
                       for name in self.WEBSITE_FIELDS if not getattr(self, name)}
            if missing:
                raise ValidationError(missing)

    @property
    def card_title(self):
        return self.home_title or self.title

    @staticmethod
    def lines(text):
        return [line.strip() for line in text.splitlines() if line.strip()]

    @property
    def includes_list(self):
        return self.lines(self.includes)

    @property
    def activities_list(self):
        return self.lines(self.activities)

    def used_in_enquiries(self):
        # Enquiry.services is a JSON list of keys, e.g. ["plumbing", "garden"]; the quotes make the match exact.
        return Enquiry.objects.filter(services__icontains=f'"{self.enquiry_key}"').exists()

    @classmethod
    def enquiry_choices(cls):
        """(key, label) pairs for the enquiry form's service checkboxes."""
        return list(cls.objects.in_enquiry_form().values_list('enquiry_key', 'form_label'))


class FAQQuerySet(models.QuerySet):
    def for_page(self, page):
        return self.filter(page=page, is_published=True)


class FAQ(models.Model):
    """A question and answer in one page's FAQ section, managed in the admin (Website content > FAQs)."""

    PAGES = [
        ('home', 'Home page'),
        ('services', 'Services page'),
        ('how_it_works', 'How It Works page'),
        ('why_choose_us', 'Why Choose Us page'),
        ('service_areas', 'Service Areas page'),
        ('contact', 'Contact page'),
    ]

    page = models.CharField(max_length=20, choices=PAGES, db_index=True,
                            help_text='The page whose FAQ section shows this question.')
    question = models.CharField(max_length=200)
    answer = models.TextField(max_length=1200, help_text='Plain text. Press Enter for a new line.')
    lists_coverage = models.BooleanField(
        'answer with the confirmed service areas', default=False,
        help_text='Once service areas are confirmed (core/content.py), the website replaces this answer with a '
                  'sentence naming them. Until then the answer above is shown. For the "Which areas do you cover?" '
                  'question on the Why Choose Us and Service Areas pages.')
    is_published = models.BooleanField('show on website', default=True)
    order = models.PositiveIntegerField(default=0, help_text='Lower numbers come first.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = FAQQuerySet.as_manager()

    class Meta:
        ordering = ['page', 'order', 'pk']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'

    def __str__(self):
        return self.question
