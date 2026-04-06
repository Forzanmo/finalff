import os
import re

files = [
    'index.html',
    'activity_history_logs.html',
    'face_database_management.html',
    'live_feed_recognition.html'
]

modal_html = """
<!-- In-App Auth Modal -->
<div id="inline-auth-modal" class="hidden fixed inset-0 z-[100] flex items-center justify-center bg-surface-dim/90 backdrop-blur-md">
  <div class="bg-surface-container-high rounded-xl border border-primary/20 shadow-2xl shadow-primary/10 w-full max-w-sm p-8 text-center">
    <span class="material-symbols-outlined text-5xl text-primary mb-4 drop-shadow-[0_0_8px_rgba(0,229,255,0.5)]">lock_person</span>
    <h3 class="font-headline font-bold text-2xl text-on-surface mb-2">Staff Access</h3>
    <p class="font-body text-sm text-on-surface-variant mb-6">Enter administrative clearance code.</p>
    
    <input type="password" id="inline-login-password" placeholder="Passcode" class="w-full bg-surface-container border border-outline-variant rounded-lg px-4 py-3 text-center tracking-widest text-on-surface focus:outline-none focus:border-primary transition-colors mb-4 font-headline text-lg">
    <div id="inline-login-error" class="hidden text-error text-xs mb-4">Invalid Passcode.</div>
    
    <button id="inline-btn-login" class="w-full bg-gradient-to-r from-primary to-primary-container text-surface-dim font-bold font-headline py-3 rounded-lg hover:opacity-90 transition-opacity">Unlock Data</button>
    <button id="inline-btn-cancel" class="mt-4 text-xs text-on-surface-variant hover:text-white uppercase tracking-wider font-bold">Cancel</button>
  </div>
</div>
"""

for fname in files:
    if os.path.exists(fname):
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()

        # 1. Inject Modal if not exists
        if 'id="inline-auth-modal"' not in content:
            content = content.replace('</main>', modal_html + '\n</main>')

        # 2. Tag Stats Grids (usually matches `grid grid-cols-1 md:grid-cols-4`)
        # We need to explicitly inject `needs-lock`
        content = re.sub(r'(class="grid grid-cols-1 md:grid-cols-4[^"]*)"', r'\1 needs-lock"', content)

        # 3. Add Top Bar "Staff Login" button if not there
        # Let's find the closing tag of top bar elements, usually ending before <!-- Content/Sidebar layout -->
        # The easiest place is inside `<div class="flex items-center gap-4">` inside the sticky header.
        # `<div class="w-10 h-10 rounded-full bg-surface-container border border-outline-variant...">` is the profile bubble
        staff_btn = '<button id="btn-staff-auth" class="flex items-center gap-2 text-xs font-bold uppercase tracking-wider px-3 py-1.5 rounded-full border border-primary/30 text-primary hover:bg-primary/10 transition-colors mr-2"><span class="material-symbols-outlined text-[14px]">shield_person</span><span class="staff-btn-text">Staff Auth</span></button>'
        if 'id="btn-staff-auth"' not in content:
            content = re.sub(r'(<div class="w-10 h-10 rounded-full)', staff_btn + r'\n\1', content)

        # 4. Tag database identity list and add button
        if fname == 'face_database_management.html':
            content = content.replace('id="identity-list"', 'id="identity-list" class="needs-lock"')
            content = content.replace('id="empty-state" class="hidden ', 'id="empty-state" class="hidden needs-lock ')
            content = content.replace('id="btn-new-identity"', 'id="btn-new-identity" class="needs-lock"')
            
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(content)

print("HTML modifications complete for Inline Lock!")
