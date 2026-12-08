from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, IsAuthenticatedOrReadOnly, IsAuthenticated, AllowAny
from rest_framework import pagination, filters
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.middleware.csrf import get_token
from vpn.models import Tariff, Subscription, Server, ServerPhoto, Profile, Payment
from vpn.serializers import (
    TariffSerializer,
    SubscriptionSerializer,
    ServerSerializer,
    ServerPhotoSerializer,
    ProfileSerializer,
    PaymentSerializer,
)


class TariffViewSet(ModelViewSet):
    queryset = Tariff.objects.all()
    serializer_class = TariffSerializer

    def get_permissions(self):
        # смотреть могут все, менять только админ
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser()]


class SubscriptionViewSet(ModelViewSet):
    queryset = Subscription.objects.select_related('user', 'tariff')
    serializer_class = SubscriptionSerializer
    pagination_class = pagination.PageNumberPagination

    def get_permissions(self):
        # смотреть могут все (гость получит пустой список), менять — только вошедшие
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user=user_id)
        else:
            qs = qs.filter(user=self.request.user)

        return qs

class ServerViewSet(ModelViewSet):
    queryset = Server.objects.all()
    serializer_class = ServerSerializer

    def get_permissions(self):
        # смотреть (и альбом тоже) могут все, менять только админ
        if self.action in ('list', 'retrieve', 'get_photos'):
            return [AllowAny()]
        return [IsAdminUser()]

    @action(detail=True, methods=['GET'], url_path='photos')
    def get_photos(self, *args, **kwargs):
        server = self.get_object()
        serializer = ServerPhotoSerializer(server.photos.all(), many=True, context={'request': self.request})
        return Response(serializer.data)

class ServerPhotoViewSet(ModelViewSet):
    queryset = ServerPhoto.objects.all()
    serializer_class = ServerPhotoSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser()]

class ProfileViewSet(ModelViewSet):
    queryset = Profile.objects.select_related('user').order_by('id')
    serializer_class = ProfileSerializer
    permission_classes = [IsAdminUser]  # клиентов видит и меняет только админ

    def perform_destroy(self, instance):
        # каскадное удаление 
        instance.user.delete()

    @action(detail=False, url_path="me", methods=['GET'], permission_classes=[AllowAny])
    def get_me(self, request, *args, **kwargs):
        get_token(request) 
        data = {'is_authenticated': request.user.is_authenticated}
        if request.user.is_authenticated:
            data.update({
                "id": request.user.id,
                "username": request.user.username,
                "role": request.user.profile.role,
                "is_superuser": request.user.is_superuser,
            })
        return Response(data)

    @action(detail=False, url_path="login", methods=['POST'], permission_classes=[AllowAny])
    def login(self, request, *args, **kwargs):
        user = authenticate(
            username=self.request.data.get('username'),
            password=self.request.data.get('password'),
        )
        if user:
            django_login(self.request, user)
            return Response({'success': True}, status=200)
        return Response({'success': False}, status=403)

    @action(detail=False, url_path="logout", methods=['POST'], permission_classes=[AllowAny])
    def logout(self, request, *args, **kwargs):
        django_logout(self.request)
        return Response()


class PaymentViewSet(ModelViewSet):
    queryset = Payment.objects.select_related('user', 'subscription__tariff')
    serializer_class = PaymentSerializer
    pagination_class = pagination.PageNumberPagination

    def get_permissions(self):
        # смотреть могут все (гость получит пустой список), менять — только админ
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser()]

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user=user_id)
        else:
            qs = qs.filter(user=self.request.user)

        return qs
