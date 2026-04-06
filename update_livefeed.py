import os
import re

fname = 'live_feed_recognition.html'
with open(fname, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Replace static <img> camera feed with <video> + <canvas>
old_camera = '''<!-- Central Camera Feed -->
<div class="relative w-full aspect-video md:aspect-[21/9] rounded-2xl overflow-hidden bg-surface-container-lowest group">
<img alt="Camera Feed" class="w-full h-full object-cover opacity-80 grayscale-[30%]" data-alt="CCTV perspective of a modern corporate lobby with clean lines, polished floors, and people walking, captured in sharp digital quality." src="https://lh3.googleusercontent.com/aida-public/AB6AXuBNgc_qxWjQvP9zTY8SdBMHh1bQPFiHp8HMQPyRukm8Cg8LYQPzxHVxzgdJ4D6fEHhNIAhLq2T8eg8ymEGMZnyU4S2LUIB_99FlZYlWh84Z7qZ8GzwwrxxNvCWi3XrZpHAFQB2CqLUX9SZbQ2Ap1kSRIeCkPVMjwXK69TL5zQgQ9MTRnLAJVb2eoahKApup1onesw3TUXrRgtb0RfH-Gt_18sOqpmwxqBeRcxzdJ-UNIQSCePB6Ve27OLgd29O_-K1tvr1DmagDxcY"/>'''

new_camera = '''<!-- Central Camera Feed -->
<div class="relative w-full aspect-video md:aspect-[21/9] rounded-2xl overflow-hidden bg-surface-container-lowest group">
  <!-- Hidden video source -->
  <video id="sentinel-webcam" class="absolute inset-0 w-full h-full object-cover" autoplay playsinline muted style="display:block;"></video>
  <!-- Canvas sits on top – JS draws video frames + bounding boxes here -->
  <canvas id="sentinel-canvas" class="absolute inset-0 w-full h-full object-cover"></canvas>
  <!-- Permission denied message -->
  <div id="camera-error" class="hidden absolute inset-0 flex flex-col items-center justify-center gap-3 text-center p-8">
    <span class="material-symbols-outlined text-5xl text-red-400">videocam_off</span>
    <p class="text-sm font-bold text-red-400 uppercase tracking-widest">Camera access denied</p>
    <p class="text-xs text-on-surface-variant">Please allow camera access in your browser and refresh.</p>
  </div>'''

# Try different whitespace versions
content = content.replace(
    '<!-- Central Camera Feed -->\n<div class="relative w-full aspect-video md:aspect-[21/9] rounded-2xl overflow-hidden bg-surface-container-lowest group">\n<img',
    '<!-- Central Camera Feed -->\n<div class="relative w-full aspect-video md:aspect-[21/9] rounded-2xl overflow-hidden bg-surface-container-lowest group">\n  <!-- Hidden video source -->\n  <video id="sentinel-webcam" class="absolute inset-0 w-full h-full object-cover" autoplay playsinline muted style="display:block;"></video>\n  <!-- Canvas sits on top -->\n  <canvas id="sentinel-canvas" class="absolute inset-0 w-full h-full object-cover"></canvas>\n  <!-- Removed old static:'
)

# Better: use regex to find and replace the img tag inside camera div
img_pattern = r'(<div class="relative w-full aspect-video[^>]*>)\s*<img[^>]*/>'
img_replacement = r'''\1
  <video id="sentinel-webcam" class="absolute inset-0 w-full h-full object-cover" autoplay playsinline muted></video>
  <canvas id="sentinel-canvas" class="absolute inset-0 w-full h-full object-cover"></canvas>
  <div id="camera-error" class="hidden absolute inset-0 flex flex-col items-center justify-center gap-3 bg-surface-container-lowest text-center p-8">
    <span class="material-symbols-outlined text-5xl text-red-400">videocam_off</span>
    <p class="text-sm font-bold text-red-400 uppercase tracking-widest">Camera access denied</p>
    <p class="text-xs text-on-surface-variant">Please allow camera access and refresh the page.</p>
  </div>'''
content = re.sub(img_pattern, img_replacement, content, count=1, flags=re.DOTALL)

# 2. Replace static "Recent Hits" side panel container with a live one
old_panel = '''<div class="space-y-4 flex flex-col items-center justify-center p-8 opacity-50">
      <span class="material-symbols-outlined text-4xl mb-2">face</span>
      <p class="text-xs text-on-surface-variant text-center">No detections yet</p>
  </div>'''

new_panel = '''<div id="recent-detections-list" class="space-y-3">
    <div class="flex flex-col items-center justify-center py-6 opacity-50">
      <span class="material-symbols-outlined text-4xl mb-2">face_retouching_natural</span>
      <p class="text-xs text-on-surface-variant text-center">Waiting for detections…</p>
    </div>
  </div>'''

content = content.replace(old_panel, new_panel)

# 3. Fix the "Recent Hits" heading to "Recent Detections"
content = content.replace('<h3 class="font-headline font-bold text-lg uppercase tracking-tight">Recent Hits</h3>',
                          '<h3 class="font-headline font-bold text-lg uppercase tracking-tight">Recent Detections</h3>')

# 4. Replace the HUD "REC 04:12:33" with a live clock
content = content.replace(
    'REC 04:12:33',
    '<span id="live-clock">REC --:--:--</span>'
)

# 5. Update engine status span to have an id
content = content.replace(
    'text-xs font-label uppercase tracking-tighter text-on-surface-variant">Attendance Engine: Active</span>',
    'text-xs font-label uppercase tracking-tighter"><span id="engine-status" class="text-cyan-400">Starting camera…</span></span>'
)

# 6. Inject camera.js module script just before </body>
# Also expose SENTINEL_API_URL and wire buttons
inject_script = '''
<!-- Sentinel Camera Module -->
<script>
  // Set backend URL (change this when deploying)
  window.SENTINEL_API_URL = 'http://localhost:8001';
</script>
<script type="module">
  import { startCamera, stopCamera, captureSnapshot } from './camera.js';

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
  }
</script>
'''

content = content.replace('</body>', inject_script + '\n</body>')

# 7. Give IDs to the snapshot and mute buttons
content = content.replace(
    'class="bg-gradient-to-r from-primary to-primary-container',
    'id="btn-snapshot" class="bg-gradient-to-r from-primary to-primary-container',
    1
)
content = content.replace(
    'class="flex-1 flex items-center justify-center gap-3 py-4 rounded-xl bg-surface-container-low',
    'id="btn-mute" class="flex-1 flex items-center justify-center gap-3 py-4 rounded-xl bg-surface-container-low',
    1
)

with open(fname, 'w', encoding='utf-8') as f:
    f.write(content)

print("live_feed_recognition.html updated with WebRTC camera.")
