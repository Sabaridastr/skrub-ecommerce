from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [

    # Admin
    path('admin/', admin.site.urls),

    # Store App (Home + All Store URLs)
    path('', include('store.urls')),

    # Django Authentication (login, logout, password reset)
    path('accounts/', include('django.contrib.auth.urls')),

]

# Serve MEDIA files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
