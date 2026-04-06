"""
Align Sentinel frontend text with Attendance Tracker hackathon idea.
Changes across all 4 pages:
  - Dashboard: "Biometric Node Alpha-One" → "Attendance System", stat labels updated
  - Activity: "Recognition Logs" → "Attendance Logs", stat labels updated, table col renamed
  - Database: description text, "Clearance" col → "Role"
  - Live Feed: terminology from security/biometric to attendance
"""

import os

replacements = {
    'index.html': [
        # Hero section
        ('System Status: Active',                   'Attendance System: Active'),
        ('Biometric Node <br/> Alpha-One',          'Attendance<br/>Tracker'),
        ('START LIVE RECOGNITION',                  'START ATTENDANCE SCAN'),
        # Stat card labels
        ('Total Registered',                        'Total Enrolled'),
        ('Nodes Active',                            'Present Today'),
        ('>Uptime<',                                '>Today<'),
        ('Detections Today',                        'Unrecognized'),
        ('+12 today',                               ''),
        # Recent activity section
        ('No recent activity available',            'No attendance events yet'),
    ],
    'activity_history_logs.html': [
        # Page header
        ('Recognition Logs',                        'Attendance Logs'),
        ('Historical Biometric Archive',            'Historical Attendance Records'),
        # Stat cards
        ('Daily Matches',                           'Present Today'),
        ('Unknown Alerts',                          'Unrecognized'),
        ('System Confidence',                       'Recognition Rate'),
        # Table column header
        ('>Confidence<',                            '>Status<'),
        # Empty state
        ('No activity logs found.',                 'No attendance records found.'),
        ('No activity logs found matching the filter','No attendance records found.'),
        # Pagination mock text
        ('24,192 events',                           '0 events'),
        ('Showing 4 of',                            'Showing 0 of'),
    ],
    'face_database_management.html': [
        # Description subtitle
        ('Biometric records for 248 authorized personnel and known entities within perimeter zones.',
         'Enrolled identities available for attendance tracking. Add students, TAs, professors and staff.'),
        # Table column headers
        ('Clearance',                               'Role'),
        ('Last Recognition',                        'Last Seen'),
        ('Identity Profile',                        'Person'),
        # Empty state
        ('Upload photos to add new identities to the database.',
         'Add students, TAs, professors and staff to begin tracking attendance.'),
        # Stat labels (DB page)
        ('Active Now',                              'Present Today'),
        ('Flagged/Denied',                          'Unrecognized'),
        # Heading
        ('System Repository',                       'Attendance Database'),
        ('Identity Database',                       'Enrolled Persons'),
        # Load more button
        ('Load Additional Records',                 'Load More'),
    ],
    'live_feed_recognition.html': [
        # Page title & subtitle
        ('Live Recognition',                        'Live Attendance Scan'),
        ('NORTH ENTRANCE GATE 04',                  'Classroom Camera'),
        ('NEURAL ENGINE: ACTIVE',                   'Attendance Engine: Active'),
        # Side panel
        ('RECENT HITS',                             'RECENT DETECTIONS'),
        ('No recent hits recorded',                 'No detections yet'),
        # Scanning indicator
        ('SCANNING FOR FACES...',                   'SCANNING FOR ATTENDANCE...'),
        # Buttons
        ('TAKE\n                SNAPSHOT',          'CAPTURE\n                SNAPSHOT'),
    ],
}

for fname, rules in replacements.items():
    if not os.path.exists(fname):
        print(f"SKIP (not found): {fname}")
        continue
    with open(fname, 'r', encoding='utf-8') as f:
        content = f.read()
    for old, new in rules:
        content = content.replace(old, new)
    with open(fname, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Updated: {fname}")

print("All alignment changes applied.")
