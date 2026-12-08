import openpyxl
from openpyxl.styles import Font
from django.http import HttpResponse
from django.utils import timezone

import pyotp
from django.core.cache import cache
from rest_framework.permissions import BasePermission

from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, IsAuthenticatedOrReadOnly, IsAuthenticated, AllowAny
from rest_framework import pagination, serializers
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.middleware.csrf import get_token
from vpn.models import Tariff, Subscription, Server, ServerPhoto, Profile, Payment
from django.db.models import Avg, Count, Max, Min, Sum, Q
from vpn.serializers import (
    TariffSerializer,
    SubscriptionSerializer,
    ServerSerializer,
    ServerPhotoSerializer,
    ProfileSerializer,
    PaymentSerializer,
)

class OTPRequired(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and cache.get(f'otp_good_{request.user.id}', False))
    
class TariffViewSet(ModelViewSet):
    queryset = Tariff.objects.all()
    serializer_class = TariffSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'get_stats'):
            return [AllowAny()]
        return [IsAdminUser(), OTPRequired()]
    
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.FloatField()
        min = serializers.FloatField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("price"),
            max=Max("price"),
            min=Min("price"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class SubscriptionViewSet(ModelViewSet):
    queryset = Subscription.objects.select_related('user', 'tariff')
    serializer_class = SubscriptionSerializer
    pagination_class = pagination.PageNumberPagination

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'get_stats'):
            return [AllowAny()]
        return [IsAuthenticated(), OTPRequired()]

    def get_queryset(self):
        qs = super().get_queryset()
        tariff = self.request.query_params.get('tariff')
        is_active = self.request.query_params.get('is_active')

        if not self.request.user.is_authenticated:
            return qs.none()

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user=user_id)
        else:
            qs = qs.filter(user=self.request.user)

        if tariff:
            qs = qs.filter(tariff=tariff)
        if is_active:
            qs = qs.filter(is_active=(is_active == 'true'))

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        active = serializers.IntegerField()
        inactive = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            active=Count("id", filter=Q(is_active=True)),
            inactive=Count("id", filter=Q(is_active=False)),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class ServerViewSet(ModelViewSet):
    queryset = Server.objects.all()
    serializer_class = ServerSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'get_photos', 'get_stats'):
            return [AllowAny()]
        return [IsAdminUser(), OTPRequired()]

    @action(detail=True, methods=['GET'], url_path='photos')
    def get_photos(self, *args, **kwargs):
        server = self.get_object()
        serializer = ServerPhotoSerializer(server.photos.all(), many=True, context={'request': self.request})
        return Response(serializer.data)

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        active = serializers.IntegerField()
        countries = serializers.IntegerField()
    
    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            active=Count("id", filter=Q(is_active=True)),
            countries=Count("country", distinct=True),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class ServerPhotoViewSet(ModelViewSet):
    queryset = ServerPhoto.objects.all()
    serializer_class = ServerPhotoSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser(), OTPRequired()]

class ProfileViewSet(ModelViewSet):
    queryset = Profile.objects.select_related('user').order_by('id')
    serializer_class = ProfileSerializer
    permission_classes = [IsAdminUser]

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdminUser(), OTPRequired()]
        return super().get_permissions()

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
                "otp_good": cache.get(f'otp_good_{request.user.id}', False),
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

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        total_balance = serializers.FloatField()
        avg_balance = serializers.FloatField()
        admins = serializers.IntegerField()


    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            total_balance=Sum("balance"),
            avg_balance=Avg("balance"),
            admins=Count("id", filter=Q(user__is_superuser=True)),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


    class OTPSerializer(serializers.Serializer):
        key = serializers.CharField()

    @action(detail=False, url_path='otp-login', methods=['POST'],
            serializer_class=OTPSerializer, permission_classes=[IsAuthenticated])
    def otp_login(self, *args, **kwargs):
        totp = pyotp.TOTP(self.request.user.profile.otp_key)

        serializer = self.get_serializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)

        success = False
        if totp.verify(serializer.validated_data['key'], valid_window=1):
            cache.set(f'otp_good_{self.request.user.id}', True, 300)
            success = True

        return Response({'success': success})

    @action(detail=False, url_path='otp-status', permission_classes=[IsAuthenticated])
    def get_otp_status(self, *args, **kwargs):
        return Response({'otp_good': cache.get(f'otp_good_{self.request.user.id}', False)})

    @action(detail=False, url_path='otp-url', permission_classes=[IsAuthenticated])
    def get_otp_url(self, *args, **kwargs):
        url = pyotp.TOTP(self.request.user.profile.otp_key).provisioning_uri(
            name=self.request.user.username, issuer_name="vvultura VPN")
        return Response({'url': url})


class PaymentViewSet(ModelViewSet):
    queryset = Payment.objects.select_related('user', 'subscription__tariff')
    serializer_class = PaymentSerializer
    pagination_class = pagination.PageNumberPagination

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'get_stats', 'export_excel'):
            return [AllowAny()]
        return [IsAdminUser(), OTPRequired()]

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

        status = self.request.query_params.get('status')
        tariff = self.request.query_params.get('tariff')

        if status:
            qs = qs.filter(status=status)
        if tariff:
            qs = qs.filter(subscription__tariff=tariff)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        total = serializers.FloatField()
        avg = serializers.FloatField()
        success = serializers.IntegerField()


    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            total=Sum("amount"),
            avg=Avg("amount"),
            success=Count("id", filter=Q(status="success")),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(detail=False, methods=["GET"], url_path="export-excel")
    def export_excel(self, request, *args, **kwargs):
        payments = self.get_queryset().order_by('-created_at')

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Платежи"

        ws.append(["№", "Клиент", "Тариф", "Сумма", "Статус", "Дата"])
        for cell in ws[1]:
            cell.font = Font(bold=True)

        total = 0
        for payment in payments:
            ws.append([
                payment.id,
                payment.user.username,
                payment.subscription.tariff.name if payment.subscription else "Без подписки",
                float(payment.amount),
                payment.get_status_display(),
                timezone.localtime(payment.created_at).strftime("%d.%m.%Y %H:%M"),
            ])
            total += payment.amount

        ws.append([])
        ws.append(["Всего платежей:", payments.count()])
        ws.append(["Общая сумма:", float(total)])

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename=payments.xlsx'
        wb.save(response)
        return response