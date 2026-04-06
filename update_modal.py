import os
import re

fname = 'face_database_management.html'
if os.path.exists(fname):
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()

    # The current inputs are Full Name and Role/Clearance.
    # We will replace them with: Student ID, Full Name, Role Select.
    # We can match from '<div>\n              <label class="block text-xs uppercase tracking-wider text-on-surface-variant mb-2">Full Name</label>'
    # to 'id="btn-save-identity"'
    
    pattern = r'<div>\s*<label class="block text-xs uppercase tracking-wider text-on-surface-variant mb-2">Full Name</label>[\s\S]*?(?=<button id="btn-save-identity")'
    
    replacement = r'''<div>
              <label class="block text-xs uppercase tracking-wider text-on-surface-variant mb-2">University ID</label>
              <input type="text" id="identity-uid" class="w-full bg-surface-container border border-outline-variant rounded px-4 py-2 text-on-surface focus:outline-none focus:border-primary transition-colors" placeholder="e.g. 1928301">
          </div>

          <div>
              <label class="block text-xs uppercase tracking-wider text-on-surface-variant mb-2">Full Name</label>
              <input type="text" id="identity-name" class="w-full bg-surface-container border border-outline-variant rounded px-4 py-2 text-on-surface focus:outline-none focus:border-primary transition-colors" placeholder="e.g. Eleanor Vance">
          </div>
          
          <div>
              <label class="block text-xs uppercase tracking-wider text-on-surface-variant mb-2">Role</label>
              <select id="identity-role" class="w-full bg-surface-container border border-outline-variant rounded px-4 py-2 text-on-surface focus:outline-none focus:border-primary transition-colors appearance-none cursor-pointer">
                  <option value="Student">Student</option>
                  <option value="TA">Teaching Assistant (TA)</option>
                  <option value="Prof">Professor</option>
                  <option value="Staff">Staff</option>
              </select>
          </div>
          
          '''
          
    content = re.sub(pattern, replacement, content)

    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)
                  
print("Modal in HTML updated")
