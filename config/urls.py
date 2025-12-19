"""
URL configuration for SmartDojo project.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Apps
    path('', RedirectView.as_view(pattern_name='users:dashboard', permanent=False)),
    path('users/', include('apps.users.urls', namespace='users')),
    path('courses/', include('apps.courses.urls', namespace='courses')),
    path('assessments/', include('apps.assessments.urls', namespace='assessments')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
