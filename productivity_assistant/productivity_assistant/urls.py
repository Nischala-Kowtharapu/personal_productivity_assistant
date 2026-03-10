from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.urls import path , include
from users import views as user_views

from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', user_views.register, name='app-register'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='app-login'),
    path('profile/', user_views.profile , name='app-profile'),
    path('',include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
