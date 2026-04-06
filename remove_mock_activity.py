import os
import re

fname = 'activity_history_logs.html'
if os.path.exists(fname):
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the entries inside `divide-y divide-white/5` up to `Footer Pagination`
    pattern2 = r'<!-- Entry 1 -->[\s\S]*?(?=<!-- Footer Pagination -->)'
    
    replacement2 = r'''<div id="full-activity-list" class="needs-lock p-12 text-center text-on-surface-variant text-sm flex flex-col items-center justify-center min-h-[300px]">
    <span class="material-symbols-outlined text-4xl mb-2 opacity-50">database</span>
    No activity logs found.
</div>
</div>
'''
    content = re.sub(pattern2, replacement2, content)

    # I want to be 100% sure that `full-activity-list` is locked.
    # The container holding it:
    # <div class="bg-surface-container-low rounded-2xl overflow-hidden shadow-2xl">
    # we can add needs-lock there directly if we want the entire table locked, including the header.
    # Wait, the user wants the header "SUBJECT IDENTITY TIMESTAMP" to be locked or not? "locks only the numbers not the photos and names" 
    # That means the lock needs to cover the entire data body!
    # Let me ensure the divide-y parent has needs-lock or the new div does.
    
    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)
                  
print("Activity logs mock data removed.")
