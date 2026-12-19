"""Scaffold an independent project. Never write to the installed skill."""
from pathlib import Path
import argparse,shutil
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('--master',action='store_true')
args=p.parse_args()
root=Path(__file__).resolve().parents[1]
if args.folder.exists() or root in args.folder.resolve().parents:p.error('Choose a new folder outside the skill.')
shutil.copytree(root/'assets'/('master' if args.master else 'starter'),args.folder,ignore=shutil.ignore_patterns('__pycache__','*.blend1'))
for f in ['finish.py','render.py','check.py']:
 shutil.copyfile(root/'scripts'/f,args.folder/f)
print(args.folder.resolve())
