import os
import re

fname = 'main.js'
if os.path.exists(fname):
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find where the variables are declared
    content = content.replace(
        "const nameInput = document.getElementById('identity-name');\n  const roleInput = document.getElementById('identity-role');",
        "const uidInput = document.getElementById('identity-uid');\n  const nameInput = document.getElementById('identity-name');\n  const roleInput = document.getElementById('identity-role');"
    )

    # 4. Save Logic block
    pattern = r'btnSave\.addEventListener\(\'click\', \(\) => {[\s\S]*?resetModal\(\);\n\s*loadIdentities\(\);\n  }\);'
    
    replacement = r'''btnSave.addEventListener('click', () => {
    const uid = uidInput.value.trim();
    const name = nameInput.value.trim();
    const role = roleInput.value.trim();

    if (!uid || !name || !role || !base64Image) {
      alert("Please provide a photo, ID, name, and select a role.");
      return;
    }

    const data = JSON.parse(localStorage.getItem('sentinel_identities')) || [];
    data.push({
      uid: uid,
      name: name,
      role: role,
      image: base64Image,
      timestamp: Date.now()
    });

    localStorage.setItem('sentinel_identities', JSON.stringify(data));
    
    modal.classList.add('hidden');
    resetModal();
    loadIdentities();
  });'''
  
    content = re.sub(pattern, replacement, content)
    
    # resetModal updates
    content = content.replace("nameInput.value = '';\n    roleInput.value = '';", "if(uidInput) uidInput.value = '';\n    nameInput.value = '';\n    roleInput.value = 'Student';")

    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)
        
print("Main JS updated.")
