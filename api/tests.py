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

    def test_ai_trip_estimator_and_cities(self):
        vehicle = Vehicle.objects.create(
            registration_number='MH-01-AI-1001',
            name='Tata Ultra T.16',
            model='Ultra T.16 S',
            type='ICV',
            max_load_capacity_kg=8500,
            odometer_km=72000,
            acquisition_cost=1600000,
            status=Vehicle.Status.AVAILABLE,
            region='Mumbai',
        )
        driver = Driver.objects.create(
            name='Harish Patel',
            license_number='GJ-2021-0089123',
            license_category='HMV',
            license_expiry_date='2030-01-01',
            contact_number='9876543218',
            safety_score=94.0,
            daily_salary=Decimal('1150.00'),
            per_km_rate=Decimal('3.00'),
            daily_expense_allowance=Decimal('500.00'),
            status=Driver.Status.AVAILABLE,
            user=self.user,
        )

        self.client.force_authenticate(user=self.user)

        drivers_res = self.client.get('/api/drivers')
        self.assertEqual(drivers_res.status_code, status.HTTP_200_OK)
        users_res = self.client.get('/api/users')
        self.assertEqual(users_res.status_code, status.HTTP_200_OK)

        cities_res = self.client.get('/api/ai/cities')
        self.assertEqual(cities_res.status_code, status.HTTP_200_OK)
        self.assertIn('Mumbai', cities_res.data['cities'])

        res = self.client.post('/api/ai/estimate-trip', {
            'vehicle_id': vehicle.id,
            'driver_id': driver.id,
            'source': 'Mumbai',
            'destination': 'Delhi',
            'cargo_weight_kg': 7000,
        }, format='json')

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        est = res.data['data']
        self.assertEqual(est['route']['distance_km'], 1420.0)
        self.assertGreater(est['fuel']['fuel_cost'], 0)
        self.assertGreater(est['deductions']['driver_salary'], 0)
        self.assertGreater(est['deductions']['driver_expenses'], 0)
        self.assertGreater(est['deductions']['maintenance_cost'], 0)
        expected_net = round(est['financials']['estimated_revenue'] - est['financials']['total_cost'], 2)
        self.assertEqual(est['financials']['net_profit'], expected_net)
