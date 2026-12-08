from django.contrib.auth.models import User
from rest_framework import serializers

from vpn.models import Tariff, Subscription, Server, ServerPhoto, Profile, Payment


class TariffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tariff
        fields = ['id', 'name', 'duration_days', 'price', 'device_limit', 'picture', 'servers']


class SubscriptionSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    tariff_name = serializers.CharField(source='tariff.name', read_only=True)

    def create(self, validated_data):
        if 'request' in self.context:
            request = self.context['request']
            # обычный юзер всегда создаёт для себя, админ — для выбранного (или для себя, если не выбрал)
            if not request.user.is_superuser or 'user' not in validated_data:
                validated_data['user'] = request.user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'request' in self.context:
            # менять владельца может только админ
            if not self.context['request'].user.is_superuser:
                validated_data.pop('user', None)
        return super().update(instance, validated_data)

    class Meta:
        model = Subscription
        fields = ['id', 'user', 'user_name', 'tariff', 'tariff_name',
                  'started_at', 'expires_at', 'is_active']
        read_only_fields = ['started_at']
        extra_kwargs = {'user': {'required': False}}


class ServerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Server
        fields = ['id', 'name', 'country', 'city', 'ip_address', 'protocol', 'is_active', 'created_at', 'picture']
        read_only_fields = ['created_at']

class ServerPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServerPhoto
        fields = ['id', 'server', 'picture']


class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username')
    email = serializers.EmailField(source='user.email', required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Profile
        fields = ['id', 'user', 'username', 'email', 'password', 'balance', 'role', 'picture']
        read_only_fields = ['user']

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        password = validated_data.pop('password', None)
        user = User.objects.create_user(
            username=user_data['username'],
            email=user_data.get('email', ''),
            password=password,
        )

        profile = user.profile
        for field, value in validated_data.items():
            setattr(profile, field, value)
        profile.save()
        return profile

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        password = validated_data.pop('password', None)
        user = instance.user
        for field, value in user_data.items():
            setattr(user, field, value)
        if password:
            user.set_password(password)
        user.save()
        return super().update(instance, validated_data)


class PaymentSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    subscription_name = serializers.CharField(source='subscription.tariff.name', read_only=True, default=None)
    subscription = serializers.PrimaryKeyRelatedField(
        queryset=Subscription.objects.select_related('user', 'tariff'),
        required=False, allow_null=True,
    )
    
    def create(self, validated_data):
        if 'request' in self.context:
            request = self.context['request']
            # обычный юзер всегда создаёт для себя, админ — для выбранного (или для себя, если не выбрал)
            if not request.user.is_superuser or 'user' not in validated_data:
                validated_data['user'] = request.user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'request' in self.context:
            # менять владельца может только админ
            if not self.context['request'].user.is_superuser:
                validated_data.pop('user', None)
        return super().update(instance, validated_data)

    class Meta:
        model = Payment
        fields = ['id', 'user', 'user_name', 'subscription', 'subscription_name',
                  'amount', 'status', 'created_at']
        read_only_fields = ['created_at']
        extra_kwargs = {'user': {'required': False}}
