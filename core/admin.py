from django.contrib import admin

from .models import Enquiry


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'created_at', 'status', 'contact_method', 'full_phone', 'email', 'country', 'district', 'village', 'property_location')
    list_filter = ('status', 'contact_method', 'frequency', 'property_type', 'district', 'local_body_type', 'created_at')
    list_editable = ('status',)
    search_fields = ('full_name', 'email', 'phone_number', 'country', 'property_location', 'district', 'taluk',
                     'village', 'local_body_name', 'house_number', 'local_contact_name', 'local_contact_phone', 'message')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'services_display', 'bills_display', 'consent')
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
