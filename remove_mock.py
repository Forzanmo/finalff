import re
import os

# 1. Update index.html
if os.path.exists('index.html'):
    with open('index.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the Recent Activity Feed container and replace items.
    pattern = r'<!-- Activity Item 1 -->[\s\S]*?(?=</section>)'
    
    replacement = r'''<div id="recent-activity-list" class="divide-y divide-white/5 needs-lock p-8 text-center text-on-surface-variant text-sm flex flex-col items-center justify-center min-h-[200px]">
    <span class="material-symbols-outlined text-4xl mb-2 opacity-50">history</span>
    No recent activity available
</div>
</div>
'''
    
    new_content = re.sub(pattern, replacement, content)
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(new_content)


# 2. Update activity_history_logs.html
if os.path.exists('activity_history_logs.html'):
    with open('activity_history_logs.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the entries inside `divide-y divide-white/5`
    pattern2 = r'<!-- Entry 1 -->[\s\S]*?(?=</div>\n<!-- Pagination -->)'
    
    replacement2 = r'''<div id="full-activity-list" class="needs-lock p-12 text-center text-on-surface-variant text-sm flex flex-col items-center justify-center min-h-[300px]">
    <span class="material-symbols-outlined text-4xl mb-2 opacity-50">database</span>
    No activity logs found matching the filter
</div>
'''
    
    new_content2 = re.sub(pattern2, replacement2, content)
    
    # Also ensure the stats grid here has needs-lock
    # Looking for grid grid-cols-1 md:grid-cols-4
    if 'class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-12 needs-lock"' not in new_content2:
        new_content2 = re.sub(r'class="grid grid-cols-1 md:grid-cols-4[^"]*"', r'class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-12 needs-lock"', new_content2)


    with open('activity_history_logs.html', 'w', encoding='utf-8') as f:
        f.write(new_content2)

print("Mock data removed and needs-lock applied.")
