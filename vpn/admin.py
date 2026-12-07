from django.contrib import admin

from vpn.models import Tariff, Subscription, Server, ServerPhoto, Profile, Payment


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_days', 'price', 'device_limit')
    list_filter = ('duration_days',)
    search_fields = ('name',)
    filter_horizontal = ('servers',)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'tariff', 'started_at', 'expires_at', 'is_active')
    list_filter = ('is_active', 'tariff')
    search_fields = ('user__username',)


@admin.register(Server)
class ServerAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'city', 'ip_address', 'protocol', 'is_active', 'created_at', 'picture')
    list_filter = ('country', 'city', 'protocol', 'is_active')
    search_fields = ('name', 'country', 'city', 'ip_address')

@admin.register(ServerPhoto)
class ServerPhotoAdmin(admin.ModelAdmin):
    list_display = ('server', 'picture')

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance')
    search_fields = ('user__username',)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'status', 'subscription', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username',)
