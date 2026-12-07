"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from debug_toolbar.toolbar import debug_toolbar_urls
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from vpn import views
from rest_framework.routers import DefaultRouter
from vpn.api import (
    TariffViewSet,
    SubscriptionViewSet,
    ServerViewSet,
    ServerPhotoViewSet,
    ProfileViewSet,
    PaymentViewSet,
)

router = DefaultRouter()
router.register('tariffs', TariffViewSet)
router.register('subscriptions', SubscriptionViewSet)
router.register('servers', ServerViewSet)
router.register('server-photos', ServerPhotoViewSet)
router.register('profile', ProfileViewSet)
router.register('payments', PaymentViewSet)

urlpatterns = [
    path('', views.TariffsView.as_view(), name='show_tariffs'),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) \
  + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) \
  + debug_toolbar_urls()
