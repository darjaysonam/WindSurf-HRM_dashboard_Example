// frontend/src/assets/js/app.js
/*
  Frontend logic for the International HRM Dashboard.
*/

// Auth check: Redirect to login if no token found
const token = localStorage.getItem('token');
let currentUser = null;

if (!token) {
  window.location.href = '/login';
}

// Helper to load JSON translation files
async function loadTranslations(lang) {
  const resp = await fetch(`assets/i18n/${lang}.json`);
  return resp.ok ? resp.json() : {};
}

let translations = {};
let currentLang = 'en';

// Apply translations to elements with data-i18n attribute
function applyTranslations() {
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (translations[key]) {
      el.textContent = translations[key];
    }
  });
}

// Language toggle UI
const langEn = document.getElementById('lang-en');
if (langEn) langEn.addEventListener('click', () => switchLang('en'));
const langFr = document.getElementById('lang-fr');
if (langFr) langFr.addEventListener('click', () => switchLang('fr'));

async function switchLang(lang) {
  currentLang = lang;
  translations = await loadTranslations(lang);
  applyTranslations();
  // Update active button style
  document.querySelectorAll('.lang-btn').forEach(btn => btn.classList.toggle('active', btn.id === `lang-${lang}`));
}

// Fetch KPI data and update UI
async function loadKPIs() {
  const base = '/analytics';
  const headers = { 'Authorization': `Bearer ${token}` };

  try {
    const [presentRes, pendingRes] = await Promise.all([
      fetch(`${base}/present_today`, { headers }).then(r => r.json()),
      fetch(`${base}/pending_leaves`, { headers }).then(r => r.json())
    ]);

    const presentVal = document.getElementById('present-value');
    if (presentVal) presentVal.textContent = presentRes.present ?? 0;

    const pendingVal = document.getElementById('pending-value');
    if (pendingVal) pendingVal.textContent = pendingRes.pending ?? 0;

  } catch (err) {
    console.error('Failed to load KPIs', err);
  }
}

// Load employee table (basic list)
async function loadEmployees() {
  // Ensure table is visible (backend handles data security)
  const tableSection = document.getElementById('employee-table');
  if (tableSection) tableSection.style.display = 'block';

  const resp = await fetch('/employees', {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  if (resp.status === 403) {
    if (tableSection) tableSection.style.display = 'block';
    const tbody = document.getElementById('employee-body');
    if (tbody) tbody.innerHTML = '<tr><td colspan="5" style="color:red; text-align:center;">Access Denied: You do not have HR/Admin permissions.</td></tr>';
    return;
  }
  if (!resp.ok) {
    if (tableSection) tableSection.style.display = 'none';
    return;
  }
  const data = await resp.json();
  window.currentEmployeeList = data.employees; // Store for modal access

  const tbody = document.getElementById('employee-body');
  if (tbody) {
    tbody.innerHTML = '';
    data.employees.forEach((emp, index) => {
      const tr = document.createElement('tr');
      // Attributes: Name, Email, Phone Number, Date of Joing Service, CID No.
      tr.innerHTML = `
        <td style="font-weight: 500;">
            ${emp.name} 
            <button onclick="viewEmployee(${index})" class="btn-sm" style="padding:2px 6px; font-size:0.7rem; margin-left:8px;" title="View Details">View</button>
        </td>
        <td>${emp.email || '-'}</td>
        <td>${emp.phone_number || '-'}</td>
        <td>${emp.join_date || '-'}</td>
        <td>${emp.cid_no || '-'}</td>
        <td style="font-size: 0.85em;">${emp.leave_balance || '-'}</td>
      `;
      tbody.appendChild(tr);
    });
  }
}

window.viewEmployee = function (index) {
  const emp = window.currentEmployeeList[index];
  if (!emp) return;

  const content = document.getElementById('emp-details-content');
  if (content) {
    content.innerHTML = `
            <div style="display: grid; gap: 10px;">
                <div><label style="color:#888;">Name:</label> <b>${emp.name}</b></div>
                <div><label style="color:#888;">Email:</label> ${emp.email}</div>
                <div><label style="color:#888;">Phone:</label> ${emp.phone_number || '-'}</div>
                <div><label style="color:#888;">CID No:</label> ${emp.cid_no || '-'}</div>
                <div><label style="color:#888;">Position:</label> ${emp.position || '-'}</div>
                <div><label style="color:#888;">Date Joined:</label> ${emp.join_date || '-'}</div>
                <div><label style="color:#888;">Nationality:</label> ${emp.nationality || '-'}</div>
                <div><label style="color:#888;">Performance:</label> ${emp.performance_score || '-'}</div>
            </div>
        `;
  }
  const modal = document.getElementById('emp-details-modal');
  if (modal) modal.style.display = 'block';
};

// Load Registered Users - REMOVED MERGED INTO EMPLOYEES
// async function loadRegisteredUsers() { ... }

// Load Leaves
async function loadLeaves() {
  const resp = await fetch('/leave', {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  if (!resp.ok) return;
  const leaves = await resp.json();
  const tbody = document.getElementById('leave-body');
  if (!tbody) return;
  tbody.innerHTML = '';

  loadLeaveBalance(); // Update stats


  const authorized = currentUser && (
    ['admin', 'manager'].includes(currentUser.role) ||
    ['hr@cfrbhutan.com', 'admin@cfrbhutan.com', 'hr@cfrbhutan', 'admin@cfrbhutan'].includes((currentUser.email || '').toLowerCase())
  );

  leaves.forEach(l => {
    const tr = document.createElement('tr');

    let actions = '';
    if (authorized && l.status === 'pending') {
      actions = `
        <button class="approve-btn" onclick="updateLeaveStatus(${l.id}, 'approved')" style="background:#2ecc71; color:white; border:none; padding:5px 10px; border-radius:4px; cursor:pointer; margin-right:5px;">Approve</button>
        <button class="reject-btn" onclick="updateLeaveStatus(${l.id}, 'rejected')" style="background:#e74c3c; color:white; border:none; padding:5px 10px; border-radius:4px; cursor:pointer;">Reject</button>
      `;
    }

    tr.innerHTML = `
      <td>${l.user || l.type}</td>
      <td>${l.start_date} to ${l.end_date}</td>
      <td>
        <span class="status ${l.status}">${l.status}</span>
        <div style="margin-top:5px;">${actions}</div>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

async function updateLeaveStatus(id, status) {
  try {
    const res = await fetch(`/leave/${id}/status`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ status })
    });
    if (res.ok) {
      alert(`Leave ${status}`);
      loadLeaves();
    } else {
      const data = await res.json();
      alert(data.msg || 'Error updating status');
    }
  } catch (err) {
    console.error(err);
  }
}

// Load Attendance
async function loadAttendance() {
  const resp = await fetch('/attendance', {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  if (!resp.ok) return;
  const recs = await resp.json();
  const tbody = document.getElementById('attendance-body');
  if (tbody) {
    tbody.innerHTML = '';
    recs.forEach(r => {
      const tr = document.createElement('tr');
      const inTime = r.check_in ? new Date(r.check_in).toLocaleTimeString() : '-';
      const outTime = r.check_out ? new Date(r.check_out).toLocaleTimeString() : '-';
      tr.innerHTML = `
        <td>${r.date}</td>
        <td>${inTime}</td>
        <td>${outTime}</td>
        <td>${r.status}</td>
      `;
      tbody.appendChild(tr);
    });
  }
}

function setupLeaveModal() {
  const modal = document.getElementById('leave-modal');
  const btn = document.getElementById('request-leave-btn');
  const close = document.querySelector('.close-leave-modal');

  if (btn) {
    btn.onclick = () => {
      modal.style.display = 'block';
      // Restrict dates to current date onwards
      const today = new Date().toISOString().split('T')[0];
      const startInput = document.getElementById('start-date');
      const endInput = document.getElementById('end-date');
      if (startInput) startInput.min = today;
      if (endInput) endInput.min = today;
    };
  }
  if (close) close.onclick = () => modal.style.display = 'none';

  // Also close when clicking outside
  window.addEventListener('click', (e) => {
    if (e.target == modal) modal.style.display = 'none';
  });

  const form = document.getElementById('leave-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const subject = document.getElementById('leave-subject').value;
      const type = document.getElementById('leave-type').value;
      const start = document.getElementById('start-date').value;
      const end = document.getElementById('end-date').value;
      const reason = document.getElementById('leave-reason').value;

      try {
        const res = await fetch('/leave', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ subject, leave_type: type, start_date: start, end_date: end, reason })
        });
        const data = await res.json();
        if (res.ok) {
          alert('Leave requested');
          modal.style.display = 'none';
          loadLeaves();
        } else {
          alert(data.msg || 'Error');
        }
      } catch (err) {
        console.error(err);
      }
    });
  }
}

// User Info & Profile Management
async function loadUserInfo() {
  console.log('Loading user info...');
  try {
    const res = await fetch('/auth/me', {
      headers: { 'Authorization': `Bearer ${token}` }
    });

    // If token is invalid/expired, force re‑login
    if (res.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      window.location.href = '/login';
      return;
    }

    const welcomeMsg = document.getElementById('welcome-msg');
    const userInfo = document.getElementById('user-info');

    if (res.ok) {
      currentUser = await res.json(); // Store global
      if (welcomeMsg && userInfo) {
        welcomeMsg.textContent = `Welcome, ${currentUser.username}`;
        // pre‑fill modal fields
        const pUser = document.getElementById('p-username');
        const pEmail = document.getElementById('p-email');
        if (pUser) pUser.value = currentUser.username;
        if (pEmail) pEmail.value = currentUser.email;
        if (currentUser.name && document.getElementById('p-name')) document.getElementById('p-name').value = currentUser.name;
        if (currentUser.phone_number && document.getElementById('p-phone')) document.getElementById('p-phone').value = currentUser.phone_number;
        if (currentUser.cid_no && document.getElementById('p-cid')) document.getElementById('p-cid').value = currentUser.cid_no;
        if (currentUser.join_date && document.getElementById('p-joined')) document.getElementById('p-joined').value = currentUser.join_date;
        userInfo.style.display = 'flex';

        // Toggle KPI visibility
        const kpiContainer = document.getElementById('kpi-container');
        if (kpiContainer) {
          const authorized = ['admin', 'manager'].includes(currentUser.role) ||
            ['hr@cfrbhutan.com', 'admin@cfrbhutan.com', 'hr@cfrbhutan', 'admin@cfrbhutan'].includes((currentUser.email || '').toLowerCase());

          if (authorized) {
            kpiContainer.style.display = 'grid';
            loadKPIs();
          } else {
            kpiContainer.style.display = 'none';
          }
        }

        // Refresh leaves to show buttons if authorized
        loadLeaves();
      }
    } else {
      console.warn('User info request returned', res.status);
      if (welcomeMsg) welcomeMsg.textContent = 'Welcome';
      if (userInfo) userInfo.style.display = 'flex';
    }
  } catch (err) {
    console.error('Failed to load user info', err);
    const welcomeMsg = document.getElementById('welcome-msg');
    const userInfo = document.getElementById('user-info');
    if (welcomeMsg) welcomeMsg.textContent = 'Welcome';
    if (userInfo) userInfo.style.display = 'flex';
  }
}

function setupAttendanceListeners() {
  const inBtn = document.getElementById('checkin-btn');
  const outBtn = document.getElementById('checkout-btn');

  if (inBtn) {
    inBtn.addEventListener('click', async () => {
      try {
        const res = await fetch('/attendance/checkin', {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await res.json();
        alert(data.msg);
        if (res.ok) loadAttendance();
      } catch (e) { console.error(e); }
    });
  }

  if (outBtn) {
    outBtn.addEventListener('click', async () => {
      try {
        const res = await fetch('/attendance/checkout', {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await res.json();
        alert(data.msg);
        if (res.ok) loadAttendance();
      } catch (e) { console.error(e); }
    });
  }
}

function setupEventListeners() {
  // Logout
  const logoutBtn = document.getElementById('logout-btn');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', () => {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      window.location.href = '/';
    });
  }

  // Modal Handling
  // Modal Handling
  const modal = document.getElementById('profile-modal');
  const empModal = document.getElementById('emp-details-modal');
  const btn = document.getElementById('profile-btn');
  const close = document.querySelector('.close-modal');
  const closeEmp = document.querySelector('.close-emp-modal');

  if (btn) btn.onclick = () => modal.style.display = 'block';
  if (close) close.onclick = () => modal.style.display = 'none';
  if (closeEmp) closeEmp.onclick = () => empModal.style.display = 'none';

  window.addEventListener('click', (e) => {
    if (e.target == modal) modal.style.display = 'none';
    if (e.target == empModal) empModal.style.display = 'none';
  });

  // Profile Update
  const pForm = document.getElementById('profile-form');
  if (pForm) {
    pForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = document.getElementById('p-name')?.value;
      const phone = document.getElementById('p-phone')?.value;
      const cid = document.getElementById('p-cid')?.value;
      const joined = document.getElementById('p-joined')?.value;

      const payload = {
        name,
        phone_number: phone,
        cid_no: cid,
        join_date: joined
      };

      try {
        const res = await fetch('/auth/me', {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (res.ok) {
          alert('Profile updated successfully!');
          modal.style.display = 'none';
          loadUserInfo(); // Refresh display
          loadEmployees(); // Update employee table
        } else {
          alert(data.msg || 'Update failed');
        }
      } catch (err) {
        console.error('Update error:', err);
        alert('An error occurred while updating profile.');
      }
    });
  }

  setupAttendanceListeners();
}

// Initialise app on DOM ready
window.addEventListener('DOMContentLoaded', async () => {
  await switchLang('en'); // default language
  await loadUserInfo();
  // await loadKPIs(); // moved to loadUserInfo
  await loadEmployees();
  // await loadRegisteredUsers();
  await loadLeaves();
  await loadAttendance();
  setupEventListeners();
  setupLeaveModal();
});
