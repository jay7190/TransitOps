<template>
  <div class="space-y-8 text-left">
    <!-- Header with Filters -->
    <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
      <div>
        <h1 class="text-3xl font-extrabold text-white tracking-tight">Operations Command</h1>
        <p class="text-slate-400 text-sm">Real-time KPI metrics and fleet status monitoring.</p>
      </div>

      <div class="flex flex-wrap items-center gap-3 w-full md:w-auto">
        <select 
          v-model="filters.type" 
          @change="fetchDashboardData"
          class="px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-300 text-sm focus:outline-none focus:border-indigo-500 transition-colors cursor-pointer w-full sm:w-auto"
        >
          <option value="">All Vehicle Types</option>
          <option value="Mini Truck">Mini Truck</option>
          <option value="LCV">LCV</option>
          <option value="Pickup">Pickup</option>
          <option value="Medium Truck">Medium Truck</option>
          <option value="Heavy Truck">Heavy Truck</option>
          <option value="ICV">ICV</option>
        </select>

        <select 
          v-model="filters.region" 
          @change="fetchDashboardData"
          class="px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-300 text-sm focus:outline-none focus:border-indigo-500 transition-colors cursor-pointer w-full sm:w-auto"
        >
          <option value="">All Regions</option>
          <option value="Mumbai">Mumbai</option>
          <option value="Pune">Pune</option>
          <option value="Delhi">Delhi</option>
          <option value="Bangalore">Bangalore</option>
          <option value="Chennai">Chennai</option>
          <option value="Ahmedabad">Ahmedabad</option>
          <option value="Jaipur">Jaipur</option>
          <option value="Lucknow">Lucknow</option>
          <option value="Kolkata">Kolkata</option>
        </select>



        <button 
          @click="exportPDF"
          class="p-2 py-2 px-3 rounded-xl bg-indigo-600/10 text-indigo-400 border border-indigo-500/20 hover:bg-indigo-600 hover:text-white transition-all text-sm flex items-center gap-2 w-full sm:w-auto justify-center"
        >
          <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          Export PDF
        </button>


      </div>
    </div>

    <!-- Loading Skeleton -->
    <div v-if="loading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      <div v-for="i in 4" :key="i" class="h-32 bg-slate-900/50 border border-slate-800 animate-pulse rounded-3xl"></div>
    </div>

    <!-- KPI Grid -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      <!-- Card 1: Available Vehicles -->
      <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800 relative overflow-hidden group">
        <div class="absolute right-0 top-0 w-24 h-24 bg-emerald-500/5 rounded-bl-[100px] pointer-events-none group-hover:scale-110 transition-transform"></div>
        <div class="flex items-center gap-4">
          <div class="w-12 h-12 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
            <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div>
            <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Available Fleet</p>
            <h3 class="text-3xl font-extrabold text-white mt-1">{{ kpis?.vehicles?.available }} <span class="text-sm font-normal text-slate-500">/ {{ kpis?.vehicles?.total }}</span></h3>
          </div>
        </div>
      </div>

      <!-- Card 2: Active Dispatches -->
      <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800 relative overflow-hidden group">
        <div class="absolute right-0 top-0 w-24 h-24 bg-indigo-500/5 rounded-bl-[100px] pointer-events-none group-hover:scale-110 transition-transform"></div>
        <div class="flex items-center gap-4">
          <div class="w-12 h-12 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400">
            <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div>
            <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Active Dispatches</p>
            <h3 class="text-3xl font-extrabold text-white mt-1">{{ kpis?.trips?.active }} <span class="text-sm font-normal text-slate-500">trips</span></h3>
          </div>
        </div>
      </div>

      <!-- Card 3: Fleet Utilization -->
      <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800 relative overflow-hidden group">
        <div class="absolute right-0 top-0 w-24 h-24 bg-violet-500/5 rounded-bl-[100px] pointer-events-none group-hover:scale-110 transition-transform"></div>
        <div class="flex items-center gap-4">
          <div class="w-12 h-12 rounded-2xl bg-violet-500/10 border border-violet-500/20 flex items-center justify-center text-violet-400">
            <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <div>
            <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Fleet Utilization</p>
            <h3 class="text-3xl font-extrabold text-white mt-1">{{ kpis?.fleet_utilization_percent }}%</h3>
          </div>
        </div>
      </div>

      <!-- Card 4: Net Financial Margin -->
      <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800 relative overflow-hidden group">
        <div class="absolute right-0 top-0 w-24 h-24 bg-emerald-500/5 rounded-bl-[100px] pointer-events-none group-hover:scale-110 transition-transform"></div>
        <div class="flex items-center gap-4">
          <div class="w-12 h-12 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
            <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <div>
            <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Net Operations Margin</p>
            <h3 class="text-3xl font-extrabold text-white mt-1">₹{{ formatNumber(kpis?.financials?.net_profit) }}</h3>
          </div>
        </div>
      </div>
    </div>

    <!-- Charts and Stats Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
      
      <!-- Chart Left -->
      <div class="lg:col-span-8 p-6 rounded-3xl bg-slate-900/40 border border-slate-800 flex flex-col justify-between">
        <div>
          <h3 class="text-lg font-bold text-white mb-2">Financial Operational Split</h3>
          <p class="text-slate-400 text-xs mb-6">Revenue structure contrasted against fuel, maintenance, and auxiliary expenses.</p>
        </div>
        <div class="h-80 w-full relative">
          <canvas id="financialChart"></canvas>
        </div>
      </div>

      <!-- Chart Right / Status summary -->
      <div class="lg:col-span-4 p-6 rounded-3xl bg-slate-900/40 border border-slate-800 flex flex-col justify-between">
        <div>
          <h3 class="text-lg font-bold text-white mb-2">Fleet Status Allocation</h3>
          <p class="text-slate-400 text-xs mb-6">Breakdown of operational states.</p>
        </div>
        <div class="h-60 w-full relative flex items-center justify-center">
          <canvas id="statusChart"></canvas>
        </div>
        
        <div class="grid grid-cols-2 gap-2 mt-6 pt-4 border-t border-slate-800/70 text-xs">
          <div class="flex items-center gap-2">
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
            <span class="text-slate-400">Available: {{ kpis?.vehicles?.available || 0 }}</span>
          </div>
          <div class="flex items-center gap-2">
            <span class="w-2.5 h-2.5 rounded-full bg-indigo-500"></span>
            <span class="text-slate-400">On Trip: {{ kpis?.vehicles?.on_trip || 0 }}</span>
          </div>
          <div class="flex items-center gap-2">
            <span class="w-2.5 h-2.5 rounded-full bg-orange-500"></span>
            <span class="text-slate-400">In Shop: {{ kpis?.vehicles?.in_shop || 0 }}</span>
          </div>
          <div class="flex items-center gap-2">
            <span class="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
            <span class="text-slate-400">Retired: {{ kpis?.vehicles?.retired || 0 }}</span>
          </div>
        </div>
      </div>

    </div>

    <!-- Financial detail panel -->
    <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800">
      <h3 class="text-lg font-bold text-white mb-6">Operations Financial Summary</h3>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 text-center">
        <div class="p-4 rounded-2xl bg-slate-950/40 border border-slate-800/80">
          <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Gross Revenue</p>
          <p class="text-2xl font-extrabold text-white mt-1">₹{{ formatNumber(kpis?.financials?.total_revenue) }}</p>
        </div>
        <div class="p-4 rounded-2xl bg-slate-950/40 border border-slate-800/80">
          <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Fuel Cost Rollup</p>
          <p class="text-2xl font-extrabold text-rose-400 mt-1">₹{{ formatNumber(kpis?.financials?.total_fuel_cost) }}</p>
        </div>
        <div class="p-4 rounded-2xl bg-slate-950/40 border border-slate-800/80">
          <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Maintenance Outflow</p>
          <p class="text-2xl font-extrabold text-rose-400 mt-1">₹{{ formatNumber(kpis?.financials?.total_maintenance_cost) }}</p>
        </div>
        <div class="p-4 rounded-2xl bg-slate-950/40 border border-slate-800/80">
          <p class="text-slate-500 text-xs font-semibold uppercase tracking-wider">Auxiliary Expenses</p>
          <p class="text-2xl font-extrabold text-rose-400 mt-1">₹{{ formatNumber(kpis?.financials?.total_expenses) }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue';
import axios from 'axios';
import { Chart, registerables } from 'chart.js';

Chart.register(...registerables);

export default {
  name: 'Dashboard',
  setup() {
    const kpis = ref(null);
    const loading = ref(true);
    
    const filters = ref({
      type: '',
      region: ''
    });

    let financialChart = null;
    let statusChart = null;

    const formatNumber = (num) => {
      if (!num) return '0.00';
      return Number(num).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    };

    const fetchDashboardData = async (showLoadingState = true) => {
      if (showLoadingState) {
        loading.value = true;
      }
      try {
        const response = await axios.get('/dashboard', { params: filters.value });
        kpis.value = response.data.data;
        await nextTick();
        renderCharts();
      } catch (err) {
        console.error('Error fetching dashboard KPIs:', err);
      } finally {
        if (showLoadingState) {
          loading.value = false;
        }
      }
    };

    const renderCharts = () => {
      // Destroy old chart instances if they exist
      if (financialChart) financialChart.destroy();
      if (statusChart) statusChart.destroy();

      const finEl = document.getElementById('financialChart');
      if (finEl && kpis.value) {
        const ctx = finEl.getContext('2d');
        
        // Create vertical glowing gradients
        const revGrad = ctx.createLinearGradient(0, 0, 0, 300);
        revGrad.addColorStop(0, 'rgba(16, 185, 129, 0.45)');
        revGrad.addColorStop(1, 'rgba(16, 185, 129, 0.02)');
        
        const fuelGrad = ctx.createLinearGradient(0, 0, 0, 300);
        fuelGrad.addColorStop(0, 'rgba(244, 63, 94, 0.45)');
        fuelGrad.addColorStop(1, 'rgba(244, 63, 94, 0.02)');
        
        const maintGrad = ctx.createLinearGradient(0, 0, 0, 300);
        maintGrad.addColorStop(0, 'rgba(249, 115, 22, 0.45)');
        maintGrad.addColorStop(1, 'rgba(249, 115, 22, 0.02)');
        
        const expGrad = ctx.createLinearGradient(0, 0, 0, 300);
        expGrad.addColorStop(0, 'rgba(139, 92, 246, 0.45)');
        expGrad.addColorStop(1, 'rgba(139, 92, 246, 0.02)');

        financialChart = new Chart(finEl, {
          type: 'bar',
          data: {
            labels: ['Revenue', 'Fuel', 'Maintenance', 'Expenses'],
            datasets: [{
              label: 'Operational Ledger (₹)',
              data: [
                kpis.value.financials.total_revenue,
                kpis.value.financials.total_fuel_cost,
                kpis.value.financials.total_maintenance_cost,
                kpis.value.financials.total_expenses
              ],
              backgroundColor: [revGrad, fuelGrad, maintGrad, expGrad],
              borderColor: [
                'rgb(16, 185, 129)',
                'rgb(244, 63, 94)',
                'rgb(249, 115, 22)',
                'rgb(139, 92, 246)'
              ],
              borderWidth: 1.5,
              borderRadius: 8
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: false }
            },
            scales: {
              y: {
                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                ticks: { color: 'rgb(148, 163, 184)' }
              },
              x: {
                grid: { display: false },
                ticks: { color: 'rgb(148, 163, 184)' }
              }
            }
          }
        });
      }

      const statusEl = document.getElementById('statusChart');
      if (statusEl && kpis.value) {
        statusChart = new Chart(statusEl, {
          type: 'doughnut',
          data: {
            labels: ['Available', 'On Trip', 'In Shop', 'Retired'],
            datasets: [{
              data: [
                kpis.value.vehicles.available,
                kpis.value.vehicles.on_trip,
                kpis.value.vehicles.in_shop,
                kpis.value.vehicles.retired
              ],
              backgroundColor: [
                'rgb(16, 185, 129)',
                'rgb(99, 102, 241)',
                'rgb(249, 115, 22)',
                'rgb(244, 63, 94)'
              ],
              borderWidth: 0,
              cutout: '75%'
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: false }
            }
          }
        });
      }
    };

    const exportPDF = () => {
      if (!kpis.value) return;

      const reportDate = new Date().toLocaleString('en-IN', {
        dateStyle: 'full',
        timeStyle: 'short'
      });

      const printWindow = window.open('', '_blank', 'width=900,height=800');
      if (!printWindow) {
        window.print();
        return;
      }

      const typeFilter = filters.value.type || 'All Vehicle Types';
      const regionFilter = filters.value.region || 'All Regions';

      const htmlContent = `
        <!DOCTYPE html>
        <html>
        <head>
          <title>TransitOps Operations Report - ${new Date().toISOString().split('T')[0]}</title>
          <style>
            @page { size: A4; margin: 15mm; }
            body { font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #0f172a; margin: 0; padding: 24px; background: #ffffff; }
            .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #4f46e5; padding-bottom: 16px; margin-bottom: 24px; }
            .brand { display: flex; align-items: center; gap: 12px; }
            .logo { width: 38px; height: 38px; background: #4f46e5; color: #ffffff; border-radius: 8px; font-weight: 800; font-size: 22px; display: flex; align-items: center; justify-content: center; }
            .title { font-size: 22px; font-weight: 800; color: #0f172a; margin: 0; }
            .subtitle { font-size: 13px; color: #64748b; margin-top: 2px; }
            .meta { font-size: 11px; color: #475569; text-align: right; }
            .filter-badge { display: inline-block; background: #f1f5f9; padding: 4px 10px; border-radius: 6px; font-size: 11px; color: #334155; font-weight: 600; margin-top: 6px; }
            
            .section-title { font-size: 15px; font-weight: 700; color: #0f172a; margin: 24px 0 12px 0; padding-bottom: 6px; border-bottom: 1px solid #e2e8f0; }
            
            .kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 20px; }
            .kpi-card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 14px; text-align: left; }
            .kpi-label { font-size: 10px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 700; color: #64748b; }
            .kpi-value { font-size: 20px; font-weight: 800; color: #0f172a; margin-top: 6px; }
            .kpi-sub { font-size: 11px; font-weight: 400; color: #64748b; }

            table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 12px; }
            th { background: #f1f5f9; color: #334155; text-align: left; padding: 10px 12px; font-weight: 700; border-bottom: 2px solid #cbd5e1; }
            td { padding: 10px 12px; border-bottom: 1px solid #e2e8f0; color: #334155; }
            tr:nth-child(even) td { background: #f8fafc; }

            .text-right { text-align: right; }
            .text-emerald { color: #059669; font-weight: 700; }
            .text-rose { color: #dc2626; font-weight: 700; }

            .footer { margin-top: 40px; padding-top: 15px; border-top: 1px solid #e2e8f0; text-align: center; font-size: 11px; color: #94a3b8; }

            @media print {
              body { padding: 0; }
            }
          </style>
        </head>
        <body>
          <div class="header">
            <div class="brand">
              <div class="logo">T</div>
              <div>
                <div class="title">TransitOps Operations Command</div>
                <div class="subtitle">Real-time Fleet & Financial Intelligence Executive Summary</div>
              </div>
            </div>
            <div class="meta">
              <div><strong>Generated:</strong> ${reportDate}</div>
              <div class="filter-badge">Type: ${typeFilter} | Region: ${regionFilter}</div>
            </div>
          </div>

          <div class="section-title">Key Performance Indicators</div>
          <div class="kpi-grid">
            <div class="kpi-card">
              <div class="kpi-label">Available Fleet</div>
              <div class="kpi-value">${kpis.value.vehicles?.available || 0} <span class="kpi-sub">/ ${kpis.value.vehicles?.total || 0}</span></div>
            </div>
            <div class="kpi-card">
              <div class="kpi-label">Active Dispatches</div>
              <div class="kpi-value">${kpis.value.trips?.active || 0}</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-label">Fleet Utilization</div>
              <div class="kpi-value">${kpis.value.fleet_utilization_percent || 0}%</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-label">Net Operations Margin</div>
              <div class="kpi-value">₹${formatNumber(kpis.value.financials?.net_profit)}</div>
            </div>
          </div>

          <div class="section-title">Fleet Allocation Breakdown</div>
          <table>
            <thead>
              <tr>
                <th>Status State</th>
                <th>Count</th>
                <th>Percentage of Total</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Available</td>
                <td>${kpis.value.vehicles?.available || 0}</td>
                <td>${kpis.value.vehicles?.total ? Math.round((kpis.value.vehicles.available / kpis.value.vehicles.total) * 100) : 0}%</td>
              </tr>
              <tr>
                <td>On Trip</td>
                <td>${kpis.value.vehicles?.on_trip || 0}</td>
                <td>${kpis.value.vehicles?.total ? Math.round((kpis.value.vehicles.on_trip / kpis.value.vehicles.total) * 100) : 0}%</td>
              </tr>
              <tr>
                <td>In Shop (Maintenance)</td>
                <td>${kpis.value.vehicles?.in_shop || 0}</td>
                <td>${kpis.value.vehicles?.total ? Math.round((kpis.value.vehicles.in_shop / kpis.value.vehicles.total) * 100) : 0}%</td>
              </tr>
              <tr>
                <td>Retired</td>
                <td>${kpis.value.vehicles?.retired || 0}</td>
                <td>${kpis.value.vehicles?.total ? Math.round((kpis.value.vehicles.retired / kpis.value.vehicles.total) * 100) : 0}%</td>
              </tr>
            </tbody>
          </table>

          <div class="section-title">Operations Financial Ledger</div>
          <table>
            <thead>
              <tr>
                <th>Financial Metric</th>
                <th class="text-right">Amount (INR)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Gross Operational Revenue</td>
                <td class="text-right text-emerald">₹${formatNumber(kpis.value.financials?.total_revenue)}</td>
              </tr>
              <tr>
                <td>Total Fuel Outflow</td>
                <td class="text-right text-rose">₹${formatNumber(kpis.value.financials?.total_fuel_cost)}</td>
              </tr>
              <tr>
                <td>Total Maintenance Expenses</td>
                <td class="text-right text-rose">₹${formatNumber(kpis.value.financials?.total_maintenance_cost)}</td>
              </tr>
              <tr>
                <td>Auxiliary Operating Expenses</td>
                <td class="text-right text-rose">₹${formatNumber(kpis.value.financials?.total_expenses)}</td>
              </tr>
              <tr style="font-weight: bold; background: #e0e7ff;">
                <td>Net Financial Margin</td>
                <td class="text-right" style="color: #4338ca;">₹${formatNumber(kpis.value.financials?.net_profit)}</td>
              </tr>
            </tbody>
          </table>

          <div class="footer">
            TransitOps Fleet Operations System &bull; Confidential Executive Report
          </div>

          <script>
            window.onload = function() {
              setTimeout(function() {
                window.print();
              }, 300);
            };
          <\/script>
        </body>
        </html>
      `;

      printWindow.document.write(htmlContent);
      printWindow.document.close();
    };

    let tickerInterval = null;

    onMounted(() => {
      fetchDashboardData(true);
      // Start auto-refresh interval ticker every 15 seconds
      tickerInterval = setInterval(() => {
        fetchDashboardData(false);
      }, 15000);
    });

    onBeforeUnmount(() => {
      if (tickerInterval) {
        clearInterval(tickerInterval);
      }
    });

    return {
      kpis,
      loading,
      filters,
      fetchDashboardData,
      formatNumber,
      exportPDF
    };
  }
}
</script>
