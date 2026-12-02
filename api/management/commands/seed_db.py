from django.core.management.base import BaseCommand
from django.utils import timezone
from api.models import Role, User, Vehicle, Driver, Trip, MaintenanceLog, FuelLog, Expense, VehicleDocument
from decimal import Decimal

class Command(BaseCommand):
    help = 'Seeds database with default roles, admin user, and demo data matching Laravel seeders.'

    def handle(self, *args, **options):
        self.stdout.write('Clearing existing database tables...')
        
        # Clear tables
        VehicleDocument.objects.all_with_deleted().hard_delete()
        Expense.objects.all().delete()
        FuelLog.objects.all().delete()
        MaintenanceLog.objects.all_with_deleted().hard_delete()
        Trip.objects.all_with_deleted().hard_delete()
        Driver.objects.all_with_deleted().hard_delete()
        Vehicle.objects.all_with_deleted().hard_delete()
        User.objects.all().delete()
        Role.objects.all().delete()

        self.stdout.write('Seeding roles...')
        
        roles_data = [
            {
                'name': 'Super Admin',
                'slug': 'super-admin',
                'description': 'Full system access with all permissions',
                'permissions': ['*'],
            },
            {
                'name': 'Fleet Manager',
                'slug': 'fleet-manager',
                'description': 'Manages vehicles, drivers, maintenance, and reports',
                'permissions': [
                    'vehicles.*',
                    'drivers.*',
                    'maintenance.*',
                    'fuel-logs.*',
                    'expenses.*',
                    'documents.*',
                    'reports.*',
                    'dashboard.view',
                    'trips.view',
                    'users.index',
                    'users.view',
                ],
            },
            {
                'name': 'Dispatcher',
                'slug': 'dispatcher',
                'description': 'Creates and manages trip dispatches',
                'permissions': [
                    'trips.*',
                    'vehicles.view',
                    'vehicles.index',
                    'drivers.view',
                    'drivers.index',
                    'dashboard.view',
                ],
            },
            {
                'name': 'Driver',
                'slug': 'driver',
                'description': 'Views assigned trips and marks them complete',
                'permissions': [
                    'trips.view-own',
                    'trips.complete',
                ],
            },
            {
                'name': 'Accountant',
                'slug': 'accountant',
                'description': 'Manages fuel logs, expenses, and generates reports',
                'permissions': [
                    'fuel-logs.*',
                    'expenses.*',
                    'reports.*',
                    'dashboard.view',
                    'vehicles.view',
                    'vehicles.index',
                    'trips.view',
                    'trips.index',
                ],
            },
            {
                'name': 'Maintenance Supervisor',
                'slug': 'maintenance-supervisor',
                'description': 'Oversees vehicle servicing, repairs, and compliance documents',
                'permissions': [
                    'maintenance.*',
                    'documents.*',
                    'vehicles.view',
                    'vehicles.index',
                    'vehicles.update',
                    'dashboard.view',
                ],
            },
            {
                'name': 'Safety & Compliance Officer',
                'slug': 'safety-officer',
                'description': 'Monitors driver safety scores, license renewals, and fleet compliance',
                'permissions': [
                    'drivers.*',
                    'documents.*',
                    'vehicles.view',
                    'vehicles.index',
                    'trips.view',
                    'trips.index',
                    'dashboard.view',
                    'users.index',
                    'users.view',
                ],
            },
        ]

        roles = {}
        for rdata in roles_data:
            role = Role.objects.create(**rdata)
            roles[role.slug] = role

        self.stdout.write('Seeding users and operational staff...')
        
        # Super Admin
        User.objects.create_superuser(
            username='admin@transitops.com',
            email='admin@transitops.com',
            password='password',
            first_name='Super',
            last_name='Admin',
            role=roles['super-admin'],
            department='Executive Command',
            designation='Operations Director',
            phone='9810000001',
            monthly_salary=Decimal('145000.00'),
        )
        
        staff_accounts = [
            # Fleet Managers
            ('rahul@transitops.com', 'Rahul', 'Sharma', 'fleet-manager', 'Fleet Operations', 'Senior Fleet Manager (West)', '9820001001', '78000.00'),
            ('priya@transitops.com', 'Priya', 'Patel', 'fleet-manager', 'Fleet Operations', 'Regional Fleet Manager (Pune)', '9820001002', '72000.00'),
            ('arjun@transitops.com', 'Arjun', 'Nair', 'fleet-manager', 'Fleet Operations', 'Regional Fleet Manager (South)', '9820001003', '74000.00'),
            # Dispatchers
            ('amit@transitops.com', 'Amit', 'Singh', 'dispatcher', 'Dispatch & Routing', 'Lead Trip Dispatcher', '9820002001', '46000.00'),
            ('neha@transitops.com', 'Neha', 'Gupta', 'dispatcher', 'Dispatch & Routing', 'Night Shift Dispatcher', '9820002002', '42000.00'),
            ('rohit@transitops.com', 'Rohit', 'Kulkarni', 'dispatcher', 'Dispatch & Routing', 'Corridor Coordinator (North)', '9820002003', '44000.00'),
            # Accountants
            ('vikram@transitops.com', 'Vikram', 'Joshi', 'accountant', 'Finance & Billing', 'Senior Fleet Accountant', '9820003001', '58000.00'),
            ('meera@transitops.com', 'Meera', 'Iyer', 'accountant', 'Finance & Billing', 'Freight & Expense Analyst', '9820003002', '52000.00'),
            # Maintenance Supervisors
            ('sanjay@transitops.com', 'Sanjay', 'Chauhan', 'maintenance-supervisor', 'Workshop & Maintenance', 'Chief Fleet Mechanic', '9820004001', '48000.00'),
            ('kavita@transitops.com', 'Kavita', 'Deshmukh', 'maintenance-supervisor', 'Workshop & Maintenance', 'Preventive Maintenance Lead', '9820004002', '45000.00'),
            # Safety & Compliance Officers
            ('ankit@transitops.com', 'Ankit', 'Sharma', 'safety-officer', 'Safety & Compliance', 'Fleet Safety Auditor', '9820005001', '50000.00'),
            ('pooja@transitops.com', 'Pooja', 'Malhotra', 'safety-officer', 'Safety & Compliance', 'RTO & Compliance Officer', '9820005002', '47000.00'),
        ]

        for email, first_name, last_name, role_slug, dept, desig, phone, salary in staff_accounts:
            User.objects.create_user(
                username=email,
                email=email,
                password='password',
                first_name=first_name,
                last_name=last_name,
                role=roles[role_slug],
                department=dept,
                designation=desig,
                phone=phone,
                monthly_salary=Decimal(salary),
            )
        
        # Driver users
        driver_users = []
        driver_names = [
            'Ravi Kumar', 'Suresh Yadav', 'Manoj Tiwari', 'Deepak Verma',
            'Karan Mehta', 'Sandeep Nair', 'Ajay Reddy', 'Prakash Das',
            'Harish Patel', 'Vijay Singh', 'Ramesh Bhatt', 'Imran Khan',
            'Nitin Joshi', 'Ganesh More',
        ]
        for idx, name in enumerate(driver_names):
            first_name, last_name = name.split(' ', 1)
            email = f"{first_name.lower()}.{last_name.lower()}@transitops.com"
            user = User.objects.create_user(
                username=email,
                email=email,
                password='password',
                first_name=first_name,
                last_name=last_name,
                role=roles['driver'],
                department='Driver Fleet',
                designation='Commercial Fleet Driver',
                phone=f"98765432{10 + idx:02d}",
                monthly_salary=Decimal(26000 + (idx % 4) * 2500),
            )
            driver_users.append(user)

        self.stdout.write('Seeding vehicles...')
        
        vehicles_data = [
            {'registration_number': 'MH-01-AB-1234', 'name': 'Tata Ace Gold', 'model': 'Ace Gold Plus', 'type': 'Mini Truck', 'max_load_capacity_kg': 750, 'odometer_km': 45200, 'acquisition_cost': 650000, 'status': Vehicle.Status.AVAILABLE, 'region': 'Mumbai'},
            {'registration_number': 'MH-02-CD-5678', 'name': 'Ashok Leyland Dost', 'model': 'Dost Plus', 'type': 'LCV', 'max_load_capacity_kg': 1500, 'odometer_km': 78500, 'acquisition_cost': 850000, 'status': Vehicle.Status.AVAILABLE, 'region': 'Pune'},
            {'registration_number': 'DL-03-EF-9012', 'name': 'Mahindra Bolero Pickup', 'model': 'Bolero Maxi Truck', 'type': 'Pickup', 'max_load_capacity_kg': 1250, 'odometer_km': 62300, 'acquisition_cost': 780000, 'status': Vehicle.Status.ON_TRIP, 'region': 'Delhi'},
            {'registration_number': 'KA-04-GH-3456', 'name': 'Eicher Pro 2049', 'model': 'Pro 2049', 'type': 'Medium Truck', 'max_load_capacity_kg': 5000, 'odometer_km': 120000, 'acquisition_cost': 1500000, 'status': Vehicle.Status.AVAILABLE, 'region': 'Bangalore'},
            {'registration_number': 'TN-05-IJ-7890', 'name': 'BharatBenz 1217C', 'model': '1217C', 'type': 'Heavy Truck', 'max_load_capacity_kg': 12000, 'odometer_km': 185000, 'acquisition_cost': 2200000, 'status': Vehicle.Status.IN_SHOP, 'region': 'Chennai'},
            {'registration_number': 'GJ-06-KL-2345', 'name': 'Tata 407 Gold', 'model': '407 Gold SFC', 'type': 'Medium Truck', 'max_load_capacity_kg': 3500, 'odometer_km': 95600, 'acquisition_cost': 1100000, 'status': Vehicle.Status.AVAILABLE, 'region': 'Ahmedabad'},
            {'registration_number': 'RJ-07-MN-6789', 'name': 'Mahindra Furio 7', 'model': 'Furio 7 16', 'type': 'ICV', 'max_load_capacity_kg': 7000, 'odometer_km': 54000, 'acquisition_cost': 1800000, 'status': Vehicle.Status.AVAILABLE, 'region': 'Jaipur'},
            {'registration_number': 'UP-08-OP-0123', 'name': 'Ashok Leyland Boss', 'model': 'Boss 1616', 'type': 'Heavy Truck', 'max_load_capacity_kg': 16000, 'odometer_km': 210000, 'acquisition_cost': 2500000, 'status': Vehicle.Status.ON_TRIP, 'region': 'Lucknow'},
            {'registration_number': 'WB-09-QR-4567', 'name': 'Tata Ultra T.16', 'model': 'Ultra T.16 S', 'type': 'ICV', 'max_load_capacity_kg': 8500, 'odometer_km': 72000, 'acquisition_cost': 1600000, 'status': Vehicle.Status.AVAILABLE, 'region': 'Kolkata'},
            {'registration_number': 'MP-10-ST-8901', 'name': 'Eicher Pro 3015', 'model': 'Pro 3015', 'type': 'Heavy Truck', 'max_load_capacity_kg': 15000, 'odometer_km': 145000, 'acquisition_cost': 2100000, 'status': Vehicle.Status.RETIRED, 'region': 'Bhopal'},
        ]

        vehicles = []
        for vdata in vehicles_data:
            vehicle = Vehicle.objects.create(**vdata)
            vehicles.append(vehicle)

        self.stdout.write('Seeding drivers...')
        
        now = timezone.now()
        drivers_data = [
            {'name': 'Ravi Kumar', 'license_number': 'DL-2020-0012345', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=240)).date(), 'contact_number': '9876543210', 'safety_score': 95.5, 'daily_salary': Decimal('1100.00'), 'per_km_rate': Decimal('2.80'), 'daily_expense_allowance': Decimal('500.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[0]},
            {'name': 'Suresh Yadav', 'license_number': 'UP-2019-0098765', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=28)).date(), 'contact_number': '9876543211', 'safety_score': 88.0, 'daily_salary': Decimal('1050.00'), 'per_km_rate': Decimal('2.60'), 'daily_expense_allowance': Decimal('480.00'), 'status': Driver.Status.ON_TRIP, 'user': driver_users[1]},
            {'name': 'Manoj Tiwari', 'license_number': 'MH-2021-0056789', 'license_category': 'LMV', 'license_expiry_date': (now + timezone.timedelta(days=420)).date(), 'contact_number': '9876543212', 'safety_score': 92.0, 'daily_salary': Decimal('850.00'), 'per_km_rate': Decimal('2.10'), 'daily_expense_allowance': Decimal('400.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[2]},
            {'name': 'Deepak Verma', 'license_number': 'DL-2018-0034567', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=6)).date(), 'contact_number': '9876543213', 'safety_score': 78.5, 'daily_salary': Decimal('950.00'), 'per_km_rate': Decimal('2.40'), 'daily_expense_allowance': Decimal('450.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[3]},
            {'name': 'Karan Mehta', 'license_number': 'GJ-2022-0023456', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=600)).date(), 'contact_number': '9876543214', 'safety_score': 97.0, 'daily_salary': Decimal('1250.00'), 'per_km_rate': Decimal('3.20'), 'daily_expense_allowance': Decimal('550.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[4]},
            {'name': 'Sandeep Nair', 'license_number': 'KA-2020-0045678', 'license_category': 'LMV', 'license_expiry_date': (now + timezone.timedelta(days=14)).date(), 'contact_number': '9876543215', 'safety_score': 85.0, 'daily_salary': Decimal('820.00'), 'per_km_rate': Decimal('2.00'), 'daily_expense_allowance': Decimal('380.00'), 'status': Driver.Status.OFF_DUTY, 'user': driver_users[5]},
            {'name': 'Ajay Reddy', 'license_number': 'TN-2019-0067890', 'license_category': 'HMV', 'license_expiry_date': (now - timezone.timedelta(days=10)).date(), 'contact_number': '9876543216', 'safety_score': 60.0, 'daily_salary': Decimal('900.00'), 'per_km_rate': Decimal('2.20'), 'daily_expense_allowance': Decimal('420.00'), 'status': Driver.Status.SUSPENDED, 'user': driver_users[6]},
            {'name': 'Prakash Das', 'license_number': 'WB-2021-0078901', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=180)).date(), 'contact_number': '9876543217', 'safety_score': 90.0, 'daily_salary': Decimal('1150.00'), 'per_km_rate': Decimal('2.90'), 'daily_expense_allowance': Decimal('520.00'), 'status': Driver.Status.ON_TRIP, 'user': driver_users[7]},
            {'name': 'Harish Patel', 'license_number': 'GJ-2021-0089123', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=365)).date(), 'contact_number': '9876543218', 'safety_score': 94.0, 'daily_salary': Decimal('1150.00'), 'per_km_rate': Decimal('3.00'), 'daily_expense_allowance': Decimal('500.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[8]},
            {'name': 'Vijay Singh', 'license_number': 'RJ-2022-0091234', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=510)).date(), 'contact_number': '9876543219', 'safety_score': 96.5, 'daily_salary': Decimal('1300.00'), 'per_km_rate': Decimal('3.40'), 'daily_expense_allowance': Decimal('600.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[9]},
            {'name': 'Ramesh Bhatt', 'license_number': 'MH-2020-0032145', 'license_category': 'LMV', 'license_expiry_date': (now + timezone.timedelta(days=290)).date(), 'contact_number': '9876543220', 'safety_score': 91.0, 'daily_salary': Decimal('800.00'), 'per_km_rate': Decimal('1.95'), 'daily_expense_allowance': Decimal('380.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[10]},
            {'name': 'Imran Khan', 'license_number': 'MP-2021-0043256', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=480)).date(), 'contact_number': '9876543221', 'safety_score': 93.5, 'daily_salary': Decimal('1200.00'), 'per_km_rate': Decimal('3.10'), 'daily_expense_allowance': Decimal('520.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[11]},
            {'name': 'Nitin Joshi', 'license_number': 'KA-2022-0054367', 'license_category': 'LMV', 'license_expiry_date': (now + timezone.timedelta(days=340)).date(), 'contact_number': '9876543222', 'safety_score': 89.5, 'daily_salary': Decimal('860.00'), 'per_km_rate': Decimal('2.15'), 'daily_expense_allowance': Decimal('400.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[12]},
            {'name': 'Ganesh More', 'license_number': 'MH-2023-0065478', 'license_category': 'HMV', 'license_expiry_date': (now + timezone.timedelta(days=720)).date(), 'contact_number': '9876543223', 'safety_score': 95.0, 'daily_salary': Decimal('1220.00'), 'per_km_rate': Decimal('3.15'), 'daily_expense_allowance': Decimal('540.00'), 'status': Driver.Status.AVAILABLE, 'user': driver_users[13]},
        ]

        drivers = []
        for ddata in drivers_data:
            driver = Driver.objects.create(**ddata)
            drivers.append(driver)

        self.stdout.write('Seeding trips...')
        
        trips = [
            # Active dispatches
            Trip.objects.create(source='Delhi', destination='Jaipur', vehicle=vehicles[2], driver=drivers[1], cargo_weight_kg=800, planned_distance_km=280, revenue=15000, status=Trip.Status.DISPATCHED, dispatched_at=now - timezone.timedelta(hours=6)),
            Trip.objects.create(source='Lucknow', destination='Varanasi', vehicle=vehicles[7], driver=drivers[7], cargo_weight_kg=12000, planned_distance_km=320, revenue=35000, status=Trip.Status.DISPATCHED, dispatched_at=now - timezone.timedelta(hours=10)),
            
            # Completed trips
            Trip.objects.create(source='Mumbai', destination='Pune', vehicle=vehicles[0], driver=drivers[0], cargo_weight_kg=500, planned_distance_km=150, actual_distance_km=155, fuel_consumed_liters=18, revenue=8000, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=3), completed_at=now - timezone.timedelta(days=3, hours=-5)),
            Trip.objects.create(source='Pune', destination='Nashik', vehicle=vehicles[1], driver=drivers[2], cargo_weight_kg=1200, planned_distance_km=210, actual_distance_km=215, fuel_consumed_liters=28, revenue=12000, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=5), completed_at=now - timezone.timedelta(days=5, hours=-7)),
            Trip.objects.create(source='Bangalore', destination='Mysore', vehicle=vehicles[3], driver=drivers[4], cargo_weight_kg=3500, planned_distance_km=150, actual_distance_km=148, fuel_consumed_liters=22, revenue=18000, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=7), completed_at=now - timezone.timedelta(days=7, hours=-4)),
            Trip.objects.create(source='Ahmedabad', destination='Vadodara', vehicle=vehicles[5], driver=drivers[0], cargo_weight_kg=2800, planned_distance_km=110, actual_distance_km=112, fuel_consumed_liters=16, revenue=9500, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=10), completed_at=now - timezone.timedelta(days=10, hours=-3)),
            Trip.objects.create(source='Jaipur', destination='Udaipur', vehicle=vehicles[6], driver=drivers[2], cargo_weight_kg=5000, planned_distance_km=400, actual_distance_km=410, fuel_consumed_liters=55, revenue=28000, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=12), completed_at=now - timezone.timedelta(days=11)),
            Trip.objects.create(source='Kolkata', destination='Siliguri', vehicle=vehicles[8], driver=drivers[4], cargo_weight_kg=7000, planned_distance_km=580, actual_distance_km=590, fuel_consumed_liters=75, revenue=42000, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=15), completed_at=now - timezone.timedelta(days=14)),
            Trip.objects.create(source='Chennai', destination='Coimbatore', vehicle=vehicles[4], driver=drivers[7], cargo_weight_kg=10000, planned_distance_km=510, actual_distance_km=505, fuel_consumed_liters=68, revenue=38000, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=20), completed_at=now - timezone.timedelta(days=19)),
            Trip.objects.create(source='Mumbai', destination='Goa', vehicle=vehicles[0], driver=drivers[0], cargo_weight_kg=600, planned_distance_km=590, actual_distance_km=600, fuel_consumed_liters=70, revenue=25000, status=Trip.Status.COMPLETED, dispatched_at=now - timezone.timedelta(days=25), completed_at=now - timezone.timedelta(days=24)),
            
            # Draft
            Trip.objects.create(source='Delhi', destination='Agra', vehicle=vehicles[3], driver=drivers[0], cargo_weight_kg=4000, planned_distance_km=230, revenue=16000, status=Trip.Status.DRAFT),
            Trip.objects.create(source='Mumbai', destination='Surat', vehicle=vehicles[5], driver=drivers[4], cargo_weight_kg=3000, planned_distance_km=300, revenue=20000, status=Trip.Status.DRAFT),
            
            # Cancelled
            Trip.objects.create(source='Pune', destination='Hyderabad', vehicle=vehicles[1], driver=drivers[2], cargo_weight_kg=1000, planned_distance_km=560, revenue=30000, status=Trip.Status.CANCELLED, cancelled_at=now - timezone.timedelta(days=2)),
            Trip.objects.create(source='Bangalore', destination='Goa', vehicle=vehicles[8], driver=drivers[5], cargo_weight_kg=6000, planned_distance_km=560, revenue=32000, status=Trip.Status.CANCELLED, cancelled_at=now - timezone.timedelta(days=8)),
        ]

        self.stdout.write('Seeding maintenance logs...')
        
        MaintenanceLog.objects.create(vehicle=vehicles[4], description='Engine overhaul - piston rings replacement', cost=45000, start_date=(now - timezone.timedelta(days=3)).date(), status=MaintenanceLog.Status.OPEN, notes='Expected completion in 5 days')
        MaintenanceLog.objects.create(vehicle=vehicles[0], description='Regular service - oil change, filter replacement', cost=5500, start_date=(now - timezone.timedelta(days=15)).date(), end_date=(now - timezone.timedelta(days=14)).date(), status=MaintenanceLog.Status.CLOSED, notes='Routine 10k km service')
        MaintenanceLog.objects.create(vehicle=vehicles[3], description='Brake pad replacement and wheel alignment', cost=12000, start_date=(now - timezone.timedelta(days=20)).date(), end_date=(now - timezone.timedelta(days=19)).date(), status=MaintenanceLog.Status.CLOSED)
        MaintenanceLog.objects.create(vehicle=vehicles[7], description='Transmission fluid change', cost=8000, start_date=(now - timezone.timedelta(days=30)).date(), end_date=(now - timezone.timedelta(days=29)).date(), status=MaintenanceLog.Status.CLOSED)

        self.stdout.write('Seeding fuel logs...')
        
        FuelLog.objects.create(vehicle=vehicles[0], trip=trips[2], liters=18, cost_per_liter=Decimal('105.50'), total_cost=Decimal('1899.00'), date=(now - timezone.timedelta(days=3)).date(), odometer_km=45200)
        FuelLog.objects.create(vehicle=vehicles[1], trip=trips[3], liters=28, cost_per_liter=Decimal('104.80'), total_cost=Decimal('2934.40'), date=(now - timezone.timedelta(days=5)).date(), odometer_km=78500)
        FuelLog.objects.create(vehicle=vehicles[3], trip=trips[4], liters=22, cost_per_liter=Decimal('106.20'), total_cost=Decimal('2336.40'), date=(now - timezone.timedelta(days=7)).date(), odometer_km=120000)
        FuelLog.objects.create(vehicle=vehicles[5], trip=trips[5], liters=16, cost_per_liter=Decimal('105.00'), total_cost=Decimal('1680.00'), date=(now - timezone.timedelta(days=10)).date(), odometer_km=95600)
        FuelLog.objects.create(vehicle=vehicles[6], trip=trips[6], liters=55, cost_per_liter=Decimal('104.50'), total_cost=Decimal('5747.50'), date=(now - timezone.timedelta(days=12)).date(), odometer_km=54000)
        FuelLog.objects.create(vehicle=vehicles[8], trip=trips[7], liters=75, cost_per_liter=Decimal('106.00'), total_cost=Decimal('7950.00'), date=(now - timezone.timedelta(days=15)).date(), odometer_km=72000)

        self.stdout.write('Seeding expenses...')
        
        Expense.objects.create(vehicle=vehicles[0], trip=trips[2], type=Expense.Type.TOLLS, amount=350, date=(now - timezone.timedelta(days=3)).date(), description='Mumbai-Pune Expressway toll')
        Expense.objects.create(vehicle=vehicles[3], trip=trips[4], type=Expense.Type.TOLLS, amount=280, date=(now - timezone.timedelta(days=7)).date(), description='Bangalore-Mysore highway toll')
        Expense.objects.create(vehicle=vehicles[6], trip=trips[6], type=Expense.Type.TOLLS, amount=850, date=(now - timezone.timedelta(days=12)).date(), description='NH-48 multiple toll plazas')
        Expense.objects.create(vehicle=vehicles[4], type=Expense.Type.REPAIRS, amount=45000, date=(now - timezone.timedelta(days=3)).date(), description='Engine overhaul parts cost')
        Expense.objects.create(vehicle=vehicles[0], type=Expense.Type.FINES, amount=2000, date=(now - timezone.timedelta(days=18)).date(), description='Overloading fine - Pune checkpoint')

        self.stdout.write('Seeding vehicle documents...')
        
        VehicleDocument.objects.create(vehicle=vehicles[0], document_type='Insurance', file_path='vehicle_documents/insurance_mh01ab1234.pdf', issue_date=(now - timezone.timedelta(days=180)).date(), expiry_date=(now + timezone.timedelta(days=180)).date())
        VehicleDocument.objects.create(vehicle=vehicles[0], document_type='Registration', file_path='vehicle_documents/rc_mh01ab1234.pdf', issue_date=(now - timezone.timedelta(days=730)).date(), expiry_date=(now + timezone.timedelta(days=4745)).date())
        VehicleDocument.objects.create(vehicle=vehicles[1], document_type='Insurance', file_path='vehicle_documents/insurance_mh02cd5678.pdf', issue_date=(now - timezone.timedelta(days=270)).date(), expiry_date=(now + timezone.timedelta(days=20)).date())
        VehicleDocument.objects.create(vehicle=vehicles[3], document_type='Fitness Certificate', file_path='vehicle_documents/fitness_ka04gh3456.pdf', issue_date=(now - timezone.timedelta(days=300)).date(), expiry_date=(now + timezone.timedelta(days=60)).date())
        VehicleDocument.objects.create(vehicle=vehicles[4], document_type='Insurance', file_path='vehicle_documents/insurance_tn05ij7890.pdf', issue_date=(now - timezone.timedelta(days=330)).date(), expiry_date=(now - timezone.timedelta(days=5)).date())

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with demo data.'))
