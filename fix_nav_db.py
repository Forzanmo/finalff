import os
import re

# ──────────────────────────────────────────────────────────
# 1. Fix Dashboard href="#" → index.html in all pages
# ──────────────────────────────────────────────────────────
for fname in ['face_database_management.html', 'activity_history_logs.html', 'live_feed_recognition.html']:
    if not os.path.exists(fname):
        continue
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()
    # Replace dashboard link that points to "#"
    content = content.replace('href="#">\n<span class="material-symbols-outlined">dashboard</span>', 
                              'href="index.html">\n<span class="material-symbols-outlined">dashboard</span>')
    content = content.replace("href=\"#\">\n<span class=\"material-symbols-outlined\">dashboard</span>",
                              "href=\"index.html\">\n<span class=\"material-symbols-outlined\">dashboard</span>")
    # Broader fallback: replace href="#" only on the Dashboard nav item lines
    content = re.sub(
        r'(class="[^"]*flex items-center gap-4 px-4 py-3[^"]*") href="#">(\s*<span[^>]*>dashboard)',
        r'\1 href="index.html">\2',
        content
    )
    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Fixed dashboard link: {fname}")

# ──────────────────────────────────────────────────────────
# 2. Fix double class= on btn-new-identity
# ──────────────────────────────────────────────────────────
fname_db = 'face_database_management.html'
if os.path.exists(fname_db):
    with open(fname_db, 'r', encoding='utf-8') as f:
        content = f.read()
    # Merge the two class attributes into one
    content = content.replace(
        'id="btn-new-identity" class="needs-lock" class="bg-gradient-to-br from-primary to-primary-container text-on-primary-container px-5 py-3 rounded-lg font-headline font-bold text-sm flex items-center gap-2 hover:opacity-90 active:scale-95 transition-all"',
        'id="btn-new-identity" class="needs-lock bg-gradient-to-br from-primary to-primary-container text-on-primary-container px-5 py-3 rounded-lg font-headline font-bold text-sm flex items-center gap-2 hover:opacity-90 active:scale-95 transition-all"'
    )
    with open(fname_db, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Fixed double class= on btn-new-identity")

print("All HTML fixes done.")
