import os
import re

files = [
    'index.html',
    'activity_history_logs.html',
    'face_database_management.html',
    'live_feed_recognition.html'
]

routes = {
    'Dashboard': 'index.html',
    'Live Feed': 'live_feed_recognition.html',
    'Database': 'face_database_management.html',
    'History': 'activity_history_logs.html',
    'Activity': 'activity_history_logs.html'
}

for fname in files:
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Inject CSS and JS before </head>
    if '<link rel="stylesheet" href="index.css">' not in content:
        content = content.replace('</head>', '  <link rel="stylesheet" href="index.css">\n  <script src="main.js"></script>\n</head>')

    # 2. Add onclick handler to any element containing the navigation text and 'cursor-pointer'
    # Wait, simple string replace is safer if we just find the exact spans.
    # We can use regex to find `<div ...> או <span ... ` that contain the text and cursor-pointer
    
    # Using a simple sub:
    for text, link in routes.items():
        # Match spans or divs that have the text exactly inside them
        # Example: >Dashboard</span>
        # We can add an onclick right into the opening tag if we can find it.
        # This is tricky because the opening tag might be long.
        # Let's just use re.sub:
        
        # Match pattern: <(span|div)([^>]*?)>([^<]*?)TEXT([^>]*?)</\1>
        # Let's make it simpler. The text is usually exact.
        pattern = r'(<(?:span|div)[^>]*?)(>(?:\s|.*?)' + text + r'(?:\s|.*?)</(?:span|div)>)'
        
        def replacer(m):
            tag_open = m.group(1)
            rest = m.group(2)
            if 'onclick=' not in tag_open and 'cursor-pointer' in tag_open:
                return f"{tag_open} onclick=\"window.location='{link}'\"{rest}"
            return m.group(0)
            
        content = re.sub(pattern, replacer, content)

    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)

print("HTML files updated successfully!")
