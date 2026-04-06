import re

fname = 'live_feed_recognition.html'
with open(fname, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add id="btn-snapshot" to Take Snapshot button
content = content.replace(
    '<button class="flex-1 min-w-[160px] flex items-center justify-center gap-3 px-6 py-4 bg-gradient-to-br from-primary to-primary-container text-on-primary-container rounded-xl font-bold font-headline uppercase tracking-widest hover:brightness-110 active:scale-95 transition-all">',
    '<button id="btn-snapshot" class="flex-1 min-w-[160px] flex items-center justify-center gap-3 px-6 py-4 bg-gradient-to-br from-primary to-primary-container text-on-primary-container rounded-xl font-bold font-headline uppercase tracking-widest hover:brightness-110 active:scale-95 transition-all">'
)

# 2. Add id="btn-power" to the power button (small square icon button)
content = content.replace(
    '<button class="w-12 h-12 flex items-center justify-center rounded-xl bg-surface-container-highest hover:text-error transition-colors">\n<span class="material-symbols-outlined" data-icon="power_settings_new">power_settings_new</span>',
    '<button id="btn-power" class="w-12 h-12 flex items-center justify-center rounded-xl bg-surface-container-highest hover:text-error transition-colors">\n<span class="material-symbols-outlined" data-icon="power_settings_new">power_settings_new</span>'
)

# 3. Add id="btn-mute" to Mute Notifications button (second button)
content = content.replace(
    '<button class="flex-1 min-w-[160px] flex items-center justify-center gap-3 px-6 py-4 bg-surface-container-highest text-on-surface rounded-xl font-bold font-headline uppercase tracking-widest hover:bg-surface-bright active:scale-95 transition-all">',
    '<button id="btn-mute" class="flex-1 min-w-[160px] flex items-center justify-center gap-3 px-6 py-4 bg-surface-container-highest text-on-surface rounded-xl font-bold font-headline uppercase tracking-widest hover:bg-surface-bright active:scale-95 transition-all">'
)

# 4. Also update the inline module script to wire btn-power correctly
# and fix variable reference to use proper canvas const
old_module = '''import { startCamera, stopCamera, captureSnapshot } from './camera.js';

  const video  = document.getElementById('sentinel-webcam');
  const canvas = document.getElementById('sentinel-canvas');
  const errBox = document.getElementById('camera-error');

  // Live clock
  setInterval(() => {
    const el = document.getElementById('live-clock');
    if (el) el.textContent = 'REC ' + new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});
  }, 1000);

  // Auto-start camera
  startCamera(video, canvas).catch(() => {
    if (errBox) errBox.classList.remove('hidden');
  });

  // Snapshot button
  const btnSnap = document.getElementById('btn-snapshot');
  if (btnSnap) btnSnap.addEventListener('click', captureSnapshot);

  // Mute / stop button (toggles camera)
  let camActive = true;
  const btnMute = document.getElementById('btn-mute');
  if (btnMute) {
    btnMute.addEventListener('click', () => {
      if (camActive) { stopCamera(); btnMute.querySelector('span').textContent = 'RESUME SCAN'; }
      else { startCamera(video, canvas); btnMute.querySelector('span').textContent = 'STOP SCAN'; }
      camActive = !camActive;
    });
  }'''

new_module = '''import { startCamera, stopCamera, captureSnapshot } from './camera.js';

  const video  = document.getElementById('sentinel-webcam');
  const canvas = document.getElementById('sentinel-canvas');
  const errBox = document.getElementById('camera-error');

  // Live clock
  setInterval(() => {
    const el = document.getElementById('live-clock');
    if (el) el.textContent = 'REC ' + new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});
  }, 1000);

  // Auto-start camera on load
  startCamera(video, canvas).catch(() => {
    if (errBox) errBox.classList.remove('hidden');
  });

  // Snapshot button – downloads canvas as PNG
  const btnSnap = document.getElementById('btn-snapshot');
  if (btnSnap) {
    btnSnap.addEventListener('click', captureSnapshot);
  }

  // Power button – toggles camera on/off
  let camActive = true;
  const btnPower = document.getElementById('btn-power');
  if (btnPower) {
    btnPower.addEventListener('click', () => {
      if (camActive) {
        stopCamera();
        btnPower.classList.add('text-error');
        btnPower.title = 'Start Camera';
      } else {
        startCamera(video, canvas);
        btnPower.classList.remove('text-error');
        btnPower.title = 'Stop Camera';
      }
      camActive = !camActive;
    });
  }'''

if old_module in content:
    content = content.replace(old_module, new_module)
    print("Replaced module script OK")
else:
    # Fallback: just patch the btn-mute reference
    content = content.replace("const btnMute = document.getElementById('btn-mute');", "const btnPower = document.getElementById('btn-power');")
    content = content.replace("if (btnMute) {", "if (btnPower) {")
    content = content.replace("btnMute.querySelector", "btnPower.querySelector")
    print("Patched via fallback")

with open(fname, 'w', encoding='utf-8') as f:
    f.write(content)

print("Button IDs fixed.")
