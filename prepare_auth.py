import os
import re

# 1. Fix login.html
if os.path.exists('login.html'):
    with open('login.html', 'r', encoding='utf-8') as f:
        content = f.read()

    if '<link rel="stylesheet" href="index.css">' not in content:
        content = content.replace('</head>', '  <link rel="stylesheet" href="index.css">\n  <script src="main.js"></script>\n</head>')
        
    # Hook up the input id and button id in login.html so JS can catch them.
    # We look for <input type="password" ...> or just <input ...> inside login.html
    # Stitch likely generated an input. Let's add id="login-password"
    content = re.sub(r'<input([^>]*?)>', r'<input id="login-password" \1>', content)
    # Stitch generated a button with text 'Unlock System'
    content = re.sub(r'<button([^>]*?)>([^<]*?Unlock System[^<]*?)</button>', r'<button id="btn-login" \1>\2</button>', content, flags=re.IGNORECASE)

    with open('login.html', 'w', encoding='utf-8') as f:
        f.write(content)


# 2. Fix hardcoded stats across index, face_data, live_feed, etc.
files = [
    'index.html',
    'activity_history_logs.html',
    'face_database_management.html',
    'live_feed_recognition.html'
]

for fname in files:
    if os.path.exists(fname):
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()

        # Replace 1,204 -> <span class="dyn-stat-total">0</span>
        # Look for ">1,204</div>"
        content = re.sub(r'>1,204</div>', r'><span id="dyn-stat-total">0</span></div>', content)
        # Look for ">12</div>"
        content = re.sub(r'>12</div>', r'><span id="dyn-stat-active">0</span></div>', content)
        # Look for ">04</div>"
        content = re.sub(r'>04</div>', r'><span id="dyn-stat-flagged">0</span></div>', content)
        # Look for ">99%</div>"
        content = re.sub(r'>99%</div>', r'><span id="dyn-stat-sync">0%</span></div>', content)

        with open(fname, 'w', encoding='utf-8') as f:
            f.write(content)

print("HTML modifications complete!")
