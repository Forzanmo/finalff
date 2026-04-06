import os
import re

fname = 'index.html'
if os.path.exists(fname):
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Add needs-lock to the grid
    content = content.replace('<section class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">', '<section class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12 needs-lock">')

    # 2. Add dyn-stat-total to the first 0
    pattern1 = r'(Total Registered[\s\S]*?)<span class="text-4xl font-headline font-bold text-on-surface">0</span>'
    content = re.sub(pattern1, r'\1<span id="dyn-stat-total" class="text-4xl font-headline font-bold text-on-surface">0</span>', content)

    # 3. Add dyn-stat-sync (uptime) to 0%
    pattern2 = r'(Nodes Active[\s\S]*?)<span class="text-4xl font-headline font-bold text-on-surface">0%</span>'
    content = re.sub(pattern2, r'\1<span id="dyn-stat-sync" class="text-4xl font-headline font-bold text-on-surface">0%</span>', content)

    # 4. Add dyn-stat-active (detections) to the last 0
    pattern3 = r'(Detections Today[\s\S]*?)<span class="text-4xl font-headline font-bold text-on-surface">0</span>'
    content = re.sub(pattern3, r'\1<span id="dyn-stat-active" class="text-4xl font-headline font-bold text-on-surface">0</span>', content)

    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)

print("index.html fixed.")
