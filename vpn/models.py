import pyotp
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Tariff(models.Model):
    name = models.CharField('Название', max_length=100)
    duration_days = models.PositiveIntegerField('Срок действия (дни)')
    price = models.DecimalField('Цена', max_digits=8, decimal_places=2)
    device_limit = models.PositiveSmallIntegerField('Лимит устройств', default=1)
    picture = models.ImageField("Изображение", null=True, blank=True, upload_to="tariffs")
    servers = models.ManyToManyField("Server", blank=True, related_name='tariffs', verbose_name='Серверы')

    class Meta:
        verbose_name = 'Тариф'
        verbose_name_plural = 'Тарифы'

    def __str__(self):
        return self.name

class Subscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    tariff = models.ForeignKey(Tariff, on_delete=models.CASCADE, verbose_name='Тариф')
    started_at = models.DateTimeField('Начало', auto_now_add=True)
    expires_at = models.DateTimeField('Истекает')
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'

    def __str__(self):
        return f'{self.user.username} — {self.tariff.name}'

class Server(models.Model):
    class Protocol(models.TextChoices):
        TROJAN = 'trojan', 'Trojan'
        HYSTERIA2 = 'hysteria2', 'hysteria2'
        VLESS = 'vless', 'VLESS'

    name = models.CharField('Название', max_length=100)
    country = models.CharField('Страна', max_length=100)
    city = models.CharField('Город', max_length=100)
    ip_address = models.GenericIPAddressField('IP-адрес')
    picture = models.ImageField("Изображение", null=True, blank=True, upload_to="servers")
    protocol = models.CharField(
        'Протокол',
        max_length=20,
        choices=Protocol.choices,
        default=Protocol.VLESS,
    )
    is_active = models.BooleanField('Работает', default=True)
    created_at = models.DateTimeField('Добавлен', auto_now_add=True)

    class Meta:
        verbose_name = 'Сервер'
        verbose_name_plural = 'Серверы'

    def __str__(self):
        return f'{self.name} ({self.country}, {self.city})'

class ServerPhoto(models.Model):
    server = models.ForeignKey(Server, on_delete=models.CASCADE, related_name='photos', verbose_name='Сервер')
    picture = models.ImageField('Фото', upload_to='server_photos')

    class Meta:
        verbose_name = 'Фото сервера'
        verbose_name_plural = 'Фото серверов'

class Profile(models.Model):
    class Role(models.IntegerChoices):
        USER = 0, 'Пользователь'
        ADMIN = 1, 'Администратор'
        
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    balance = models.DecimalField('Баланс', max_digits=8, decimal_places=2, default=0)
    role = models.IntegerField('Роль', choices=Role.choices, default=Role.USER)
    picture = models.ImageField("Изображение", null=True, blank=True, upload_to="profile")
    otp_key = models.CharField("Ключ 2FA", max_length=32, default=pyotp.random_base32)

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'

    def __str__(self):
        return self.user.username


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'В обработке'
        SUCCESS = 'success', 'Успешно'
        FAILED = 'failed', 'Ошибка'
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    subscription = models.ForeignKey(Subscription, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Подписка')
    amount = models.DecimalField('Сумма', max_digits=8, decimal_places=2)
    status = models.CharField(
        'Статус',
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )
    created_at = models.DateTimeField('Дата', auto_now_add=True)

    class Meta:
        verbose_name = 'Платёж'
        verbose_name_plural = 'Платежи'

    def __str__(self):
        return f'{self.user.username} — {self.amount}'
