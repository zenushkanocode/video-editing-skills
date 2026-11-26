#!/usr/bin/env python3
"""Create the Video Studio folder tree and config.json.
Usage: PY setup_library.py [root]   (default: Google Drive for Desktop 'My Drive/Video Studio', else ~/Video Studio)"""
import glob
import json
import os
import sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = ['Cafe', 'Laptop_Work', 'Office_Meetings', 'Commute_Travel', 'City_Outdoors', 'Home', 'Food_Drinks',
        'Gym_Fitness', 'Events_Talks', 'Products_Devices', 'Screen_Recordings', 'People_Friends', 'Talking_Head_Extras', 'Misc']
if len(sys.argv) > 1:
    root = os.path.expanduser(sys.argv[1])
else:
    gd = sorted(glob.glob(os.path.expanduser('~/Library/CloudStorage/GoogleDrive-*/My Drive')))
    root = os.path.join(gd[0], 'Video Studio') if gd else os.path.expanduser('~/Video Studio')
dirs = ['01_Inspiration/my_past_reels', '01_Inspiration/_notes', '02_B-Roll/_Inbox', '02_B-Roll/_contact_sheets', '03_Projects']
dirs += [f'02_B-Roll/{c}' for c in CATS]
def exists_like(path):
    # Drive folders may carry a hint in the name, e.g. "_Inbox (drop new B-roll here)", "my_past_reels (my old reels)"
    parent, name = os.path.split(path)
    return os.path.isdir(parent) and any(x == name or x.startswith(name + ' (') for x in os.listdir(parent))


for d in dirs:
    p = os.path.join(root, d)
    if not exists_like(p):
        os.makedirs(p, exist_ok=True)
cat = os.path.join(root, '02_B-Roll', '_catalog.csv')
if not os.path.exists(cat):
    open(cat, 'w').write('file,category,description,shot,people,best,tags,duration_s,resolution,fps,orientation,recorded,added\n')
json.dump({'root': root, 'categories': CATS}, open(os.path.join(SK, 'config.json'), 'w'), indent=1)
print('library ready at', root, '(Google Drive synced)' if 'CloudStorage' in root else '(local; install Google Drive for Desktop to sync)')
