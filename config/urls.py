"""URL configuration for the Karyasthar Property Care site."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
]

# Uploaded files while developing (DEBUG only; the live web server serves MEDIA_ROOT itself).
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
