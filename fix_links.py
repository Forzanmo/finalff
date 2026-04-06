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
    'Home': 'index.html',
    'Live Feed': 'live_feed_recognition.html',
    'Live': 'live_feed_recognition.html',
    'Database': 'face_database_management.html',
    'People': 'face_database_management.html',
    'Activity': 'activity_history_logs.html',
    'Logs': 'activity_history_logs.html',
    'History': 'activity_history_logs.html'
}

for fname in files:
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find all <a> tags and check their inner text
    # pattern: <a([^>]*)>([\s\S]*?)</a>
    def replace_href(match):
        attrs = match.group(1)
        inner = match.group(2)
        
        # Determine correct route
        best_route = None
        for key, route in routes.items():
            if re.search(r'\b' + re.escape(key) + r'\b', inner, re.IGNORECASE):
                best_route = route
                break
                
        if best_route:
            # Replace href="#" with href="route"
            if 'href="#"' in attrs:
                new_attrs = attrs.replace('href="#"', f'href="{best_route}"')
            elif 'href=""' in attrs:
                new_attrs = attrs.replace('href=""', f'href="{best_route}"')
            elif bool(re.search(r'href="[^"]*"', attrs)):
                new_attrs = re.sub(r'href="[^"]*"', f'href="{best_route}"', attrs)
            else:
                new_attrs = attrs + f' href="{best_route}"'
            
            return f"<a{new_attrs}>{inner}</a>"
        
        return match.group(0)

    content = re.sub(r'<a([^>]*)>([\s\S]*?)</a>', replace_href, content, flags=re.IGNORECASE)

    # Some of the original dashboard links might have been missing <a> tags.
    # If there are spans that act as links but are not <a>, let's wrap them in an <a> tag?
    # No, we already added onclick to them in the previous script. Let's make sure they are not stripped.
    # What if they don't have onclick, but have `cursor-pointer`? 
    # Just to be sure, let's also fix onclick wrappers if they have `cursor-pointer`.
    def replace_span_onclick(match):
        tag = match.group(1)
        attrs = match.group(2)
        inner = match.group(3)
        
        best_route = None
        for key, route in routes.items():
            if re.search(r'\b' + re.escape(key) + r'\b', inner, re.IGNORECASE):
                best_route = route
                break
        
        if best_route and 'onclick' not in attrs:
            return f"<{tag} onclick=\"window.location='{best_route}'\" style=\"cursor:pointer;\" {attrs}>{inner}</{tag}>"
        return match.group(0)
    
    # Check span or div with cursor-pointer
    content = re.sub(r'<(span|div)([^>]*?cursor-pointer[^>]*?)>([\s\S]*?)</\1>', replace_span_onclick, content, flags=re.IGNORECASE)

    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)

print("Links fixed successfully!")
