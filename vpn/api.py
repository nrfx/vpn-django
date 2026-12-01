from rest_framework.viewsets import ModelViewSet

from vpn.models import Tariff, Subscription, Server, Profile, Payment
from vpn.serializers import (
    TariffSerializer,
    SubscriptionSerializer,
    ServerSerializer,
    ProfileSerializer,
    PaymentSerializer,
)


class TariffViewSet(ModelViewSet):
    queryset = Tariff.objects.all()
    serializer_class = TariffSerializer


class SubscriptionViewSet(ModelViewSet):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer


class ServerViewSet(ModelViewSet):
    queryset = Server.objects.all()
    serializer_class = ServerSerializer


class ProfileViewSet(ModelViewSet):
    queryset = Profile.objects.select_related('user').order_by('id')
    serializer_class = ProfileSerializer

    def perform_destroy(self, instance):
        # каскадное удаление 
        instance.user.delete()


class PaymentViewSet(ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
