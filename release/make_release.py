#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble the GitHub Release assets of z50-apps-menu from files given as arguments.

The firmware image WO-A1 (EG1630WO-A1.BIN) is never stored in the git tree: build it from
an exact WO base image with wo-a1/build_apps_early_label.py (see wo-a1/README.md), then hand
the resulting file to this script. It verifies the known SHA-256, copies the asset into the
output directory and writes a SHA256SUMS.txt next to it. Standard library only.

Usage:
  python -I -B -X utf8 make_release.py --asset <path-to-EG1630WO-A1.BIN> [--out-dir out]

The output directory is created on demand and is .gitignored (release artifacts do not
belong in the tree).
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

KNOWN_ASSETS = {
    'EG1630WO-A1.BIN': 'aed06ed4dcc32881b6512f4e25bc991e88dc9e57aae994d5984cac0688849cc7',
}


def sha256_of(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--asset', type=Path, action='append', required=True,
                    help='file to ship (repeatable), e.g. the built EG1630WO-A1.BIN')
    ap.add_argument('--out-dir', type=Path, default=Path(__file__).resolve().parent / 'out',
                    help='output directory (default: release/out, gitignored)')
    a = ap.parse_args()

    a.out_dir.mkdir(parents=True, exist_ok=True)
    lines = []
    for src in a.asset:
        name = Path(src).name
        digest = sha256_of(src)
        expected = KNOWN_ASSETS.get(name)
        status = 'ok'
        if expected is None:
            status = 'UNKNOWN FILE (not a known release asset of this repository)'
        elif digest != expected:
            status = 'SHA-256 MISMATCH (expected %s)' % expected
        print('%s  %s  %s' % (digest, name, status))
        if 'MISMATCH' in status:
            print('refusing to ship: the file does not match the documented WO-A1 image',
                  file=sys.stderr)
            return 2
        shutil.copyfile(src, a.out_dir / name)
        lines.append('%s  %s' % (digest, name))
    sums = a.out_dir / 'SHA256SUMS.txt'
    sums.write_text('\n'.join(lines) + '\n', encoding='ascii')
    print('wrote %s (%d asset(s))' % (sums, len(lines)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
