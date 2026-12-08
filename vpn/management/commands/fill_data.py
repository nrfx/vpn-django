from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from transliterate import translit

from faker import Faker
from datetime import timezone
import random
import re
from tqdm import tqdm

from vpn.models import Tariff, Server, Subscription, Payment


class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker('ru_RU')

        password = make_password("123")
        users = []
        for _ in tqdm(list(range(1000))):
            fio = fake.name()
            fio_translited = translit(fio, 'ru', reversed=True).lower()
            fio_translited = re.sub("['-]", "", fio_translited)
            fio_translited = fio_translited.replace(" ", "_")


            username = f"client_{fio_translited}"
            email_username= f"{fio_translited}"

            splitted_name = fio.split(" ")
            if len(splitted_name) != 3:
                continue
            first_name, last_name, _ = fio.split(" ")

            if User.objects.filter(username=username).exists():
                continue

            user = User.objects.create(
                username=username,
                email=f"{email_username}@yandex.ru",
                first_name=first_name,
                last_name=last_name,
                password=password,
                
            )

            user.profile.balance = random.randint(0, 5000)
            user.profile.save()
            users.append(user)

        tariffs = list(Tariff.objects.all())

        subscriptions = []
        for _ in tqdm(list(range(1000))):
            subscriptions.append(Subscription.objects.create(
                user=random.choice(users),
                tariff=random.choice(tariffs),
                expires_at=fake.date_time_between(start_date='-30d', end_date='+1y', tzinfo=timezone.utc),
                is_active=random.choice([True, False]),
            ))

        for _ in tqdm(list(range(1000))):
            subscription = random.choice(subscriptions)
            Payment.objects.create(
                user=subscription.user,
                subscription=subscription,
                amount=subscription.tariff.price,
                status=random.choice(['pending', 'success', 'failed']),
            )