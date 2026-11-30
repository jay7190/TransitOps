from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Role, User, Vehicle, Driver
from decimal import Decimal

class ModelTestCase(TestCase):
    def setUp(self):
        self.role = Role.objects.create(
            name='Test Admin',
            slug='test-admin',
            permissions=['*'],
            description='Test role description'
        )
        self.user = User.objects.create_user(
            username='test@transitops.com',
            email='test@transitops.com',
            password='password',
            first_name='Test',
            last_name='User',
            role=self.role
        )
        self.vehicle = Vehicle.objects.create(
            registration_number='MH-01-XX-9999',
            name='Test Tata Ace',
            model='Ace Gold',
            type='Mini Truck',
            max_load_capacity_kg=750,
            odometer_km=1000,
            acquisition_cost=500000,
            status=Vehicle.Status.AVAILABLE,
            region='Mumbai'
        )

    def test_model_creation(self):
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Vehicle.objects.count(), 1)
        self.assertEqual(self.user.name, 'Test User')
        self.assertEqual(str(self.vehicle), 'Test Tata Ace (MH-01-XX-9999)')

class APITestCaseSuite(APITestCase):
    def setUp(self):
        self.role = Role.objects.create(
            name='Test Admin',
            slug='test-admin',
            permissions=['*'],
            description='Test role'
        )
        self.user = User.objects.create_user(
            username='admin@transitops.com',
            email='admin@transitops.com',
            password='password',
            first_name='Super',
            last_name='Admin',
            role=self.role
        )

    def test_login_success(self):
        url = '/api/login'
        data = {
            'email': 'admin@transitops.com',
            'password': 'password'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['user']['email'], 'admin@transitops.com')

    def test_login_failure(self):
        url = '/api/login'
        data = {
            'email': 'admin@transitops.com',
            'password': 'wrongpassword'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_422_UNPROCESSABLE_ENTITY)
        self.assertNotIn('token', response.data)
