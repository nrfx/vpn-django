from django.test import TestCase
from rest_framework.test import APIClient
from model_bakery import baker

from vpn.models import Tariff, Subscription, Server, Profile, Payment
EXPIRES = "2030-01-01T00:00:00Z"

class TariffViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        tariff = baker.make("vpn.Tariff")
        r = self.client.get('/api/tariffs/')
        data = r.json()
        assert len(data) == 1
        assert data[0]['id'] == tariff.id
        assert data[0]['name'] == tariff.name

    def test_create_tariff(self):
        r = self.client.post('/api/tariffs/', {
            "name": "Базовый", "duration_days": 30,
            "price": "199.00", "device_limit": 3,
        })
        assert r.status_code == 201
        new = Tariff.objects.get(id=r.json()['id'])
        assert new.name == "Базовый"
        assert Tariff.objects.count() == 1

    def test_delete_tariff(self):
        tariffs = baker.make("vpn.Tariff", 10)
        self.client.delete(f'/api/tariffs/{tariffs[3].id}/')
        data = self.client.get('/api/tariffs/').json()
        assert len(data) == 9
        assert tariffs[3].id not in [i['id'] for i in data]

    def test_update_tariff(self):
        tariff = baker.make("vpn.Tariff")
        r = self.client.patch(f'/api/tariffs/{tariff.id}/', {"name": "Новое имя"})
        assert r.status_code == 200
        tariff.refresh_from_db()
        assert tariff.name == "Новое имя"

    def test_retrieve(self):
        tariff = baker.make("vpn.Tariff")
        r = self.client.get(f'/api/tariffs/{tariff.id}/')
        assert r.status_code == 200
        assert r.json()['name'] == tariff.name

class SubscriptionViewSetTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.default_format = 'json'

    def test_list(self):
        sub = baker.make("vpn.Subscription")
        data = self.client.get('/api/subscriptions/').json()
        assert len(data) == 1
        assert data[0]['id'] == sub.id
        assert data[0]['user'] == sub.user.id
        assert data[0]['tariff'] == sub.tariff.id
        assert data[0]['is_active'] == sub.is_active

    def test_retrieve(self):
        sub = baker.make("vpn.Subscription")
        r = self.client.get(f'/api/subscriptions/{sub.id}/')
        assert r.status_code == 200
        assert r.json()['id'] == sub.id
        assert r.json()['tariff'] == sub.tariff.id

    def test_create(self):
        user = baker.make("auth.User")
        tariff = baker.make("vpn.Tariff")
        r = self.client.post('/api/subscriptions/', {
            "user": user.id, "tariff": tariff.id, "expires_at": EXPIRES,
        })
        assert r.status_code == 201
        assert Subscription.objects.count() == 1
        new = Subscription.objects.get(id=r.json()['id'])
        assert new.user == user
        assert new.tariff == tariff
        assert new.is_active is True

    def test_update(self):
        sub = baker.make("vpn.Subscription", is_active=True)
        r = self.client.patch(f'/api/subscriptions/{sub.id}/', {"is_active": False})
        assert r.status_code == 200
        sub.refresh_from_db()
        assert sub.is_active is False

    def test_delete(self):
        subs = baker.make("vpn.Subscription", _quantity=10)
        r = self.client.delete(f'/api/subscriptions/{subs[3].id}/')
        assert r.status_code == 204
        data = self.client.get('/api/subscriptions/').json()
        assert len(data) == 9
        assert subs[3].id not in [i['id'] for i in data]


class ServerViewSetTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_list(self):
        server = baker.make("vpn.Server")
        data = self.client.get('/api/servers/').json()
        assert len(data) == 1
        assert data[0]['id'] == server.id
        assert data[0]['name'] == server.name
        assert data[0]['country'] == server.country
        assert data[0]['city'] == server.city
        assert data[0]['ip_address'] == server.ip_address

    def test_retrieve(self):
        server = baker.make("vpn.Server")
        r = self.client.get(f'/api/servers/{server.id}/')
        assert r.status_code == 200
        assert r.json()['name'] == server.name
        assert r.json()['protocol'] == server.protocol

    def test_create(self):
        r = self.client.post('/api/servers/', {
            "name": "Frankfurt-1", "country": "Германия", "city": "Франкфурт",
            "ip_address": "10.0.0.1", "protocol": "vless",
        }, format='json')
        assert r.status_code == 201
        assert Server.objects.count() == 1
        new = Server.objects.get(id=r.json()['id'])
        assert new.name == "Frankfurt-1"
        assert new.country == "Германия"
        assert new.city == "Франкфурт"
        assert new.ip_address == "10.0.0.1"
        assert new.protocol == "vless"
        assert new.is_active is True

    def test_update(self):
        server = baker.make("vpn.Server", protocol="vless")
        r = self.client.patch(f'/api/servers/{server.id}/', {"protocol": "trojan"})
        assert r.status_code == 200
        server.refresh_from_db()
        assert server.protocol == "trojan"

    def test_delete(self):
        servers = baker.make("vpn.Server", _quantity=10)
        r = self.client.delete(f'/api/servers/{servers[3].id}/')
        assert r.status_code == 204
        data = self.client.get('/api/servers/').json()
        assert len(data) == 9
        assert servers[3].id not in [i['id'] for i in data]


class ProfileViewSetTests(TestCase):
    # профиль создаёт сигнал при создании User, поэтому делаем юзера и берём user.profile
    def setUp(self):
        self.client = APIClient()

    def test_list(self):
        user = baker.make("auth.User")
        profile = user.profile
        profile.refresh_from_db()  # чтобы balance был 0.00, а не 0
        data = self.client.get('/api/profile/').json()
        assert len(data) == 1
        assert data[0]['id'] == profile.id
        assert data[0]['user'] == user.id
        assert data[0]['username'] == user.username
        assert data[0]['balance'] == str(profile.balance)

    def test_retrieve(self):
        user = baker.make("auth.User")
        r = self.client.get(f'/api/profile/{user.profile.id}/')
        assert r.status_code == 200
        assert r.json()['user'] == user.id
        assert r.json()['username'] == user.username

    def test_create(self):
        r = self.client.post('/api/profile/', {
            "username": "ivan", "password": "pass123", "balance": "150.50", "role": 0,
        }, format='json')
        assert r.status_code == 201
        assert Profile.objects.count() == 1
        new = Profile.objects.get(id=r.json()['id'])
        assert new.user.username == "ivan"
        assert new.user.check_password("pass123")
        assert str(new.balance) == "150.50"

    def test_update(self):
        user = baker.make("auth.User")
        r = self.client.patch(f'/api/profile/{user.profile.id}/', {"balance": "300.00"})
        assert r.status_code == 200
        user.profile.refresh_from_db()
        assert str(user.profile.balance) == "300.00"

    def test_delete(self):
        users = baker.make("auth.User", _quantity=10)
        r = self.client.delete(f'/api/profile/{users[3].profile.id}/')
        assert r.status_code == 204
        data = self.client.get('/api/profile/').json()
        assert len(data) == 9
        assert users[3].profile.id not in [i['id'] for i in data]


class PaymentViewSetTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_list(self):
        payment = baker.make("vpn.Payment")
        data = self.client.get('/api/payments/').json()
        assert len(data) == 1
        assert data[0]['id'] == payment.id
        assert data[0]['user'] == payment.user.id
        assert data[0]['amount'] == str(payment.amount)
        assert data[0]['status'] == payment.status

    def test_retrieve(self):
        payment = baker.make("vpn.Payment")
        r = self.client.get(f'/api/payments/{payment.id}/')
        assert r.status_code == 200
        assert r.json()['id'] == payment.id

    def test_create(self):
        user = baker.make("auth.User")
        r = self.client.post('/api/payments/', {
            "user": user.id, "amount": "199.00", "status": "success",
        })
        assert r.status_code == 201
        assert Payment.objects.count() == 1
        new = Payment.objects.get(id=r.json()['id'])
        assert new.user == user
        assert str(new.amount) == "199.00"
        assert new.status == "success"
        assert new.subscription is None

    def test_update(self):
        payment = baker.make("vpn.Payment", status="pending")
        r = self.client.patch(f'/api/payments/{payment.id}/', {"status": "failed"})
        assert r.status_code == 200
        payment.refresh_from_db()
        assert payment.status == "failed"

    def test_delete(self):
        payments = baker.make("vpn.Payment", _quantity=10)
        r = self.client.delete(f'/api/payments/{payments[3].id}/')
        assert r.status_code == 204
        data = self.client.get('/api/payments/').json()
        assert len(data) == 9
        assert payments[3].id not in [i['id'] for i in data]