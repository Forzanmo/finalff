// ============================================================
// camera.js  –  Sentinel Live Attendance Scan
// WebRTC  →  Canvas  →  FastAPI  →  Bounding boxes
// Uses "last known box" technique to eliminate perceived lag
// ============================================================

const API_BASE       = window.SENTINEL_API_URL || 'http://localhost:8001';
const FRAME_SKIP     = 3;   // Lower = more real-time, higher = less CPU
const SMOOTH_FACTOR  = 0.28; // Lower = smoother motion (0-1)
const IS_MIRRORED    = true; // Mirror the display view for users

let video, canvas, ctx;
let offscreenCanvas, offscreenCtx; // For clean AI processing (no boxes/mirror)
let lastDetections   = [];   
let smoothedDetections = []; 
let frameCount       = 0;
let isRunning        = false;
let pendingRequest   = false;
let stream           = null;

// Colour coding by identity status
const COLOURS = {
  recognized: { box: '#81ecff', text: '#060e20', bg: 'rgba(129,236,255,1)' },
  unknown:    { box: '#ff716c', text: '#060e20', bg: 'rgba(255,113,108,1)' },
};

// ── Boot ─────────────────────────────────────────────────────
export async function startCamera(videoEl, canvasEl) {
  video  = videoEl;
  canvas = canvasEl;
  ctx    = canvas.getContext('2d');

  // Shadow canvas for AI (matches video exactly, never visible)
  offscreenCanvas = document.createElement('canvas');
  offscreenCtx    = offscreenCanvas.getContext('2d');

  updateStatus('Requesting Encrypted Stream...', 'info');

  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: 'user' },
      audio: false,
    });
    video.srcObject = stream;
    await video.play();

    video.addEventListener('loadedmetadata', () => {
      const w = video.videoWidth;
      const h = video.videoHeight;
      canvas.width = w;
      canvas.height = h;
      offscreenCanvas.width = w;
      offscreenCanvas.height = h;
    });

    updateStatus('Neural Engine: Active', 'active');
    isRunning = true;
    requestAnimationFrame(drawLoop);
  } catch (err) {
    updateStatus('Access Denied', 'error');
    console.error('Camera Init Error:', err);
  }
}

export function stopCamera() {
  isRunning = false;
  if (stream) stream.getTracks().forEach(t => t.stop());
  lastDetections = [];
  smoothedDetections = [];
  updateStatus('Engine: Offline', 'info');
}

// ── Main render loop ──────────────────────────────────────────
function drawLoop() {
  if (!isRunning || !video || video.readyState !== video.HAVE_ENOUGH_DATA) {
    if (isRunning) requestAnimationFrame(drawLoop);
    return;
  }

  // 1. CAPTURE RAW (Offscreen) - This is what we send to AI
  offscreenCtx.drawImage(video, 0, 0, offscreenCanvas.width, offscreenCanvas.height);

  // 2. DRAW MIRRORED (Onscreen) - This is what the user sees
  ctx.save();
  if (IS_MIRRORED) {
    ctx.scale(-1, 1);
    ctx.translate(-canvas.width, 0);
  }
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  ctx.restore();

  // 3. Update Smooth Overlays
  updateSmoothing();
  
  if (smoothedDetections.length > 0) {
    smoothedDetections.forEach(det => drawBox(det));
  } else {
    drawScanningGrid();
  }

  // 4. Backend Cycle (Pull from Offscreen Canvas - Clean Input)
  if (frameCount++ % FRAME_SKIP === 0 && !pendingRequest) {
    const jpeg = offscreenCanvas.toDataURL('image/jpeg', 0.5);
    sendFrame(jpeg);
  }

  requestAnimationFrame(drawLoop);
}

// ── Interpolation Logic ──────────────────────────────────────
function updateSmoothing() {
  if (lastDetections.length === 0) {
    // Fade out smoothed detections gradually
    if (smoothedDetections.length > 0) {
      smoothedDetections.forEach(d => {
        d.confidence *= 0.9; // fake fade out
      });
      if (smoothedDetections[0].confidence < 0.1) smoothedDetections = [];
    }
    return;
  }

  // Match and interpolate
  lastDetections.forEach((target, i) => {
    if (!smoothedDetections[i]) {
      smoothedDetections[i] = { ...target };
      return;
    }
    
    // EMA Smoothing
    const prev = smoothedDetections[i];
    prev.top    += (target.top - prev.top) * SMOOTH_FACTOR;
    prev.right  += (target.right - prev.right) * SMOOTH_FACTOR;
    prev.bottom += (target.bottom - prev.bottom) * SMOOTH_FACTOR;
    prev.left   += (target.left - prev.left) * SMOOTH_FACTOR;
    
    // Metadata copies
    prev.name = target.name;
    prev.uid  = target.uid;
    prev.role = target.role;
    prev.confidence = target.confidence;
  });

  if (smoothedDetections.length > lastDetections.length) {
    smoothedDetections = smoothedDetections.slice(0, lastDetections.length);
  }
}

// ── Backend call ──────────────────────────────────────────────
async function sendFrame(b64) {
  pendingRequest = true;
  try {
    const res = await fetch(`${API_BASE}/recognize`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ frame: b64 }),
      signal:  AbortSignal.timeout(3000),
    });

    if (!res.ok) return;
    const data = await res.json();

    lastDetections = data.detections || [];
    updateSidePanel(lastDetections);

    lastDetections.forEach(det => {
      if (det.name !== 'Unknown') {
        throttleLogEvent(det);
      }
    });
  } catch (_) {
  } finally {
    pendingRequest = false;
  }
}

// ── Drawing helpers ───────────────────────────────────────────
function drawBox(det) {
  let { top, right, bottom, left, name, uid, role, confidence } = det;
  
  // Flip coordinates if mirroring is active
  if (IS_MIRRORED) {
    const rawLeft = left;
    left = canvas.width - right;
    right = canvas.width - rawLeft;
  }

  const w = right - left;
  const h = bottom - top;
  const col = name === 'Unknown' ? COLOURS.unknown : COLOURS.recognized;

  ctx.save();

  // Box
  ctx.strokeStyle = col.box;
  ctx.lineWidth   = 2;
  ctx.shadowColor = col.box;
  ctx.shadowBlur  = 8;
  ctx.strokeRect(left, top, w, h);

  // Corner accents
  const cs = 16;
  ctx.lineWidth = 3;
  [[left, top, 1, 1], [right, top, -1, 1], [left, bottom, 1, -1], [right, bottom, -1, -1]].forEach(([x, y, sx, sy]) => {
    ctx.beginPath();
    ctx.moveTo(x, y + sy * cs);
    ctx.lineTo(x, y);
    ctx.lineTo(x + sx * cs, y);
    ctx.stroke();
  });

  // Label background
  const label     = name === 'Unknown' ? 'Unknown' : name;
  const sub       = name === 'Unknown' ? 'No match' : `${role}  ·  ${confidence}%`;
  const fontSize  = Math.max(12, Math.min(16, w / 10));
  ctx.font        = `bold ${fontSize}px "Space Grotesk", sans-serif`;
  const labelW    = Math.max(ctx.measureText(label).width, ctx.measureText(sub).width) + 20;
  const labelH    = fontSize * 2.8;
  const lx        = left;
  const ly        = top - labelH - 4 < 0 ? bottom + 4 : top - labelH - 4;

  ctx.shadowBlur  = 0;
  ctx.fillStyle   = col.bg;
  roundRect(ctx, lx, ly, labelW, labelH, 4);
  ctx.fill();

  // Label text
  ctx.fillStyle   = col.text;
  ctx.shadowBlur  = 0;
  ctx.fillText(label, lx + 10, ly + fontSize + 2);
  ctx.font        = `${fontSize * 0.8}px "Manrope", sans-serif`;
  ctx.fillText(sub,   lx + 10, ly + fontSize * 2.2);

  ctx.restore();
}

function drawScanningGrid() {
  // Subtle animated crosshair in the centre when no detections
  const cx = canvas.width  / 2;
  const cy = canvas.height / 2;
  const sz = 40;
  const t  = Date.now() / 800;
  const alpha = 0.3 + 0.2 * Math.sin(t);

  ctx.save();
  ctx.strokeStyle = `rgba(129,236,255,${alpha})`;
  ctx.lineWidth   = 1.5;
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([sx, sy]) => {
    ctx.beginPath();
    ctx.moveTo(cx + sx * (sz + 4), cy + sy * sz);
    ctx.lineTo(cx + sx * sz,       cy + sy * sz);
    ctx.lineTo(cx + sx * sz,       cy + sy * (sz + 4));
    ctx.stroke();
  });
  ctx.restore();
}

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

// ── Side panel "Recent Detections" ───────────────────────────
function updateSidePanel(detections) {
  const panel = document.getElementById('recent-detections-list');
  if (!panel) return;

  if (detections.length === 0) return;

  detections.forEach(det => {
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const known = det.name !== 'Unknown';

    const card = document.createElement('div');
    card.className = 'flex items-center gap-3 p-3 rounded-xl bg-surface-container-low border border-transparent hover:border-primary/10 transition-colors';
    card.innerHTML = `
      <div class="w-10 h-10 rounded-lg overflow-hidden bg-surface-container-highest flex-shrink-0 flex items-center justify-center">
        <span class="material-symbols-outlined text-xl ${known ? 'text-cyan-400' : 'text-red-400'}">${known ? 'person' : 'person_off'}</span>
      </div>
      <div class="flex-1 min-w-0">
        <p class="text-sm font-bold truncate ${known ? '' : 'text-red-400'}">${known ? det.name : 'Unknown'}</p>
        <p class="text-[10px] text-on-surface-variant uppercase tracking-tighter">${time}</p>
      </div>
      <span class="material-symbols-outlined text-sm ${known ? 'text-cyan-400' : 'text-red-400'}" style="font-variation-settings:'FILL' 1;">${known ? 'verified' : 'warning'}</span>`;

    panel.prepend(card);
    // Keep panel at max 6 items
    while (panel.children.length > 6) panel.removeChild(panel.lastChild);
  });
}

// ── Status badge ──────────────────────────────────────────────
function updateStatus(text, type) {
  const el = document.getElementById('engine-status');
  if (!el) return;
  const colours = { active: 'text-cyan-400', error: 'text-red-400', info: 'text-yellow-400' };
  el.textContent = text;
  el.className   = `text-[10px] font-bold uppercase tracking-widest ${colours[type] || 'text-slate-400'}`;
}

// ── Throttled attendance logging ──────────────────────────────
const recentlyLogged = new Map();   // uid → last log timestamp

function throttleLogEvent(det) {
  const COOLDOWN = 30_000;  // only log same person once per 30 s
  const now = Date.now();
  if (recentlyLogged.has(det.uid) && now - recentlyLogged.get(det.uid) < COOLDOWN) return;
  recentlyLogged.set(det.uid, now);

  if (typeof window.logAttendanceEvent === 'function') {
    window.logAttendanceEvent({
      type:       'recognized',
      uid:        det.uid,
      name:       det.name,
      role:       det.role,
      confidence: det.confidence,
      image:      null,   // don't store frame pixel data in event log
    });
  }
}

// ── Snapshot Action ───────────────────────────────────────────
export function captureSnapshot() {
  if (!canvas) return;

  // 1. Capture the visual state (with bounding boxes)
  const imageData = canvas.toDataURL('image/jpeg', 0.7);

  // 2. Identify who is in the frame for the log
  let logData;
  if (lastDetections.length > 0) {
    // If multiple people, link the event to the first one but note total count
    const primary = lastDetections[0];
    logData = {
      type:       primary.name === 'Unknown' ? 'unknown' : 'recognized',
      uid:        primary.uid,
      name:       primary.name,
      role:       primary.role,
      confidence: primary.confidence,
      image:      imageData,
      isManual:   true, // Mark as manual snapshot
      note:       lastDetections.length > 1 ? `+${lastDetections.length - 1} others` : ''
    };
  } else {
    logData = {
      type:     'unknown',
      name:     'Manual Snapshot',
      image:    imageData,
      isManual: true
    };
  }

  // 3. Save to Activity Log via main.js global helper
  if (typeof window.logAttendanceEvent === 'function') {
    window.logAttendanceEvent(logData);
    updateStatus('Snapshot saved to log', 'info');
  }

  // 4. Save to persistent Snapshot Gallery (Optional DB)
  const SNAP_DB = 'sentinel_snapshots';
  const snaps = JSON.parse(localStorage.getItem(SNAP_DB)) || [];
  snaps.unshift({
    timestamp: Date.now(),
    image: imageData,
    detections: lastDetections
  });
  // Keep last 20 snapshots to avoid localStorage bloat
  localStorage.setItem(SNAP_DB, JSON.stringify(snaps.slice(0, 20)));

  // Subtle visual feedback
  canvas.style.filter = 'brightness(2) contrast(1.2)';
  setTimeout(() => { canvas.style.filter = ''; }, 100);
}
