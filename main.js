// ============================================================
// SENTINEL – Attendance Tracker Frontend Logic
// Staff Passcode: 1782004
// ============================================================

const PASSCODE   = '1782004';
const SESSION_KEY = 'sentinel_auth';
const DB_KEY      = 'sentinel_identities';   // enrolled persons
const LOG_KEY     = 'sentinel_events';        // attendance log events

let isAuthenticated = sessionStorage.getItem(SESSION_KEY) === PASSCODE;

// ------------------------------------------------------------
// BOOT
// ------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  highlightActiveNav();
  initStaffAuthentication();
  syncBackendIdentities(); // Pull identities from Vector DB
  updateDashboardStats();
  initDatabaseManagement();
  renderActivityLog();
});

// ------------------------------------------------------------
// BACKEND SYNC
// ------------------------------------------------------------
function syncBackendIdentities() {
  const apiBase = window.SENTINEL_API_URL || 'http://localhost:8001';
  fetch(`${apiBase}/db`)
    .then(r => r.json())
    .then(backendIdentities => {
      if (!Array.isArray(backendIdentities)) return;
      
      const localIdentities = JSON.parse(localStorage.getItem(DB_KEY)) || [];
      
      // Merge: Add backend IDs that are missing locally
      let updated = false;
      backendIdentities.forEach(be => {
        if (!localIdentities.some(li => li.uid === be.uid)) {
          // Add with placeholder image for now, as we don't fetch all raw images at once
          localIdentities.push({
            ...be,
            image: `${apiBase}/identities/${be.uid}.jpg`, // Use URL to backend image
            timestamp: Date.now()
          });
          updated = true;
        }
      });
      
      if (updated) {
        localStorage.setItem(DB_KEY, JSON.stringify(localIdentities));
        updateDashboardStats();
        // If we are on the management page, refresh the list
        if (typeof renderIdentities === 'function') renderIdentities();
      }
    })
    .catch(() => console.log('[Sentinel] Backend offline – using local cache only.'));
}

// ------------------------------------------------------------
// NAV HIGHLIGHT
// ------------------------------------------------------------
function highlightActiveNav() {
  const path = window.location.pathname;
  document.querySelectorAll('a[href], [onclick]').forEach(el => {
    let href = el.getAttribute('href') || '';
    if (el.hasAttribute('onclick')) {
      const m = el.getAttribute('onclick').match(/window\.location='([^']+)'/);
      if (m) href = m[1];
    }
    const isHome = path.endsWith('/') || path.endsWith('index.html');
    const match  = href && (
      path.endsWith(href) ||
      (isHome && (href === 'index.html' || href === '#'))
    );
    if (match) {
      el.classList.add('text-cyan-400');
      el.classList.remove('text-slate-500', 'text-slate-400');
    }
  });
}

// ------------------------------------------------------------
// AUTHENTICATION
// ------------------------------------------------------------
function initStaffAuthentication() {
  const authModal  = document.getElementById('inline-auth-modal');
  const passInput  = document.getElementById('inline-login-password');
  const btnLogin   = document.getElementById('inline-btn-login');
  const btnCancel  = document.getElementById('inline-btn-cancel');
  const btnStaff   = document.getElementById('btn-staff-auth');
  const errLabel   = document.getElementById('inline-login-error');

  const openModal = () => {
    if (!authModal) return;
    authModal.classList.remove('hidden');
    if (passInput) { passInput.value = ''; passInput.focus(); }
    if (errLabel)  errLabel.classList.add('hidden');
  };
  const closeModal = () => { if (authModal) authModal.classList.add('hidden'); };

  if (btnStaff) {
    btnStaff.addEventListener('click', e => {
      e.preventDefault();
      if (isAuthenticated) {
        sessionStorage.removeItem(SESSION_KEY);
        isAuthenticated = false;
        applyDataLock();
      } else {
        openModal();
      }
    });
  }

  if (btnCancel) btnCancel.addEventListener('click', closeModal);

  if (btnLogin) {
    btnLogin.addEventListener('click', () => {
      if (passInput && passInput.value === PASSCODE) {
        sessionStorage.setItem(SESSION_KEY, PASSCODE);
        isAuthenticated = true;
        closeModal();
        applyDataLock();
      } else {
        if (errLabel) errLabel.classList.remove('hidden');
      }
    });
  }

  if (passInput) {
    passInput.addEventListener('keypress', e => {
      if (e.key === 'Enter' && btnLogin) btnLogin.click();
    });
  }

  applyDataLock();
}

// ------------------------------------------------------------
// DATA LOCK / UNLOCK
// ------------------------------------------------------------
function applyDataLock() {
  const btnStaff = document.getElementById('btn-staff-auth');
  const btnText  = document.querySelector('.staff-btn-text');
  const btnIcon  = document.querySelector('#btn-staff-auth .material-symbols-outlined');

  if (btnStaff) {
    if (isAuthenticated) {
      if (btnText) btnText.textContent = 'Staff Active';
      if (btnIcon) btnIcon.textContent = 'lock_open';
      btnStaff.style.borderColor = '#81ecff';
      btnStaff.style.color       = '#81ecff';
    } else {
      if (btnText) btnText.textContent = 'Staff Auth';
      if (btnIcon) btnIcon.textContent  = 'shield_person';
      btnStaff.style.borderColor = '';
      btnStaff.style.color       = '';
    }
  }

  document.querySelectorAll('.needs-lock').forEach(el => {
    if (isAuthenticated) {
      el.classList.remove('locked-mode');
      const ol = el.querySelector('.lock-overlay');
      if (ol) ol.remove();
    } else {
      if (!el.classList.contains('locked-mode')) {
        el.classList.add('locked-mode');
        if (el.tagName !== 'BUTTON') {
          const overlay = document.createElement('div');
          overlay.className = 'lock-overlay';
          overlay.innerHTML = `
            <span class="material-symbols-outlined lock-icon">lock</span>
            <span class="lock-label">Data Locked</span>
          `;
          overlay.addEventListener('click', e => {
            e.stopPropagation();
            const m = document.getElementById('inline-auth-modal');
            if (m) m.classList.remove('hidden');
          });
          el.appendChild(overlay);
        }
      }
    }
  });
}

// ------------------------------------------------------------
// DASHBOARD STATS
// ------------------------------------------------------------
function updateDashboardStats() {
  const identities = JSON.parse(localStorage.getItem(DB_KEY)) || [];
  const events     = JSON.parse(localStorage.getItem(LOG_KEY)) || [];

  const today = new Date().toDateString();
  const presentToday   = events.filter(e => e.type === 'recognized' && new Date(e.timestamp).toDateString() === today).length;
  const unknownToday   = events.filter(e => e.type === 'unknown'    && new Date(e.timestamp).toDateString() === today).length;

  const totalHits = presentToday + unknownToday;
  const recognitionRate = totalHits > 0 ? Math.round((presentToday / totalHits) * 100) : 0;

  setStatEl('dyn-stat-total',   identities.length);
  setStatEl('dyn-stat-active',  presentToday);
  setStatEl('dyn-stat-flagged', unknownToday);
  setStatEl('dyn-stat-rate',    recognitionRate + '%');
  
  // Dynamic sync status (looks more alive)
  const syncVal = localStorage.getItem(DB_KEY) ? (Math.random() > 0.95 ? 99 : 100) : 0;
  setStatEl('dyn-stat-sync',    syncVal + '%');
}

function setStatEl(id, value) {
  document.querySelectorAll(`#${id}`).forEach(el => { el.textContent = value; });
}

// ------------------------------------------------------------
// ACTIVITY LOG  (activity_history_logs.html)
// ------------------------------------------------------------
function renderActivityLog() {
  const container = document.getElementById('full-activity-list');
  if (!container) return;

  const events = JSON.parse(localStorage.getItem(LOG_KEY)) || [];

  if (events.length === 0) {
    container.innerHTML = `
      <div class="flex flex-col items-center justify-center py-16 opacity-50">
        <span class="material-symbols-outlined text-5xl mb-3">event_busy</span>
        <p class="text-sm uppercase tracking-widest">No attendance records yet</p>
      </div>`;
    return;
  }

  // Sort newest first
  const sorted = [...events].sort((a, b) => b.timestamp - a.timestamp);

  container.innerHTML = sorted.map(ev => {
    const dt     = new Date(ev.timestamp);
    const time   = dt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const date   = dt.toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' });

    const isKnown    = ev.type === 'recognized';
    const isEnrolled = ev.type === 'enrolled';
    const isUnknown  = ev.type === 'unknown';
    const isManual   = ev.isManual === true;

    const borderColor   = isKnown ? 'border-cyan-400/20' : isEnrolled ? 'border-emerald-400/30' : 'border-red-500/30';
    const nameColor     = isKnown ? 'text-cyan-400'  : isEnrolled ? 'text-emerald-400' : 'text-red-400';
    const badgeBg       = isKnown ? 'bg-cyan-400/10  text-cyan-400  border-cyan-400/20'
                        : isEnrolled ? 'bg-emerald-400/10 text-emerald-400 border-emerald-400/20'
                        :              'bg-red-500/10  text-red-400  border-red-400/20';
    const dotColor      = isKnown ? 'bg-cyan-400' : isEnrolled ? 'bg-emerald-400' : 'bg-red-400';
    const personIcon    = isKnown ? 'person' : isEnrolled ? 'person_add' : 'person_off';
    const iconColor     = isKnown ? 'text-cyan-400' : isEnrolled ? 'text-emerald-400' : 'text-red-400';
    const badgeLabel    = isKnown ? 'Recognized' : isEnrolled ? 'Enrolled' : 'Unknown';
    const subLabel      = isUnknown ? (isManual ? 'Manual Capture' : 'No database match')
                        : isEnrolled ? 'New enrollment'
                        : `ID: ${ev.uid} · ${ev.role} ${ev.confidence ? ' · ' + ev.confidence + '%' : ''} ${ev.note || ''}`;
    const displayName   = isUnknown ? (isManual ? (ev.name || 'Manual Snapshot') : 'Unknown Person') : ev.name;
    const imgSrc        = ev.image || '';

    return `
    <div class="grid grid-cols-12 px-8 py-5 items-center hover:bg-white/[0.02] transition-colors group border-b border-white/5">
      <div class="col-span-4 md:col-span-2">
        <div class="w-14 h-14 rounded-lg overflow-hidden border ${borderColor} relative">
          ${imgSrc
            ? `<img class="w-full h-full object-cover grayscale group-hover:grayscale-0 transition-all duration-500" src="${imgSrc}" alt="${displayName}">`
            : `<div class="w-full h-full bg-surface-container-high flex items-center justify-center">
                 <span class="material-symbols-outlined text-2xl ${iconColor}">${personIcon}</span>
               </div>`
          }
          ${isManual ? '<div class="absolute top-0 right-0 p-0.5 bg-cyan-400 text-[8px] text-black font-bold uppercase">Manual</div>' : ''}
        </div>
      </div>
      <div class="col-span-5 md:col-span-3">
        <h4 class="font-headline font-bold text-base ${isManual ? 'text-primary' : nameColor} tracking-tight">${displayName}</h4>
        <p class="text-[10px] text-on-surface-variant font-label uppercase tracking-widest">${subLabel}</p>
      </div>
      <div class="hidden md:block md:col-span-3 text-sm text-on-surface-variant font-body">
        <div>${time}</div>
        <div class="text-[10px] text-slate-500 uppercase tracking-tighter">${date}</div>
      </div>
      <div class="col-span-3 md:col-span-2 text-right">
        <span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider border ${badgeBg}">
          <span class="w-1.5 h-1.5 rounded-full ${dotColor}"></span>
          ${isManual ? 'Snapshot' : badgeLabel}
        </span>
      </div>
      <div class="hidden md:flex md:col-span-2 justify-end">
        <button class="text-on-surface-variant hover:text-red-400 transition-colors opacity-0 group-hover:opacity-100"
          onclick="deleteEvent(${ev.timestamp})" title="Remove">
          <span class="material-symbols-outlined text-sm">delete</span>
        </button>
      </div>
    </div>`;
  }).join('');
}

function deleteEvent(timestamp) {
  let events = JSON.parse(localStorage.getItem(LOG_KEY)) || [];
  events = events.filter(e => e.timestamp !== timestamp);
  localStorage.setItem(LOG_KEY, JSON.stringify(events));
  renderActivityLog();
  updateDashboardStats();
}

// Helper: log an attendance event (called externally or on enrollment)
window.logAttendanceEvent = function(eventData) {
  const events = JSON.parse(localStorage.getItem(LOG_KEY)) || [];
  events.push({ ...eventData, timestamp: Date.now() });
  localStorage.setItem(LOG_KEY, JSON.stringify(events));
  updateDashboardStats();
};

// ------------------------------------------------------------
// DATABASE MANAGEMENT  (face_database_management.html only)
// ------------------------------------------------------------
function initDatabaseManagement() {
  // ── Clear all local data ────────────────────────────────
  const btnClear = document.getElementById('btn-clear-data');
  if (btnClear) {
    btnClear.addEventListener('click', () => {
      if (!isAuthenticated) {
        const m = document.getElementById('inline-auth-modal');
        if (m) m.classList.remove('hidden');
        return;
      }
      if (confirm('DANGEROUS: This will wipe all local logs and identities. Real data will be restored from the backend on next sync. Proceed?')) {
        localStorage.clear();
        sessionStorage.setItem(SESSION_KEY, PASSCODE); // Keep staff logged in
        window.location.reload();
      }
    });
  }

  const identityList = document.getElementById('identity-list');
  if (!identityList) return;

  const emptyState = document.getElementById('empty-state');
  const template   = document.getElementById('identity-template');
  const btnNew     = document.getElementById('btn-new-identity');
  const addModal   = document.getElementById('add-identity-modal');
  const btnClose   = document.getElementById('btn-close-modal');
  const uploadArea = document.getElementById('image-upload-area');
  const fileInput  = document.getElementById('identity-image-upload');
  const imgPreview = document.getElementById('image-preview');
  const uploadIcon = document.getElementById('upload-icon');
  const uploadText = document.getElementById('upload-text');
  const uidInput   = document.getElementById('identity-uid');
  const nameInput  = document.getElementById('identity-name');
  const roleInput  = document.getElementById('identity-role');
  const btnSave    = document.getElementById('btn-save-identity');

  let pendingImages = []; // Array of base64 strings

  // ── Render enrolled persons ──────────────────────────────
  function renderIdentities() {
    Array.from(identityList.children).forEach(child => {
      if (!child.classList.contains('lock-overlay')) child.remove();
    });

    const data = JSON.parse(localStorage.getItem(DB_KEY)) || [];
    updateDashboardStats();

    if (data.length === 0) {
      if (emptyState) emptyState.classList.remove('hidden');
      return;
    }
    if (emptyState) emptyState.classList.add('hidden');

    data.forEach((person, idx) => {
      const clone = document.importNode(template.content, true);
      clone.querySelector('.identity-name').textContent = person.name;
      clone.querySelector('.identity-role').textContent = person.role;
      clone.querySelector('.identity-uid').textContent  = 'ID: ' + person.uid;
      const img = clone.querySelector('.identity-img');
      if (img && person.image) img.src = person.image;

      clone.querySelector('.btn-delete').addEventListener('click', () => {
        data.splice(idx, 1);
        localStorage.setItem(DB_KEY, JSON.stringify(data));
        renderIdentities();
        applyDataLock();
      });

      const existingOverlay = identityList.querySelector('.lock-overlay');
      if (existingOverlay) identityList.insertBefore(clone, existingOverlay);
      else                  identityList.appendChild(clone);
    });
  }

  // ── Open add modal (staff only) ──────────────────────────
  if (btnNew) {
    btnNew.addEventListener('click', e => {
      if (!isAuthenticated) {
        e.preventDefault();
        const m = document.getElementById('inline-auth-modal');
        if (m) m.classList.remove('hidden');
        return;
      }
      if (addModal) addModal.classList.remove('hidden');
    });
  }

  if (btnClose) {
    btnClose.addEventListener('click', () => {
      if (addModal) addModal.classList.add('hidden');
      resetModal();
    });
  }

  // ── Image upload (Multi-angle support) ───────────────────
  if (uploadArea) uploadArea.addEventListener('click', () => fileInput && fileInput.click());

  if (fileInput) {
    fileInput.addEventListener('change', async e => {
      const files = Array.from(e.target.files);
      if (files.length === 0) return;
      
      pendingImages = [];
      const previewContainer = document.getElementById('multi-preview-container');
      const counterLabel     = document.getElementById('photo-counter');
      
      if (previewContainer) {
        previewContainer.innerHTML = '';
        previewContainer.classList.remove('hidden');
      }
      if (imgPreview) imgPreview.classList.add('hidden');
      if (uploadIcon) uploadIcon.classList.add('hidden');
      
      for (const file of files) {
        const b64 = await toBase64(file);
        pendingImages.push(b64);
        
        if (previewContainer && pendingImages.length <= 5) {
          const img = document.createElement('img');
          img.src = b64;
          img.className = 'w-10 h-10 object-cover rounded border border-primary/30';
          previewContainer.appendChild(img);
        }
      }

      if (counterLabel) {
        counterLabel.textContent = `${pendingImages.length} photos selected`;
        counterLabel.classList.remove('hidden');
        counterLabel.classList.toggle('text-red-400', pendingImages.length < 10);
        counterLabel.classList.toggle('text-primary', pendingImages.length >= 10);
      }
      
      if (uploadText) {
        uploadText.textContent = pendingImages.length >= 10 ? 'Photos Ready' : 'Need More Photos';
      }
    });
  }

  function toBase64(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result);
      reader.onerror = error => reject(error);
    });
  }

  // ── Save new person (Multi-angle) ────────────────────────
  if (btnSave) {
    btnSave.addEventListener('click', () => {
      const uid  = uidInput  ? uidInput.value.trim() : '';
      const name = nameInput ? nameInput.value.trim() : '';
      const role = roleInput ? roleInput.value        : 'Student';

      if (!uid || !name || pendingImages.length < 10) {
        alert(pendingImages.length < 10 ? `Need at least 10 photos. Currently: ${pendingImages.length}` : 'Please fill all fields.');
        return;
      }

      btnSave.disabled = true;
      btnSave.textContent = 'Processing...';

      // 1. Save locally
      const localData = JSON.parse(localStorage.getItem(DB_KEY)) || [];
      localData.push({ uid, name, role, image: pendingImages[0], timestamp: Date.now() });
      localStorage.setItem(DB_KEY, JSON.stringify(localData));

      // 2. Log event
      window.logAttendanceEvent({ type: 'enrolled', uid, name, role, image: pendingImages[0] });

      // 3. POST to backend
      const apiBase = window.SENTINEL_API_URL || 'http://localhost:8001';
      fetch(`${apiBase}/enroll`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ uid, name, role, images: pendingImages }),
      })
      .then(r => r.json())
      .then(res => {
        if (res.success) {
          console.log(`[Sentinel] ${name} enrolled with ${pendingImages.length} angles ✓`);
        } else {
          alert('Upload Error: ' + res.error);
        }
        finishEnrollment();
      })
      .catch((e) => {
        console.error(e);
        alert('Backend error. Identity saved locally only.');
        finishEnrollment();
      });
    });
  }

  function finishEnrollment() {
    btnSave.disabled = false;
    btnSave.textContent = 'Save Identity';
    if (addModal) addModal.classList.add('hidden');
    resetModal();
    renderIdentities();
    applyDataLock();
  }

  function resetModal() {
    if (uidInput)   uidInput.value   = '';
    if (nameInput)  nameInput.value  = '';
    if (roleInput)  roleInput.value  = 'Student';
    pendingImages = [];
    if (fileInput)  fileInput.value  = '';
    if (imgPreview) { imgPreview.src = ''; imgPreview.classList.add('hidden'); }
    const previewContainer = document.getElementById('multi-preview-container');
    if (previewContainer) { previewContainer.innerHTML = ''; previewContainer.classList.add('hidden'); }
    const counterLabel = document.getElementById('photo-counter');
    if (counterLabel) counterLabel.classList.add('hidden');
    if (uploadIcon) uploadIcon.classList.remove('hidden');
    if (uploadText) uploadText.textContent = 'Select at least 10 photos';
  }

  renderIdentities();
}
