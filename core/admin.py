from django.conf import settings
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.contrib.filters.admin import ChoicesDropdownFilter
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import FAQ, Enquiry, HeroSlide, Service, Testimonial


# ---------------------------------------------------------------------------
# Callbacks used by the UNFOLD setting (config/settings.py)
# ---------------------------------------------------------------------------

def new_enquiries_badge(request):
    """Sidebar badge: how many enquiries are still marked New."""
    count = Enquiry.objects.filter(status='new').count()
    return count or None


def environment_callback(request):
    """Label in the admin header so nobody mistakes a development copy for the live site."""
    if settings.DEBUG:
        return ['Development', 'warning']
    return None


# ---------------------------------------------------------------------------
# Enquiries
# ---------------------------------------------------------------------------

@admin.register(Enquiry)
class EnquiryAdmin(ModelAdmin):
    list_display = ('full_name', 'created_at', 'status', 'contact_method', 'full_phone', 'email',
                    'country', 'district', 'village', 'property_location')
    list_filter = (
        ('status', ChoicesDropdownFilter),
        ('contact_method', ChoicesDropdownFilter),
        ('frequency', ChoicesDropdownFilter),
        ('property_type', ChoicesDropdownFilter),
        'district',
        ('local_body_type', ChoicesDropdownFilter),
        'created_at',
    )
    list_filter_submit = True    # dropdown filters apply with one "Apply filters" button
    list_editable = ('status',)
    search_fields = ('full_name', 'email', 'phone_number', 'country', 'property_location', 'district', 'taluk',
                     'village', 'local_body_name', 'house_number', 'local_contact_name', 'local_contact_phone', 'message')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'services_display', 'bills_display', 'consent')
    warn_unsaved_form = True     # warn before leaving an enquiry with unsaved changes
    fieldsets = (
        ('Customer', {'fields': ('full_name', 'email', ('phone_country_code', 'phone_number'), 'country', 'contact_method')}),
        ('Property', {'fields': ('property_type', ('district', 'taluk', 'village'), 'house_number', 'property_location')}),
        ('Local body', {'fields': (('local_body_type', 'local_body_name'), 'ward_number', 'residents_association_number')}),
        ('Local contact person', {'fields': ('local_contact_name', 'local_contact_phone')}),
        ('Requirements', {'fields': ('services_display', 'bills_display', 'other_bill_details', 'frequency', 'message')}),
        ('Handling', {'fields': ('status', 'consent', 'created_at')}),
    )

    @admin.display(description='Phone')
    def full_phone(self, obj):
        return obj.full_phone


# ---------------------------------------------------------------------------
# Website content: hero slider on the home page
# ---------------------------------------------------------------------------

@admin.register(HeroSlide)
class HeroSlideAdmin(ModelAdmin):
    list_display = ('thumbnail', 'indicator', 'title_line_1', 'is_published', 'order', 'updated_at')
    list_display_links = ('thumbnail', 'indicator')
    list_editable = ('is_published', 'order')   # show/hide and reorder straight from the list
    list_filter = ('is_published', 'title_language')
    search_fields = ('indicator', 'label', 'title_line_1', 'title_line_2', 'text')
    readonly_fields = ('preview', 'created_at', 'updated_at')
    warn_unsaved_form = True
    fieldsets = (
        ('Text', {'fields': ('indicator', 'label', 'title_line_1', 'title_line_2', 'title_language', 'text')}),
        ('Photo', {
            'description': 'Upload a wide photo. The website shows 1920 px and 960 px WebP copies made from it.',
            'fields': ('image', 'preview', 'image_alt', 'image_position', 'overlay'),
        }),
        ('Buttons', {
            'description': 'Pick where each button goes. A custom link (e.g. https://...) overrides the choice.',
            'fields': (('primary_label', 'primary_link'), 'primary_url',
                       ('secondary_label', 'secondary_link'), 'secondary_url'),
        }),
        ('On the website', {'fields': ('is_published', 'order')}),
        ('History', {'fields': ('created_at', 'updated_at')}),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name == 'image_position':
            field.help_text += ' Presets: ' + ', '.join(f'{label} = {value}' for value, label in HeroSlide.FOCUS_POINTS) + '.'
        return field

    @admin.display(description='Photo')
    def thumbnail(self, obj):
        if not obj.image_small:
            return '-'
        return format_html('<img src="{}" alt="" style="width:96px;height:54px;object-fit:cover;border-radius:6px">',
                           obj.image_small.url)

    @admin.display(description='Current photo')
    def preview(self, obj):
        if not obj.image_small:
            return 'The preview appears here after saving.'
        return format_html('<img src="{}" alt="" style="max-width:480px;width:100%;aspect-ratio:16/9;'
                           'object-fit:cover;object-position:{};border-radius:8px">',
                           obj.image_small.url, obj.image_position)


# ---------------------------------------------------------------------------
# Website content: services (home page, Services page, footer, enquiry form)
# ---------------------------------------------------------------------------

@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    list_display = ('thumbnail', 'title', 'form_label', 'is_published', 'in_enquiry_form', 'order', 'updated_at')
    list_display_links = ('thumbnail', 'title')
    list_editable = ('is_published', 'in_enquiry_form', 'order')   # show/hide and reorder straight from the list
    list_filter = ('is_published', 'in_enquiry_form')
    list_filter_submit = True
    search_fields = ('title', 'home_title', 'form_label', 'description', 'summary', 'intro', 'activities', 'includes')
    readonly_fields = ('card_preview', 'detail_preview', 'created_at', 'updated_at')
    prepopulated_fields = {'slug': ('title',)}
    warn_unsaved_form = True
    fieldsets = (
        ('Service', {'fields': ('title', 'home_title', 'short_name', 'slug', 'icon')}),
        ('Home page card', {
            'description': 'The card in the home page "Our Services" section. Its photo is also used on the Services '
                           'page card.',
            'fields': ('description', 'includes', 'card_image', 'card_preview', 'card_alt'),
        }),
        ('Services page', {
            'description': 'The card under "Service Categories" and the detail section under "A Closer Look at Each '
                           'Service".',
            'fields': ('summary', 'intro', 'activities', 'detail_image', 'detail_preview', 'detail_alt'),
        }),
        ('Enquiry form', {'fields': ('form_label', 'enquiry_key')}),
        ('Where it appears', {
            'description': '"Show on website" needs every text and photo field above. A service can be offered in '
                           'the enquiry form only (like "Carpentry") with just its title, names and form label. '
                           'Untick both to retire a service: older enquiries still show its name.',
            'fields': ('is_published', 'in_enquiry_form', 'order'),
        }),
        ('History', {'fields': ('created_at', 'updated_at')}),
    )

    def get_readonly_fields(self, request, obj=None):
        # Older enquiries store the key: it cannot change once the service exists.
        fields = super().get_readonly_fields(request, obj)
        return (*fields, 'enquiry_key') if obj else fields

    def get_prepopulated_fields(self, request, obj=None):
        return {'slug': ('title',), 'enquiry_key': ('short_name',)} if obj is None else {'slug': ('title',)}

    def has_delete_permission(self, request, obj=None):
        # A service chosen in any enquiry cannot be deleted (its name would be lost): retire it instead.
        if obj is not None and obj.used_in_enquiries():
            return False
        return super().has_delete_permission(request, obj)

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop('delete_selected', None)   # delete one at a time, so the check above always applies
        return actions

    @admin.display(description='Photo')
    def thumbnail(self, obj):
        if not obj.card_small:
            return '-'
        return format_html('<img src="{}" alt="" style="width:80px;height:54px;object-fit:cover;border-radius:6px">',
                           obj.card_small.url)

    @staticmethod
    def _preview(file):
        if not file:
            return 'The preview appears here after saving.'
        return format_html('<img src="{}" alt="" style="max-width:360px;width:100%;aspect-ratio:4/3;object-fit:cover;'
                           'border-radius:8px">', file.url)

    @admin.display(description='Current card photo')
    def card_preview(self, obj):
        return self._preview(obj.card_small)

    @admin.display(description='Current detail photo')
    def detail_preview(self, obj):
        return self._preview(obj.detail_small)


# ---------------------------------------------------------------------------
# Website content: FAQ sections (one list per page)
# ---------------------------------------------------------------------------

@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = ('question', 'page', 'is_published', 'order', 'updated_at')
    list_display_links = ('question',)
    list_editable = ('is_published', 'order')   # show/hide and reorder straight from the list
    list_filter = (('page', ChoicesDropdownFilter), 'is_published')
    list_filter_submit = True
    search_fields = ('question', 'answer')
    readonly_fields = ('created_at', 'updated_at')
    actions = ('copy_to_page',)
    warn_unsaved_form = True
    fieldsets = (
        ('Question', {'fields': ('page', 'question', 'answer', 'lists_coverage')}),
        ('On the website', {
            'description': 'Each page shows its own FAQs, lowest order number first. Filter the list by page to '
                           'see one page\'s questions in their order.',
            'fields': ('is_published', 'order'),
        }),
        ('History', {'fields': ('created_at', 'updated_at')}),
    )

    def get_changeform_initial_data(self, request):
        # "Add FAQ" from a list filtered by page (?page__exact=contact) starts on that page.
        initial = super().get_changeform_initial_data(request)
        changelist_filters = dict(pair.split('=', 1) for pair in
                                  request.GET.get('_changelist_filters', '').split('&') if '=' in pair)
        page = changelist_filters.get('page__exact')
        if page in dict(FAQ.PAGES):
            initial.setdefault('page', page)
        return initial

    @admin.action(description='Copy the selected FAQs to another page')
    def copy_to_page(self, request, queryset):
        from django.shortcuts import redirect
        target = request.POST.get('target_page')
        if target in dict(FAQ.PAGES):
            last = FAQ.objects.filter(page=target).order_by('-order').values_list('order', flat=True).first() or 0
            for step, faq in enumerate(queryset.order_by('page', 'order', 'pk'), start=1):
                FAQ.objects.create(page=target, question=faq.question, answer=faq.answer, is_published=False,
                                   lists_coverage=faq.lists_coverage, order=last + step * 10)
            self.message_user(request, f'Copied {queryset.count()} FAQ(s) to the {dict(FAQ.PAGES)[target]}, '
                                       'hidden. Check them, then tick "show on website".')
            return redirect(f"{request.path}?page__exact={target}")
        from django.template.response import TemplateResponse
        return TemplateResponse(request, 'admin/core/faq/copy_to_page.html', {
            **self.admin_site.each_context(request), 'title': 'Copy FAQs to another page', 'faqs': queryset,
            'pages': FAQ.PAGES, 'opts': self.model._meta,
            'action_checkbox_name': admin.helpers.ACTION_CHECKBOX_NAME})


# ---------------------------------------------------------------------------
# Website content: testimonials for the home page slider
# ---------------------------------------------------------------------------

@admin.register(Testimonial)
class TestimonialAdmin(ModelAdmin):
    list_display = ('name', 'detail', 'stars', 'is_sample', 'is_published', 'order', 'updated_at')
    list_display_links = ('name',)
    list_editable = ('is_published', 'order')   # show/hide and reorder straight from the list
    list_filter = ('is_published', 'is_sample', 'rating')
    list_filter_submit = True
    search_fields = ('name', 'detail', 'quote')
    readonly_fields = ('created_at', 'updated_at')
    warn_unsaved_form = True
    fieldsets = (
        ('Testimonial', {'fields': ('name', 'detail', 'quote', 'rating')}),
        ('On the website', {
            'description': 'Only published testimonials appear in the home page slider, lowest order number first. '
                           'Publish real reviews only with the client\'s permission.',
            'fields': ('is_published', 'order', 'is_sample'),
        }),
        ('History', {'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='Rating', ordering='rating')
    def stars(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating) if obj.rating else '-'


# ---------------------------------------------------------------------------
# Users and groups: re-registered so their pages use unfold's forms and styling
# ---------------------------------------------------------------------------

admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass
