import os

# 1. Update activity_history_logs.html
fname_activity = 'activity_history_logs.html'
if os.path.exists(fname_activity):
    with open(fname_activity, 'r', encoding='utf-8') as f:
        content = f.read()

    # The mocked numbers
    content = content.replace('>1,248<', '>0<')
    content = content.replace('>12<', '>0<')
    content = content.replace('>99.2%<', '>0%<')

    with open(fname_activity, 'w', encoding='utf-8') as f:
        f.write(content)


# 2. Update index.html
fname_index = 'index.html'
if os.path.exists(fname_index):
    with open(fname_index, 'r', encoding='utf-8') as f:
        content = f.read()

    # The mocked numbers
    content = content.replace('>1,284<', '>0<')
    content = content.replace('>99.8%<', '>0%<')
    content = content.replace('>5<', '>0<')

    with open(fname_index, 'w', encoding='utf-8') as f:
        f.write(content)

print("Mock numbers zeroed.")
