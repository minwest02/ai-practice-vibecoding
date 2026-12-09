#!/usr/bin/env python3
"""현재 상태 백업 / 복원 ("현재 상태를 백업해 줘", "백업으로 복원해 줘").

  python backup.py            backup/YYYYMMDD-HHMMSS/ 에 프로젝트 파일 복사
  python backup.py list       백업 목록
  python backup.py restore    가장 최근 백업으로 복원 (복원 전 현재 상태도 자동 백업)
  python backup.py restore 20261209-201500
"""
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
BACKUPS = ROOT / 'backup'
SKIP = {'backup', 'uploads', '__pycache__', '.pytest_cache', '.git', '.env', 'secret_key', 'work'}


def _ignore(_dir, names):
    return [n for n in names if n in SKIP or n.endswith('.pyc')]


def backup(tag=''):
    dest = BACKUPS / (datetime.now().strftime('%Y%m%d-%H%M%S') + tag)
    shutil.copytree(ROOT, dest, ignore=_ignore)
    print(f'✓ 백업: {dest.relative_to(ROOT)}')
    return dest


def listing():
    return sorted(p.name for p in BACKUPS.iterdir() if p.is_dir()) if BACKUPS.exists() else []


def restore(name=None):
    names = [n for n in listing() if not n.endswith('-before-restore')]
    if not names:
        sys.exit('✗ 백업이 없습니다.')
    src = BACKUPS / (name or names[-1])
    if not src.is_dir():
        sys.exit(f'✗ 그런 백업이 없습니다: {name}')
    backup('-before-restore')
    for item in src.iterdir():
        target = ROOT / item.name
        if target.is_dir():
            shutil.rmtree(target)
        if item.is_dir():
            shutil.copytree(item, target)
        else:
            shutil.copy2(item, target)
    print(f'✓ 복원: {src.name} → 현재 폴더')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'backup'
    if cmd == 'list':
        print('\n'.join(listing()) or '(백업 없음)')
    elif cmd == 'restore':
        restore(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        backup()
