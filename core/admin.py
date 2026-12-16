from django.contrib import admin

from .models import Enquiry


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'created_at', 'status', 'contact_method', 'full_phone', 'email', 'country', 'property_location')
    list_filter = ('status', 'contact_method', 'frequency', 'property_type', 'created_at')
    list_editable = ('status',)
    search_fields = ('full_name', 'email', 'phone_number', 'country', 'property_location', 'message')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'services_display', 'consent')
    fieldsets = (
        ('Customer', {'fields': ('full_name', 'email', ('phone_country_code', 'phone_number'), 'country', 'contact_method')}),
        ('Property', {'fields': ('property_location', 'property_type')}),
        ('Requirements', {'fields': ('services_display', 'frequency', 'message')}),
        ('Handling', {'fields': ('status', 'consent', 'created_at')}),
    )

    @admin.display(description='Phone')
    def full_phone(self, obj):
        return obj.full_phone
