from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Admin panel
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/', include('library.urls')),
    
    # DRF browsable API login/logout
    path('api-auth/', include('rest_framework.urls')),
]

# Customize admin site headers
admin.site.site_header = "Library Management System"
admin.site.site_title = "Library Admin"
admin.site.index_title = "Welcome to Library Management System"