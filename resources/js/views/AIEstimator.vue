<template>
  <div class="space-y-6 text-left">
    <!-- Header -->
    <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
      <div>
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 text-[11px] font-bold uppercase tracking-wider mb-2">
          <span class="w-2 h-2 rounded-full bg-indigo-400 animate-pulse"></span>
          AI Route & Profit Engine
        </div>
        <h1 class="text-3xl font-extrabold text-white tracking-tight">AI Trip & Profit Estimator</h1>
        <p class="text-slate-400 text-sm">Select a truck, source, and destination to auto-calculate road distance, fuel charges, gross revenue, and net profit after all deductions.</p>
      </div>
    </div>

    <div class="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
      <!-- Left Column: AI Simulation Inputs -->
      <div class="xl:col-span-4 space-y-6 xl:sticky xl:top-20 xl:max-h-[calc(100vh-6.5rem)] xl:overflow-y-auto pr-1">
        <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800 space-y-5">
          <div class="flex justify-between items-center pb-3 border-b border-slate-800">
            <h2 class="text-lg font-bold text-white">Route & Asset Setup</h2>
            <span class="text-[10px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-lg bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              Auto-Calculates Live
            </span>
          </div>

          <!-- Vehicle Selection -->
          <div class="space-y-1.5">
            <label class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Select Truck / Vehicle*</label>
            <select
              v-model="form.vehicle_id"
              @change="onVehicleChange"
              class="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-200 text-xs focus:outline-none focus:border-indigo-500 transition-colors cursor-pointer"
            >
              <option value="">Choose a truck from fleet...</option>
              <option v-for="v in vehicles" :key="v.id" :value="v.id">
                {{ v.name }} ({{ v.registration_number }}) • {{ v.type }} • {{ v.max_load_capacity_kg }}kg [{{ v.status }}]
              </option>
            </select>

            <!-- Selected Truck Quick Specs -->
            <div v-if="selectedVehicle" class="p-3 rounded-2xl bg-slate-950/60 border border-slate-800/80 grid grid-cols-3 gap-2 text-[11px] mt-2">
              <div>
                <span class="text-slate-500 block text-[10px]">Class</span>
                <span class="font-semibold text-white">{{ selectedVehicle.type }}</span>
              </div>
              <div>
                <span class="text-slate-500 block text-[10px]">Max Load</span>
                <span class="font-semibold text-white">{{ Number(selectedVehicle.max_load_capacity_kg).toLocaleString() }} kg</span>
              </div>
              <div>
                <span class="text-slate-500 block text-[10px]">Odometer</span>
                <span class="font-semibold text-white">{{ Number(selectedVehicle.odometer_km).toLocaleString() }} km</span>
              </div>
            </div>
          </div>

          <!-- Source & Destination -->
          <div class="space-y-2">
            <div class="grid grid-cols-11 gap-2 items-end">
              <div class="col-span-5 space-y-1">
                <label class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Source City*</label>
                <input
                  v-model="form.source"
                  list="ai-cities-list"
                  type="text"
                  placeholder="e.g. Mumbai"
                  class="w-full px-3 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white placeholder-slate-600 text-xs focus:outline-none focus:border-indigo-500 transition-colors"
                />
              </div>

              <div class="col-span-1 flex justify-center pb-1">
                <button
                  type="button"
                  @click="swapCities"
                  title="Swap Source & Destination"
                  class="p-2 rounded-xl bg-slate-800 hover:bg-indigo-600 text-slate-300 hover:text-white transition-colors"
                >
                  ⇄
                </button>
              </div>

              <div class="col-span-5 space-y-1">
                <label class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Destination City*</label>
                <input
                  v-model="form.destination"
                  list="ai-cities-list"
                  type="text"
                  placeholder="e.g. Delhi"
                  class="w-full px-3 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white placeholder-slate-600 text-xs focus:outline-none focus:border-indigo-500 transition-colors"
                />
              </div>
            </div>

            <datalist id="ai-cities-list">
              <option v-for="city in cities" :key="city" :value="city" />
            </datalist>

            <!-- Quick Route Presets -->
            <div class="flex flex-wrap gap-1.5 pt-1">
              <button
                v-for="preset in routePresets"
                :key="preset.label"
                type="button"
                @click="applyPreset(preset)"
                class="px-2.5 py-1 rounded-lg bg-slate-800/70 hover:bg-indigo-600/20 hover:text-indigo-300 text-slate-400 text-[10px] font-semibold border border-slate-700/60 transition-colors"
              >
                {{ preset.label }}
              </button>
            </div>
          </div>

          <!-- Driver Selection -->
          <div class="space-y-1.5">
            <label class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Assign Driver (Optional — uses driver salary rate)</label>
            <select
              v-model="form.driver_id"
              class="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-200 text-xs focus:outline-none focus:border-indigo-500 transition-colors cursor-pointer"
            >
              <option value="">Standard Salary for Selected Truck Class</option>
              <option v-for="d in drivers" :key="d.id" :value="d.id">
                {{ d.name }} ({{ d.license_category }}) • ₹{{ d.daily_salary }}/day + ₹{{ d.per_km_rate }}/km [{{ d.status }}]
              </option>
            </select>
          </div>

          <!-- Cargo Weight -->
          <div class="space-y-1.5">
            <div class="flex justify-between items-center">
              <label class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Cargo Weight (kg)</label>
              <span v-if="selectedVehicle" class="text-[10px] text-slate-400">
                Load: {{ Math.round((form.cargo_weight_kg / selectedVehicle.max_load_capacity_kg) * 100) || 0 }}% of capacity
              </span>
            </div>
            <input
              v-model.number="form.cargo_weight_kg"
              type="number"
              min="1"
              placeholder="Auto 75% capacity"
              class="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500 transition-colors"
            />
          </div>

          <!-- Optional Manual Overrides -->
          <div class="pt-2 border-t border-slate-800/80">
            <button
              type="button"
              @click="showAdvanced = !showAdvanced"
              class="text-xs font-semibold text-indigo-400 hover:text-indigo-300 flex items-center gap-1.5"
            >
              <span>{{ showAdvanced ? '▾ Hide' : '▸ Show' }} Custom Rate & Fuel Overrides</span>
            </button>

            <div v-if="showAdvanced" class="grid grid-cols-3 gap-2.5 mt-3">
              <div class="space-y-1">
                <label class="text-[10px] font-bold uppercase text-slate-500">Diesel (₹/L)</label>
                <input
                  v-model.number="form.fuel_price_per_liter"
                  type="number"
                  step="0.5"
                  placeholder="Auto"
                  class="w-full px-2.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500"
                />
              </div>
              <div class="space-y-1">
                <label class="text-[10px] font-bold uppercase text-slate-500">Distance (km)</label>
                <input
                  v-model.number="form.custom_distance_km"
                  type="number"
                  min="1"
                  placeholder="Auto AI"
                  class="w-full px-2.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500"
                />
              </div>
              <div class="space-y-1">
                <label class="text-[10px] font-bold uppercase text-slate-500">Quote (₹)</label>
                <input
                  v-model.number="form.custom_revenue"
                  type="number"
                  min="0"
                  placeholder="Auto AI"
                  class="w-full px-2.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>
          </div>

          <button
            type="button"
            @click="calculateEstimate"
            :disabled="!canCalculate || loading"
            class="w-full py-3 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold rounded-xl text-xs transition-all shadow-lg shadow-indigo-600/20 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <svg v-if="loading" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
            </svg>
            <span>{{ loading ? 'Calculating with AI...' : 'Recalculate AI Profit Analysis' }}</span>
          </button>
        </div>
      </div>

      <!-- Right Column: AI Results & P&L Waterfall -->
      <div class="xl:col-span-8 space-y-6">
        <!-- Empty Prompt -->
        <div v-if="!estimate" class="p-12 rounded-3xl bg-slate-900/40 border border-slate-800 text-center space-y-3">
          <div class="w-14 h-14 mx-auto rounded-2xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 text-2xl">
            ⚡
          </div>
          <h3 class="text-lg font-bold text-white">Ready to Simulate Route Economics</h3>
          <p class="text-slate-400 text-xs max-w-md mx-auto">
            Select any truck, enter Source & Destination cities, and the AI engine will automatically compute road distance, fuel charges, revenue, driver salary, driver expenses, maintenance costs, and net profit.
          </p>
        </div>

        <template v-else>
          <!-- Warnings Banner -->
          <div v-if="estimate.warnings && estimate.warnings.length" class="p-4 rounded-2xl bg-amber-500/10 border border-amber-500/20 space-y-1 max-h-36 overflow-y-auto">
            <div class="text-[11px] font-bold uppercase tracking-wider text-amber-400">⚠️ Operational Alerts</div>
            <ul class="text-xs text-amber-300 space-y-0.5 list-disc list-inside">
              <li v-for="(w, i) in estimate.warnings" :key="i">{{ w }}</li>
            </ul>
          </div>

          <!-- Top 4 AI Metric Cards -->
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div class="p-4 rounded-2xl bg-[#0d1527] border border-slate-800">
              <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Est. Distance</p>
              <p class="text-2xl font-extrabold text-white mt-1">{{ formatNumber(estimate.route.distance_km, 0) }} <span class="text-xs font-normal text-slate-400">km</span></p>
              <p class="text-[11px] text-indigo-400 mt-1">{{ estimate.route.estimated_hours }} hrs ({{ estimate.route.estimated_days }}d)</p>
            </div>

            <div class="p-4 rounded-2xl bg-[#0d1527] border border-slate-800">
              <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Fuel Needed</p>
              <p class="text-2xl font-extrabold text-amber-400 mt-1">{{ estimate.fuel.estimated_liters }} <span class="text-xs font-normal text-slate-400">L</span></p>
              <p class="text-[11px] text-slate-400 mt-1">{{ estimate.vehicle.effective_mileage_kmpl }} km/L @ ₹{{ estimate.fuel.price_per_liter }}/L</p>
            </div>

            <div class="p-4 rounded-2xl bg-[#0d1527] border border-slate-800">
              <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Est. Revenue</p>
              <p class="text-2xl font-extrabold text-white mt-1">₹{{ formatNumber(estimate.financials.estimated_revenue, 0) }}</p>
              <p class="text-[11px] text-slate-400 mt-1">₹{{ estimate.financials.revenue_per_km }}/km</p>
            </div>

            <div class="p-4 rounded-2xl bg-[#0d1527] border" :class="estimate.financials.net_profit >= 0 ? 'border-emerald-500/30' : 'border-rose-500/30'">
              <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Net Profit</p>
              <p class="text-2xl font-extrabold mt-1" :class="estimate.financials.net_profit >= 0 ? 'text-emerald-400' : 'text-rose-400'">
                ₹{{ formatNumber(estimate.financials.net_profit, 0) }}
              </p>
              <p class="text-[11px] font-bold mt-1" :class="estimate.financials.net_profit >= 0 ? 'text-emerald-400' : 'text-rose-400'">
                {{ estimate.financials.profit_margin_percent }}% • {{ estimate.financials.profitability_status }}
              </p>
            </div>
          </div>

          <!-- Revenue Allocation Bar -->
          <div class="p-5 rounded-3xl bg-[#0d1527] border border-slate-800 space-y-3">
            <div class="flex flex-wrap justify-between items-center gap-2 text-xs">
              <span class="font-bold text-white uppercase tracking-wider">Revenue Allocation Breakdown</span>
              <span class="text-slate-400">{{ estimate.route.source }} → {{ estimate.route.destination }} ({{ estimate.vehicle.name }})</span>
            </div>
            <div class="h-3 w-full rounded-full overflow-hidden bg-slate-900 flex">
              <div class="bg-amber-500 h-full transition-all duration-300" :style="{ width: pct(estimate.deductions.fuel_cost) + '%' }" title="Fuel Charges"></div>
              <div class="bg-indigo-500 h-full transition-all duration-300" :style="{ width: pct(estimate.deductions.driver_salary) + '%' }" title="Driver Salary"></div>
              <div class="bg-orange-500 h-full transition-all duration-300" :style="{ width: pct(estimate.deductions.driver_expenses) + '%' }" title="Driver Expenses & Tolls"></div>
              <div class="bg-rose-500 h-full transition-all duration-300" :style="{ width: pct(estimate.deductions.maintenance_cost) + '%' }" title="Maintenance"></div>
              <div v-if="estimate.financials.net_profit > 0" class="bg-emerald-500 h-full transition-all duration-300" :style="{ width: pct(estimate.financials.net_profit) + '%' }" title="Net Profit"></div>
            </div>
            <div class="flex flex-wrap gap-x-5 gap-y-1.5 text-[11px] text-slate-400">
              <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>Fuel {{ pct(estimate.deductions.fuel_cost) }}%</span>
              <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-indigo-500"></span>Driver Salary {{ pct(estimate.deductions.driver_salary) }}%</span>
              <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-orange-500"></span>Driver Exp & Tolls {{ pct(estimate.deductions.driver_expenses) }}%</span>
              <span class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-rose-500"></span>Maintenance {{ pct(estimate.deductions.maintenance_cost) }}%</span>
              <span class="flex items-center gap-1.5 font-semibold text-emerald-400"><span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>Net Profit {{ estimate.financials.profit_margin_percent }}%</span>
            </div>
          </div>

          <!-- P&L Waterfall + Chart -->
          <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <!-- Deduction Waterfall -->
            <div class="lg:col-span-7 p-6 rounded-3xl bg-[#0d1527] border border-slate-800 space-y-4">
              <div class="flex justify-between items-center border-b border-slate-800 pb-3">
                <h3 class="text-sm font-bold text-white uppercase tracking-wider">Revenue & All Deductions (P&L)</h3>
                <span class="text-[10px] text-slate-400">{{ estimate.route.source }} → {{ estimate.route.destination }}</span>
              </div>

              <div class="space-y-2.5 text-xs">
                <div class="flex justify-between items-center py-2 px-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                  <span class="font-bold text-emerald-300">(+) Estimated Gross Revenue</span>
                  <span class="font-extrabold text-emerald-400 text-sm">₹{{ formatNumber(estimate.financials.estimated_revenue) }}</span>
                </div>

                <div class="flex justify-between items-center py-2 px-3 rounded-xl bg-slate-900/60 border border-slate-800/80">
                  <div>
                    <span class="font-semibold text-slate-200">(-) Fuel Charges</span>
                    <p class="text-[10px] text-slate-500">{{ estimate.fuel.estimated_liters }} L × ₹{{ estimate.fuel.price_per_liter }}/L</p>
                  </div>
                  <span class="font-bold text-rose-400">- ₹{{ formatNumber(estimate.deductions.fuel_cost) }}</span>
                </div>

                <div class="flex justify-between items-center py-2 px-3 rounded-xl bg-slate-900/60 border border-slate-800/80">
                  <div>
                    <span class="font-semibold text-slate-200">(-) Driver Salary ({{ estimate.driver.name }})</span>
                    <p class="text-[10px] text-slate-500">
                      Base ₹{{ formatNumber(estimate.deductions.driver_salary_breakdown.base_daily_salary, 0) }} ({{ estimate.deductions.driver_salary_breakdown.trip_days }}d) + Incentive ₹{{ formatNumber(estimate.deductions.driver_salary_breakdown.distance_incentive, 0) }}
                    </p>
                  </div>
                  <span class="font-bold text-rose-400">- ₹{{ formatNumber(estimate.deductions.driver_salary) }}</span>
                </div>

                <div class="flex justify-between items-center py-2 px-3 rounded-xl bg-slate-900/60 border border-slate-800/80">
                  <div>
                    <span class="font-semibold text-slate-200">(-) Driver Expenses & Tolls</span>
                    <p class="text-[10px] text-slate-500">
                      Bhatta ₹{{ formatNumber(estimate.deductions.driver_expenses_breakdown.bhatta_food_lodging, 0) }} + Tolls ₹{{ formatNumber(estimate.deductions.driver_expenses_breakdown.highway_tolls, 0) }} + Misc ₹{{ formatNumber(estimate.deductions.driver_expenses_breakdown.loading_permit_misc, 0) }}
                    </p>
                  </div>
                  <span class="font-bold text-rose-400">- ₹{{ formatNumber(estimate.deductions.driver_expenses) }}</span>
                </div>

                <div class="flex justify-between items-center py-2 px-3 rounded-xl bg-slate-900/60 border border-slate-800/80">
                  <div>
                    <span class="font-semibold text-slate-200">(-) Maintenance Provision</span>
                    <p class="text-[10px] text-slate-500">Wear & tear reserve @ ₹{{ estimate.deductions.maintenance_per_km }}/km</p>
                  </div>
                  <span class="font-bold text-rose-400">- ₹{{ formatNumber(estimate.deductions.maintenance_cost) }}</span>
                </div>

                <div class="flex justify-between items-center pt-2 border-t border-slate-800 text-slate-300">
                  <span class="font-semibold">Total Operating Deductions</span>
                  <span class="font-bold text-rose-400">- ₹{{ formatNumber(estimate.deductions.total_deductions) }}</span>
                </div>

                <div
                  class="flex justify-between items-center py-3 px-4 rounded-2xl border"
                  :class="estimate.financials.net_profit >= 0 ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-rose-500/10 border-rose-500/30'"
                >
                  <div>
                    <span class="font-extrabold text-white text-sm">(=) Net Estimated Profit</span>
                    <p class="text-[10px] text-slate-400">Break-even: ₹{{ formatNumber(estimate.financials.break_even_revenue, 0) }} • Cost/km: ₹{{ estimate.financials.cost_per_km }}</p>
                  </div>
                  <span class="font-extrabold text-lg" :class="estimate.financials.net_profit >= 0 ? 'text-emerald-400' : 'text-rose-400'">
                    ₹{{ formatNumber(estimate.financials.net_profit) }}
                  </span>
                </div>
              </div>
            </div>

            <!-- Visual Chart & AI Insights -->
            <div class="lg:col-span-5 space-y-5">
              <div class="p-6 rounded-3xl bg-[#0d1527] border border-slate-800">
                <h3 class="text-sm font-bold text-white uppercase tracking-wider mb-3">Revenue Split</h3>
                <div class="h-56 relative flex items-center justify-center">
                  <canvas id="aiBreakdownChart"></canvas>
                </div>
              </div>

              <div class="p-5 rounded-3xl bg-slate-900/50 border border-slate-800 space-y-3">
                <h3 class="text-xs font-bold text-indigo-400 uppercase tracking-wider">✨ AI Insights & Pricing</h3>
                <ul class="space-y-1.5 text-xs text-slate-300 max-h-52 overflow-y-auto pr-1">
                  <li v-for="(insight, idx) in estimate.insights" :key="idx" class="flex items-start gap-2">
                    <span class="text-indigo-400 mt-0.5">•</span>
                    <span>{{ insight }}</span>
                  </li>
                </ul>
                <div class="pt-2 border-t border-slate-800 text-[11px] flex justify-between text-slate-400">
                  <span>Recommended Quote (25% Margin):</span>
                  <span class="font-bold text-white">₹{{ formatNumber(estimate.financials.recommended_quote_25_margin, 0) }}</span>
                </div>
              </div>

              <button
                v-if="hasPermission('trips.create')"
                type="button"
                @click="createDraftTripFromEstimate"
                :disabled="creatingTrip || !canCreateDraft"
                class="w-full py-3 px-4 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs transition-all shadow-lg shadow-emerald-600/20 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {{ creatingTrip ? 'Creating Draft Trip...' : 'Convert Estimate to Draft Trip →' }}
              </button>
              <p v-if="hasPermission('trips.create') && !canCreateDraft" class="text-[10px] text-slate-500 text-center">
                Select an Available driver to convert this estimate directly into a Draft Trip.
              </p>
            </div>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue';
import axios from 'axios';
import { useRouter } from 'vue-router';
import { Chart, registerables } from 'chart.js';
import { useAuthStore } from '../store';

Chart.register(...registerables);

export default {
  name: 'AIEstimator',
  setup() {
    const router = useRouter();
    const authStore = useAuthStore();
    const hasPermission = (permission) => authStore.hasPermission(permission);

    const vehicles = ref([]);
    const drivers = ref([]);
    const cities = ref([]);
    const estimate = ref(null);
    const loading = ref(false);
    const creatingTrip = ref(false);
    const showAdvanced = ref(false);

    let breakdownChart = null;
    let debounceTimer = null;

    const form = ref({
      vehicle_id: '',
      driver_id: '',
      source: 'Mumbai',
      destination: 'Delhi',
      cargo_weight_kg: 0,
      fuel_price_per_liter: null,
      custom_distance_km: null,
      custom_revenue: null,
    });

    const routePresets = [
      { label: 'Mumbai → Pune', source: 'Mumbai', destination: 'Pune' },
      { label: 'Delhi → Jaipur', source: 'Delhi', destination: 'Jaipur' },
      { label: 'Mumbai → Delhi', source: 'Mumbai', destination: 'Delhi' },
      { label: 'Bangalore → Chennai', source: 'Bangalore', destination: 'Chennai' },
      { label: 'Ahmedabad → Surat', source: 'Ahmedabad', destination: 'Surat' },
    ];

    const selectedVehicle = computed(() => {
      return vehicles.value.find(v => v.id === form.value.vehicle_id) || null;
    });

    const canCalculate = computed(() => {
      return Boolean(form.value.vehicle_id && form.value.source?.trim() && form.value.destination?.trim());
    });

    const canCreateDraft = computed(() => {
      return Boolean(canCalculate.value && form.value.driver_id);
    });

    const formatNumber = (num, decimals = 2) => {
      if (num === null || num === undefined || Number.isNaN(Number(num))) return '0';
      return Number(num).toLocaleString('en-IN', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals,
      });
    };

    const pct = (part) => {
      const rev = estimate.value?.financials?.estimated_revenue || 0;
      if (rev <= 0) return 0;
      return Math.max(0, Math.min(100, Math.round((Number(part) / rev) * 1000) / 10));
    };

    const loadInitialData = async () => {
      try {
        const [vRes, dRes, cRes] = await Promise.all([
          axios.get('/vehicles', { params: { per_page: 100 } }),
          axios.get('/drivers', { params: { per_page: 100 } }),
          axios.get('/ai/cities'),
        ]);
        vehicles.value = vRes.data.data || [];
        drivers.value = dRes.data.data || [];
        cities.value = cRes.data.cities || [];

        if (vehicles.value.length > 0 && !form.value.vehicle_id) {
          const firstAvail = vehicles.value.find(v => v.status === 'Available') || vehicles.value[0];
          form.value.vehicle_id = firstAvail.id;
          form.value.cargo_weight_kg = Math.round(Number(firstAvail.max_load_capacity_kg) * 0.75);
        }
        if (drivers.value.length > 0 && !form.value.driver_id) {
          const firstDriver = drivers.value.find(d => d.status === 'Available' && !d.is_license_expired);
          if (firstDriver) {
            form.value.driver_id = firstDriver.id;
          }
        }
      } catch (err) {
        console.error('Error loading AI estimator assets:', err);
      }
    };

    const onVehicleChange = () => {
      if (selectedVehicle.value) {
        form.value.cargo_weight_kg = Math.round(Number(selectedVehicle.value.max_load_capacity_kg) * 0.75);
      }
    };

    const swapCities = () => {
      const tmp = form.value.source;
      form.value.source = form.value.destination;
      form.value.destination = tmp;
    };

    const applyPreset = (preset) => {
      form.value.source = preset.source;
      form.value.destination = preset.destination;
    };

    const renderChart = () => {
      if (breakdownChart) {
        breakdownChart.destroy();
        breakdownChart = null;
      }
      const el = document.getElementById('aiBreakdownChart');
      if (!el || !estimate.value) return;

      const d = estimate.value.deductions;
      const net = Math.max(0, estimate.value.financials.net_profit);

      breakdownChart = new Chart(el, {
        type: 'doughnut',
        data: {
          labels: ['Fuel', 'Driver Salary', 'Driver Expenses', 'Maintenance', 'Net Profit'],
          datasets: [{
            data: [d.fuel_cost, d.driver_salary, d.driver_expenses, d.maintenance_cost, net],
            backgroundColor: [
              'rgba(245, 158, 11, 0.85)',
              'rgba(99, 102, 241, 0.85)',
              'rgba(249, 115, 22, 0.85)',
              'rgba(244, 63, 94, 0.85)',
              'rgba(16, 185, 129, 0.85)',
            ],
            borderWidth: 0,
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '65%',
          plugins: {
            legend: {
              position: 'bottom',
              labels: { color: '#94a3b8', boxWidth: 10, padding: 12, font: { size: 11 } },
            },
          },
        },
      });
    };

    const calculateEstimate = async () => {
      if (!canCalculate.value) return;
      loading.value = true;
      try {
        const res = await axios.post('/ai/estimate-trip', {
          vehicle_id: form.value.vehicle_id,
          driver_id: form.value.driver_id || null,
          source: form.value.source,
          destination: form.value.destination,
          cargo_weight_kg: form.value.cargo_weight_kg || null,
          fuel_price_per_liter: form.value.fuel_price_per_liter || null,
          custom_distance_km: form.value.custom_distance_km || null,
          custom_revenue: form.value.custom_revenue || null,
        });
        estimate.value = res.data.data;
        await nextTick();
        renderChart();
      } catch (err) {
        console.error('AI estimation failed:', err);
        authStore.showToast('Could not calculate AI estimate.', 'error');
      } finally {
        loading.value = false;
      }
    };

    const createDraftTripFromEstimate = async () => {
      if (!estimate.value || !canCreateDraft.value) return;
      creatingTrip.value = true;
      try {
        await axios.post('/trips', {
          source: estimate.value.route.source,
          destination: estimate.value.route.destination,
          vehicle_id: form.value.vehicle_id,
          driver_id: form.value.driver_id,
          cargo_weight_kg: estimate.value.vehicle.cargo_weight_kg,
          planned_distance_km: estimate.value.route.distance_km,
          revenue: estimate.value.financials.estimated_revenue,
        });
        authStore.showToast('Draft trip created from AI estimate!', 'success');
        router.push({ name: 'Trips' });
      } catch (err) {
        authStore.showToast('Failed to create draft trip. Check vehicle/driver availability.', 'error');
      } finally {
        creatingTrip.value = false;
      }
    };

    watch(
      () => [
        form.value.vehicle_id,
        form.value.driver_id,
        form.value.source,
        form.value.destination,
        form.value.cargo_weight_kg,
        form.value.fuel_price_per_liter,
        form.value.custom_distance_km,
        form.value.custom_revenue,
      ],
      () => {
        clearTimeout(debounceTimer);
        if (canCalculate.value) {
          debounceTimer = setTimeout(calculateEstimate, 300);
        }
      }
    );

    onMounted(async () => {
      await loadInitialData();
      if (canCalculate.value) {
        await calculateEstimate();
      }
    });

    onBeforeUnmount(() => {
      clearTimeout(debounceTimer);
      if (breakdownChart) breakdownChart.destroy();
    });

    return {
      vehicles,
      drivers,
      cities,
      form,
      routePresets,
      selectedVehicle,
      estimate,
      loading,
      creatingTrip,
      showAdvanced,
      canCalculate,
      canCreateDraft,
      hasPermission,
      formatNumber,
      pct,
      onVehicleChange,
      swapCities,
      applyPreset,
      calculateEstimate,
      createDraftTripFromEstimate,
    };
  },
};
</script>
