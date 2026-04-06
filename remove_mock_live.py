import os
import re

fname = 'live_feed_recognition.html'
if os.path.exists(fname):
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove the Recognition Bounding Box: John Doe
    # Find from <!-- Recognition Bounding Box: John Doe --> up to the next <!-- HUD Elements -->
    # which wraps the entire identification tag
    pattern1 = r'<!-- Recognition Bounding Box: John Doe -->[\s\S]*?(?=<!-- HUD Elements -->)'
    content = re.sub(pattern1, '', content)
    
    # 2. In the "Recent Hits" side panel, find the `space-y-4` containing Sarah and Mike
    # Replace the contents of that div with an empty state
    pattern2 = r'(<div class="space-y-4">)[\s\S]*?(?=</div>\n\s*</div>\n\s*</main>)'
    
    # Wait, lets be safer about the end boundary. 
    # The end boundary is the end of the `space-y-4` container which is followed by the end of the sidepanel or main.
    # The side panel starts with <div class="bg-surface-container-high rounded-xl p-6 shadow-2xl flex flex-col h-full"> ... <div class="space-y-4">
    # Let's just find the space-y-4 and the exact names "Sarah Smith"
    pattern2 = r'<div class="space-y-4">[\s\S]*?Sarah Smith[\s\S]*?Mike Ross[\s\S]*?verified</span>\n\s*</div>\n\s*</div>'
    
    replacement2 = r'''<div class="space-y-4 flex flex-col items-center justify-center p-8 opacity-50">
    <span class="material-symbols-outlined text-4xl mb-2">face</span>
    <p class="text-xs text-on-surface-variant text-center">No recent hits recorded</p>
</div>'''
    
    content = re.sub(pattern2, replacement2, content)
    
    # If it missed (e.g. whitespace issues), let's formulate a broader backup replacement for Sarah block
    if 'Sarah Smith' in content:
        content = re.sub(r'<div class="space-y-4">[\s\S]*?Sarah Smith[\s\S]*?</div>\s*</div>\s*</div>', replacement2 + '\n</div>', content)

    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)
                  
print("Live feed mock data removed.")
