#!/usr/bin/env python3
"""Check result files before scoring or submitting them.

  python3 scoring/validate.py my-app.json                # format, clip ids, missing clips
  python3 scoring/validate.py --submission my-app.json   # also the setup details a new submission needs
  python3 scoring/validate.py --repo                     # manifest, audio files, licenses and every file in results/

Errors make it exit with status 1. Warnings do not.
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = ('app', 'version', 'run', 'dates', 'note')
SETUP = ('tier', 'install_source', 'phone', 'android_version', 'settings', 'audio_setup')
TIMES = ('harness_latency_s', 'app_log_latency_s', 'stop_to_text_s', 'react_to_text_s')
LICENSES = ('CC0 1.0', 'CC BY 4.0', 'CC BY-SA 4.0', 'CC BY 4.0 (this repository)')
DATE = re.compile(r'^\d{4}-\d\d-\d\d( to \d{4}-\d\d-\d\d)?$')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.\w+')


def read(path):
    """JSON that also refuses a clip id written twice (json.load keeps the last one silently)."""
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError(f'"{k}" appears twice')
            d[k] = v
        return d
    with open(path, encoding='utf-8') as f:
        return json.load(f, object_pairs_hook=pairs)


def check_result(d, manifest, submission=False):
    """Returns (errors, warnings) for one parsed result file."""
    err, warn = [], []
    if not isinstance(d, dict):
        return ['the file must be a JSON object'], warn
    for k in REQUIRED + (SETUP if submission else ()):
        if not isinstance(d.get(k), str) or not d[k].strip():
            err.append(f'"{k}" is missing or empty')
    if isinstance(d.get('dates'), str) and not DATE.match(d['dates']):
        err.append('"dates" must be YYYY-MM-DD or "YYYY-MM-DD to YYYY-MM-DD"')
    clips = d.get('clips')
    if not isinstance(clips, dict) or not clips:
        return err + ['"clips" must be an object with one entry per clip id'], warn
    known = {c['id']: c for c in manifest}
    for cid, v in clips.items():
        if cid not in known:
            err.append(f'{cid}: not a clip id of data/manifest.json')
            continue
        if not isinstance(v, dict):
            err.append(f'{cid}: must be an object')
            continue
        timing_only = 'text' not in v and ('stop_to_text_s' in v or 'react_to_text_s' in v)
        if not timing_only and not isinstance(v.get('text'), str):
            err.append(f'{cid}: "text" must be a string ("" if the app inserted nothing)')
        for k in TIMES:
            t = v.get(k)
            if t is not None and (isinstance(t, bool) or not isinstance(t, (int, float))):
                err.append(f'{cid}: "{k}" must be a number of seconds or null')
        if isinstance(v.get('text'), str) and EMAIL.search(v['text']):
            warn.append(f'{cid}: the text contains an email address, and no clip does')
    if 'latency' not in d.get('run', ''):
        missing = [c['id'] for c in manifest if c['scored'] and c['id'] not in clips]
        if missing:
            warn.append(f'{len(missing)} of {sum(c["scored"] for c in manifest)} scored clips are missing: '
                        'comparisons will use the shared clips only')
        empty = [c for c, v in clips.items() if c in known and known[c]['scored'] and isinstance(v, dict) and v.get('text') == '']
        if empty:
            warn.append(f'{len(empty)} scored clips are empty and count as 100% errors: {", ".join(empty)}')
    return err, warn


def check_manifest(manifest):
    err = []
    ids = [c['id'] for c in manifest]
    if len(set(ids)) != len(ids):
        err.append('duplicate clip ids')
    for c in manifest:
        if not os.path.isfile(os.path.join(ROOT, c['audio'])):
            err.append(f'{c["id"]}: {c["audio"]} does not exist')
        if c['source'].get('license') not in LICENSES:
            err.append(f'{c["id"]}: unexpected license {c["source"].get("license")!r}')
        if c['scored'] and not (c['reference'] and c['reference_formatted']):
            err.append(f'{c["id"]}: scored but has no reference')
        if not c['scored'] and not (c['noise_only'] or c.get('excluded_because')):
            err.append(f'{c["id"]}: not scored and no reason given')
    listed = {os.path.basename(c['audio']) for c in manifest}
    extra = {f for f in os.listdir(os.path.join(ROOT, 'data', 'audio')) if not f.startswith('.')} - listed
    return err + [f'data/audio/{f} is not in the manifest' for f in sorted(extra)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*')
    ap.add_argument('--submission', action='store_true', help='require the setup details: ' + ', '.join(SETUP))
    ap.add_argument('--repo', action='store_true')
    a = ap.parse_args()
    if not a.files and not a.repo:
        ap.error('give at least one file, or --repo')
    manifest = read(os.path.join(ROOT, 'data', 'manifest.json'))
    bad = 0
    todo = list(a.files)
    if a.repo:
        for e in check_manifest(manifest):
            print('ERROR data/manifest.json:', e)
            bad += 1
        todo += sorted(glob.glob(os.path.join(ROOT, 'results', '*', '*.json')))
        todo.append(os.path.join(ROOT, 'scoring', 'example', 'my-app.json'))
    for p in todo:
        name = os.path.relpath(p, ROOT) if os.path.abspath(p).startswith(ROOT + os.sep) else p
        try:
            err, warn = check_result(read(p), manifest, a.submission)
        except (OSError, ValueError) as e:
            err, warn = [str(e)], []
        for e in err:
            print(f'ERROR {name}: {e}')
        if not a.repo:  # published partial runs are documented in results/README.md
            for w in warn:
                print(f'warning {name}: {w}')
        if not err:
            print(f'ok {name}')
        bad += len(err)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
