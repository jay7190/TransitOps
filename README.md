# 🚛 TransitOps - Smart Transport Operations Platform

> **Odoo Hackathon 2026 Submission**  
> An end-to-end, real-time fleet operations management system built with Laravel 12, Vue 3, Pinia, Tailwind CSS, and Chart.js.

---

## 🌟 Key Features & Modules

- **📊 Dynamic Dashboard Engine**: Real-time KPI aggregation (Active/Available/Maintenance vehicles, Active/Pending trips, Drivers on duty, Fleet Utilization %), interactive filterable charts via Chart.js, and **City/Region Filtering** that dynamically updates all fleet metrics, trips, drivers, and financial ledgers per city.
- **📄 Executive PDF Reports**: Single-click Executive PDF Report generation formatted with company branding, active filter metadata, KPI summaries, fleet status breakdown, and detailed financial operational ledgers.
- **🚚 Vehicle Registry**: Complete master vehicle list CRUD, unique registration validation, lifecycle status tracking (*Available*, *On Trip*, *In Shop*, *Retired*), odometer & cost tracking.
- **👨‍✈️ Driver Management**: Driver profile CRUD, license category & expiry validation, safety score calculations, driver status enum (*Available*, *On Trip*, *Off Duty*, *Suspended*), user account linking.
- **📦 Trip Orchestrator**: Automated lifecycle state management (*Draft* ➔ *Dispatched* ➔ *Completed* / *Cancelled*), dispatch validation (payload capacity, license compliance, availability), automated odometer & fuel capture upon completion.
- **🔧 Maintenance Workflow**: Service & repair logging, automatic vehicle status flipping to *In Shop* (removing from dispatch pool), history timelines, and auto-restoration to *Available* upon resolution.
- **⛽ Fuel & Expense Ledger**: Detailed fuel logs (liters, cost, date, odometer) linked to vehicles & trips, expense categories (tolls, repairs, permits), operational cost rollups per vehicle.
- **📈 Analytics & Reporting**: Fuel Efficiency (km/L), Fleet Utilization %, Operational Cost Breakdown, Vehicle ROI calculations, date-range filtering, and exportable reports.
- **🔔 Notification Service**: Scheduled reminders for license and document expiries, alert management.
- **📁 Document Vault**: Vehicle document uploads (insurance, registration, inspection), expiry tracking, and file downloads.

---

## 🛠️ Technology Stack

- **Backend**: PHP 8.2+ (PHP 8.3 recommended), Laravel 12, SQLite / MySQL, Sanctum Authentication
- **Frontend**: Vue 3 (Composition API), Pinia (State Management), Vue Router
- **Styling**: Tailwind CSS v4, Lucide Vue Icons
- **Charts**: Chart.js
- **Build Tool**: Vite 7

---

## 🚀 Getting Started & Installation

### Prerequisites

Ensure you have the following installed on your system:
- **PHP**: `8.2` or higher (`8.3` recommended) with extensions: `pdo_sqlite`, `sqlite3`, `curl`, `mbstring`, `fileinfo`, `openssl`, `gd`, `zip`
- **Node.js**: `v20.15+` or `v22+`
- **Composer**: `v2.x`

---

### Step-by-Step Installation Guide

1. **Clone the Repository**
   ```bash
   git clone <YOUR_GITHUB_REPOSITORY_URL>
   cd TransitOps
   ```

2. **Environment Configuration**
   ```bash
   cp .env.example .env
   ```

3. **Install Dependencies**
   ```bash
   # Install PHP dependencies
   composer install

   # Install Node dependencies
   npm install --legacy-peer-deps
   ```

4. **Database & Key Setup**
   ```bash
   # Generate application key
   php artisan key:generate

   # Run database migrations and seed demo data
   php artisan migrate:fresh --seed
   ```

5. **Build Assets**
   ```bash
   npm run build
   ```

---

## 🏃 Running the Application

To run the application locally, start both the Laravel backend server and the Vite development server:

```bash
# Terminal 1: Run Backend Server
php artisan serve
```

```bash
# Terminal 2: Run Frontend Server (Vite HMR)
npm run dev
```

Visit the application in your browser at: **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

---

## 🔑 Demo Login Credentials

You can sign in with any of the pre-configured accounts (Password for all accounts is `password`):

| Role | Name | Email | Password |
| :--- | :--- | :--- | :--- |
| 👑 **Super Admin** | Super Admin | `admin@transitops.com` | `password` |
| 🚛 **Fleet Manager** | Rahul Sharma | `rahul@transitops.com` | `password` |
| 🚛 **Fleet Manager** | Priya Patel | `priya@transitops.com` | `password` |
| 📋 **Dispatcher** | Amit Singh | `amit@transitops.com` | `password` |
| 💰 **Accountant** | Vikram Joshi | `vikram@transitops.com` | `password` |
| 🚘 **Driver** | Ravi Kumar | `ravi.kumar@transitops.com` | `password` |

---

## 📂 Project Structure

```
├── app/
│   ├── Enums/            # Vehicle, Driver, Trip & Maintenance Enums
│   ├── Http/
│   │   ├── Controllers/  # API & Web Controllers
│   │   └── Middleware/   # RBAC & Auth Middleware
│   ├── Models/           # Eloquent Models (Vehicle, Driver, Trip, etc.)
│   └── Services/         # Fleet Analytics & Business Logic
├── database/
│   ├── migrations/       # Database Schema Migrations
│   └── seeders/          # Role, Admin & Demo Data Seeders
├── resources/
│   ├── js/               # Vue 3 Frontend (Views, Components, Stores)
│   └── css/              # Application Styles & Tailwind CSS
├── routes/
│   ├── api.php           # REST API Routes
│   └── web.php           # Web & SPA Entry Routes
└── vite.config.js        # Vite Configuration
```

---

## 📄 License
This project is open-sourced under the [MIT License](LICENSE).
