import re

with open('face_database_management.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add ID to button
content = content.replace(
    '<button class="bg-gradient-to-br from-primary to-primary-container text-on-primary-container px-5 py-3 rounded-lg font-headline font-bold text-sm flex items-center gap-2 hover:opacity-90 active:scale-95 transition-all">',
    '<button id="btn-new-identity" class="bg-gradient-to-br from-primary to-primary-container text-on-primary-container px-5 py-3 rounded-lg font-headline font-bold text-sm flex items-center gap-2 hover:opacity-90 active:scale-95 transition-all">'
)

# 2. Extract Header from list
header_pattern = r'<!-- Table Header \(Desktop\) -->[\s\S]*?</div>\n'
header_match = re.search(header_pattern, content)
header_html = header_match.group(0) if header_match else ''

# 3. Replace the list items and put template and empty state
# We match from <!-- List Item 1 --> up to <!-- Load More
pattern = r'<!-- List Item 1 -->[\s\S]*?</div>\n<!-- Load More / Pagination -->'

replacement = r'''<!-- List Item Template -->
<template id="identity-template">
<div class="grid grid-cols-1 md:grid-cols-12 gap-4 items-center bg-surface-container px-6 py-5 rounded-lg hover:bg-surface-container-high transition-all cursor-pointer group mb-4">
<div class="col-span-4 flex items-center gap-4">
<div class="relative w-12 h-12">
<img class="w-12 h-12 rounded-full object-cover grayscale group-hover:grayscale-0 transition-all duration-500 identity-img" src=""/>
<div class="absolute -bottom-1 -right-1 w-4 h-4 rounded-full bg-surface-container border-2 border-primary flex items-center justify-center">
<div class="w-1.5 h-1.5 rounded-full bg-primary animate-pulse"></div>
</div>
</div>
<div>
<h4 class="font-headline font-semibold text-on-surface identity-name">Name</h4>
<p class="text-xs text-on-surface-variant identity-uid">UID: </p>
</div>
</div>
<div class="col-span-2">
<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-primary/10 text-primary border border-primary/20">Authorized</span>
</div>
<div class="col-span-2">
<span class="text-sm text-on-surface-variant font-body identity-role">Role</span>
</div>
<div class="col-span-3">
<div class="text-sm text-on-surface-variant font-body">Just Now</div>
<div class="text-[10px] text-slate-500 uppercase tracking-tighter">Manual Entry</div>
</div>
<div class="col-span-1 flex justify-end">
<button class="text-on-surface-variant hover:text-primary transition-colors btn-delete" title="Delete">
<span class="material-symbols-outlined">delete</span>
</button>
</div>
</div>
</template>

<!-- Container for identities -->
<div id="identity-list"></div>

<!-- Empty State -->
<div id="empty-state" class="hidden flex flex-col items-center justify-center p-12 bg-surface-container-low rounded-lg border-2 border-dashed border-outline-variant text-center opacity-70">
<span class="material-symbols-outlined text-4xl text-on-surface-variant mb-4">groups</span>
<h3 class="text-xl font-headline font-semibold text-on-surface mb-2">No Identities Found</h3>
<p class="text-sm font-body text-on-surface-variant mb-4">Upload photos to add new identities to the database.</p>
</div>
</div>
<!-- Load More / Pagination -->'''

content = re.sub(pattern, replacement, content)

# 4. Add the Custom Modal before </main>
modal_html = """
<!-- Add Identity Modal -->
<div id="add-identity-modal" class="hidden fixed inset-0 z-50 flex items-center justify-center bg-surface-dim/80 backdrop-blur-sm">
  <div class="bg-surface-container-high rounded-xl border border-white/10 shadow-2xl w-full max-w-md p-6 transform transition-all">
    <div class="flex justify-between items-center mb-6">
        <h3 class="font-headline font-bold text-xl text-primary">New Identity Record</h3>
        <button id="btn-close-modal" class="text-on-surface-variant hover:text-white transition-colors">
            <span class="material-symbols-outlined">close</span>
        </button>
    </div>
    
    <div class="space-y-4 font-body">
        <div class="flex flex-col items-center p-4 border-2 border-dashed border-primary/30 rounded-lg hover:border-primary transition-colors cursor-pointer" id="image-upload-area">
            <input type="file" id="identity-image-upload" accept="image/*" class="hidden">
            <img id="image-preview" class="hidden w-24 h-24 object-cover rounded-full mb-3 border border-primary">
            <span class="material-symbols-outlined text-3xl mb-2 text-primary" id="upload-icon">cloud_upload</span>
            <span class="text-sm font-semibold text-on-surface" id="upload-text">Click to upload photo</span>
        </div>
        
        <div>
            <label class="block text-xs uppercase tracking-wider text-on-surface-variant mb-2">Full Name</label>
            <input type="text" id="identity-name" class="w-full bg-surface-container border border-outline-variant rounded px-4 py-2 text-on-surface focus:outline-none focus:border-primary transition-colors" placeholder="e.g. Eleanor Vance">
        </div>
        
        <div>
            <label class="block text-xs uppercase tracking-wider text-on-surface-variant mb-2">Role / Clearance</label>
            <input type="text" id="identity-role" class="w-full bg-surface-container border border-outline-variant rounded px-4 py-2 text-on-surface focus:outline-none focus:border-primary transition-colors" placeholder="e.g. Tier 1 Admin">
        </div>
        
        <button id="btn-save-identity" class="w-full mt-4 bg-gradient-to-r from-primary to-primary-container text-surface-dim font-bold font-headline py-3 rounded-lg hover:opacity-90 transition-opacity">Add Identity to Database</button>
    </div>
  </div>
</div>
"""

content = content.replace('</main>', modal_html + '\n</main>')

with open('face_database_management.html', 'w', encoding='utf-8') as f:
    f.write(content)
    
print("Updated face_database_management.html")
