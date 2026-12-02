<template>
  <div class="space-y-8 text-left">
    <!-- Header -->
    <div>
      <h1 class="text-3xl font-extrabold text-white tracking-tight">Staff Directory & RBAC</h1>
      <p class="text-slate-400 text-sm">Manage all operational staff, departments, salaries, and role-based access permissions.</p>
    </div>

    <!-- Staff Summary Strip -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="p-4 rounded-2xl bg-slate-900/40 border border-slate-800">
        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Total Accounts</p>
        <p class="text-2xl font-extrabold text-white mt-1">{{ users.length }}</p>
      </div>
      <div class="p-4 rounded-2xl bg-slate-900/40 border border-slate-800">
        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Ops & Admin Staff</p>
        <p class="text-2xl font-extrabold text-indigo-400 mt-1">{{ opsStaffCount }}</p>
      </div>
      <div class="p-4 rounded-2xl bg-slate-900/40 border border-slate-800">
        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Driver Accounts</p>
        <p class="text-2xl font-extrabold text-sky-400 mt-1">{{ driverStaffCount }}</p>
      </div>
      <div class="p-4 rounded-2xl bg-slate-900/40 border border-slate-800">
        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Monthly Payroll</p>
        <p class="text-2xl font-extrabold text-emerald-400 mt-1">₹{{ totalMonthlyPayroll.toLocaleString('en-IN') }}</p>
      </div>
    </div>

    <div class="grid grid-cols-1 2xl:grid-cols-12 gap-8 items-start">
      
      <!-- Left Column: User Directory & Creation -->
      <div class="2xl:col-span-8 space-y-6">
        <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800">
          <div class="flex flex-wrap justify-between items-center gap-3 mb-6">
            <div>
              <h3 class="text-lg font-bold text-white">All Staff & User Accounts ({{ filteredUsers.length }})</h3>
              <p class="text-xs text-slate-500">Fleet managers, dispatchers, mechanics, safety officers, accountants & drivers</p>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <input
                v-model="staffSearch"
                type="text"
                placeholder="Search name, email, dept..."
                class="px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-800 text-white placeholder-slate-500 text-xs focus:outline-none focus:border-indigo-500"
              />
              <select
                v-model="roleFilter"
                class="px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-300 text-xs focus:outline-none focus:border-indigo-500 cursor-pointer"
              >
                <option value="">All Roles</option>
                <option v-for="r in roles" :key="r.id" :value="r.id">{{ r.name }}</option>
              </select>
              <button 
                v-if="hasPermission('users.create')"
                @click="openUserModal()"
                class="py-1.5 px-4 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold rounded-xl text-xs transition-all shadow-md shadow-indigo-600/10"
              >
                Add Staff
              </button>
            </div>
          </div>

          <div class="overflow-x-auto overflow-y-auto max-h-[540px] rounded-2xl border border-slate-800/60">
            <table class="w-full text-left border-collapse">
              <thead class="sticky top-0 bg-[#0d1527] z-10">
                <tr class="border-b border-slate-800 text-slate-400 text-xs font-bold uppercase tracking-wider bg-slate-950/60">
                  <th class="py-3 px-4">Staff Member</th>
                  <th class="py-3 px-4">Department & Title</th>
                  <th class="py-3 px-4">Role</th>
                  <th class="py-3 px-4 whitespace-nowrap">Monthly Salary</th>
                  <th class="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-800/60 text-xs text-slate-300">
                <tr v-for="u in filteredUsers" :key="u.id" class="hover:bg-slate-900/20">
                  <td class="py-3.5 px-4">
                    <div class="font-semibold text-white">{{ u.name }}</div>
                    <div class="text-slate-400 font-mono text-[11px]">{{ u.email }}</div>
                  </td>
                  <td class="py-3.5 px-4">
                    <div class="text-slate-200 font-medium">{{ u.designation || '-' }}</div>
                    <div class="text-slate-500 text-[11px]">{{ u.department || 'General' }} <span v-if="u.phone">• {{ u.phone }}</span></div>
                  </td>
                  <td class="py-3.5 px-4 whitespace-nowrap">
                    <span class="px-2.5 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 font-bold uppercase tracking-wider text-[10px]">
                      {{ u.role?.name || 'No Role' }}
                    </span>
                  </td>
                  <td class="py-3.5 px-4 font-semibold text-emerald-400 whitespace-nowrap">
                    ₹{{ Number(u.monthly_salary || 0).toLocaleString('en-IN') }}
                  </td>
                  <td class="py-3.5 px-4 text-right">
                    <div class="inline-flex gap-2" v-if="u.email !== 'admin@transitops.com'">
                      <button 
                        v-if="hasPermission('users.update')"
                        @click="openUserModal(u)" 
                        class="p-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300"
                      >
                        <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                        </svg>
                      </button>
                      <button 
                        v-if="hasPermission('users.delete')"
                        @click="deleteUser(u.id)" 
                        class="p-1 rounded bg-rose-500/10 hover:bg-rose-500 text-rose-400 hover:text-white border border-rose-500/20"
                      >
                        <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                        </svg>
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Right Column: Roles & Permission Matrix -->
      <div class="2xl:col-span-4 space-y-6">
        <div class="p-6 rounded-3xl bg-slate-900/40 border border-slate-800">
          <h3 class="text-lg font-bold text-white mb-2">Role Permissions Matrix</h3>
          <p class="text-slate-400 text-xs mb-6">Visual matrix of system capabilities assigned to security roles.</p>
          
          <div class="space-y-4 max-h-[600px] overflow-y-auto pr-1">
            <div 
              v-for="r in roles" 
              :key="r.id"
              class="p-4 rounded-2xl bg-slate-950/40 border border-slate-800/80 text-xs"
            >
              <div class="flex justify-between items-center border-b border-slate-800 pb-2 mb-2.5">
                <span class="font-bold text-white uppercase tracking-wider text-[11px]">{{ r.name }}</span>
                <span class="text-slate-500 font-mono text-[10px]">{{ r.slug }}</span>
              </div>
              <p class="text-slate-400 text-[11px] mb-3">{{ r.description }}</p>
              
              <div class="flex flex-wrap gap-1.5">
                <span 
                  v-for="perm in r.permissions" 
                  :key="perm"
                  class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-mono text-[9px]"
                >
                  {{ perm }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>

    <!-- User Modal -->
    <div v-if="modalOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div class="bg-[#0d1527] border border-slate-800 rounded-3xl w-full max-w-md shadow-2xl p-8 relative max-h-[90vh] overflow-y-auto">
        <h2 class="text-xl font-bold text-white mb-6">{{ isEditing ? 'Edit User Details' : 'Create User Account' }}</h2>

        <form @submit.prevent="submitForm" class="space-y-4">
          <div class="space-y-1.5 text-left">
            <label class="text-xs font-semibold text-slate-400">Full Name*</label>
            <input 
              v-model="form.name" 
              type="text" 
              required
              class="w-full px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500 transition-colors"
            />
          </div>

          <div class="space-y-1.5 text-left">
            <label class="text-xs font-semibold text-slate-400">Email Address*</label>
            <input 
              v-model="form.email" 
              type="email" 
              required
              class="w-full px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500 transition-colors"
            />
          </div>

          <div class="space-y-1.5 text-left">
            <label class="text-xs font-semibold text-slate-400">{{ isEditing ? 'Password (leave blank to keep current)' : 'Password*' }}</label>
            <input 
              v-model="form.password" 
              type="password" 
              :required="!isEditing"
              class="w-full px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-indigo-500 transition-colors"
            />
          </div>

          <div class="space-y-1.5 text-left">
            <label class="text-xs font-semibold text-slate-400">Assign Role*</label>
            <select 
              v-model="form.role_id" 
              required
              class="w-full px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-300 text-sm focus:outline-none focus:border-indigo-500 transition-colors cursor-pointer"
            >
              <option value="">Choose role</option>
              <option v-for="r in roles" :key="r.id" :value="r.id">{{ r.name }}</option>
            </select>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div class="space-y-1.5 text-left">
              <label class="text-xs font-semibold text-slate-400">Department</label>
              <input 
                v-model="form.department" 
                type="text" 
                placeholder="e.g. Dispatch & Routing"
                class="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500 transition-colors"
              />
            </div>

            <div class="space-y-1.5 text-left">
              <label class="text-xs font-semibold text-slate-400">Designation</label>
              <input 
                v-model="form.designation" 
                type="text" 
                placeholder="e.g. Lead Dispatcher"
                class="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500 transition-colors"
              />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div class="space-y-1.5 text-left">
              <label class="text-xs font-semibold text-slate-400">Phone</label>
              <input 
                v-model="form.phone" 
                type="text" 
                placeholder="9820000000"
                class="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500 transition-colors"
              />
            </div>

            <div class="space-y-1.5 text-left">
              <label class="text-xs font-semibold text-slate-400">Monthly Salary (₹)</label>
              <input 
                v-model.number="form.monthly_salary" 
                type="number" 
                min="0"
                class="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-white text-xs focus:outline-none focus:border-indigo-500 transition-colors"
              />
            </div>
          </div>

          <div class="flex justify-end gap-3 pt-4 border-t border-slate-800/60 mt-6">
            <button 
              type="button" 
              @click="modalOpen = false"
              class="py-2.5 px-5 bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold rounded-xl transition-all"
            >
              Cancel
            </button>
            <button 
              type="submit"
              class="py-2.5 px-5 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold rounded-xl transition-all shadow-md"
            >
              {{ isEditing ? 'Save Changes' : 'Create Account' }}
            </button>
          </div>
        </form>
      </div>
    </div>

  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue';
import axios from 'axios';
import { useAuthStore } from '../store';

export default {
  name: 'Settings',
  setup() {
    const authStore = useAuthStore();
    const hasPermission = (permission) => authStore.hasPermission(permission);

    const users = ref([]);
    const roles = ref([]);
    const roleFilter = ref('');
    const staffSearch = ref('');
    const modalOpen = ref(false);
    const isEditing = ref(false);
    const editingId = ref(null);

    const filteredUsers = computed(() => {
      const q = staffSearch.value.trim().toLowerCase();
      return users.value.filter(u => {
        const roleMatch = !roleFilter.value || u.role?.id === roleFilter.value || u.role_id === roleFilter.value;
        if (!roleMatch) return false;
        if (!q) return true;
        return (
          (u.name || '').toLowerCase().includes(q) ||
          (u.email || '').toLowerCase().includes(q) ||
          (u.department || '').toLowerCase().includes(q) ||
          (u.designation || '').toLowerCase().includes(q)
        );
      });
    });

    const driverStaffCount = computed(() => users.value.filter(u => u.role?.slug === 'driver').length);
    const opsStaffCount = computed(() => users.value.length - driverStaffCount.value);
    const totalMonthlyPayroll = computed(() =>
      users.value.reduce((sum, u) => sum + Number(u.monthly_salary || 0), 0)
    );

    const form = ref({
      name: '',
      email: '',
      password: '',
      role_id: '',
      department: '',
      designation: '',
      phone: '',
      monthly_salary: 0
    });

    const fetchData = async () => {
      try {
        const uRes = await axios.get('/users', { params: { per_page: 100 } });
        users.value = uRes.data.data;

        const rRes = await axios.get('/roles');
        roles.value = rRes.data.data;
      } catch (err) {
        console.error('Error fetching settings logs:', err);
      }
    };

    const openUserModal = (user = null) => {
      if (user) {
        isEditing.value = true;
        editingId.value = user.id;
        form.value = {
          name: user.name,
          email: user.email,
          password: '',
          role_id: user.role?.id || '',
          department: user.department || '',
          designation: user.designation || '',
          phone: user.phone || '',
          monthly_salary: user.monthly_salary || 0
        };
      } else {
        isEditing.value = false;
        editingId.value = null;
        form.value = {
          name: '',
          email: '',
          password: '',
          role_id: '',
          department: '',
          designation: '',
          phone: '',
          monthly_salary: 0
        };
      }
      modalOpen.value = true;
    };

    const submitForm = async () => {
      try {
        if (isEditing.value) {
          await axios.put(`/users/${editingId.value}`, form.value);
          authStore.showToast('User account updated.', 'success');
        } else {
          await axios.post('/users', form.value);
          authStore.showToast('User account created.', 'success');
        }
        modalOpen.value = false;
        fetchData();
      } catch (err) {
        authStore.showToast('Failed to save user details.', 'error');
      }
    };

    const deleteUser = (id) => {
      authStore.showConfirm(
        'Delete User Account',
        'Are you sure you want to permanently delete this user account?',
        async () => {
          try {
            await axios.delete(`/users/${id}`);
            authStore.showToast('User account deleted.', 'success');
            fetchData();
          } catch (err) {
            authStore.showToast('Failed to delete user account.', 'error');
          }
        }
      );
    };

    onMounted(() => {
      fetchData();
    });

    return {
      users,
      roles,
      roleFilter,
      staffSearch,
      filteredUsers,
      opsStaffCount,
      driverStaffCount,
      totalMonthlyPayroll,
      modalOpen,
      isEditing,
      form,
      hasPermission,
      openUserModal,
      submitForm,
      deleteUser
    };
  }
}
</script>
