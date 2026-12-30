#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Everything the Raspberry Pi 4 build adds to the original's files is behind
DSPERATE_PI4 (DS_V3D in a shader), off by default. This proves it.

    tools/pi4/isolation.py check [REF]   every file of the original at REF, with those blocks taken out of ours, is
                                         the original's to the byte. REF: where this branch left upstream/main
    tools/pi4/isolation.py drift REF     after merging a new version: the original's code that one of our blocks
                                         replaces (#else, #if !DSPERATE_PI4) and that is not what it was at REF, our
                                         commit before the merge. Our side of each may need the same change
    tools/pi4/isolation.py strip FILE    FILE without the blocks

An update is: git fetch upstream; git merge upstream/main; check upstream/main; drift ORIG_HEAD; build and test."""
import re, subprocess, sys

# Not code: this fork's own page, its CI's release guard, and the translators' template (tools/i18n_extract.py writes it).
FORK = {'README.md', '.github/workflows/ci.yml', 'po/dsperate.pot'}
CPP, CMAKE = ('.cpp', '.h', '.c', '.vert', '.frag', '.comp', '.glsl', '.inc'), ('CMakeLists.txt', '.cmake')
ON = re.compile(r'^\s*#\s*(?:if\s+DSPERATE_PI4|ifdef\s+DS_V3D)\b')
OFF = re.compile(r'^\s*#\s*(?:if\s+!\s*DSPERATE_PI4|ifndef\s+DS_V3D)\b')


def strip(name, text, replaced=None):
    """`text` as it is without the option. `replaced`: gets what is compiled only then, a string for each block."""
    out = []
    if name.endswith(CMAKE):
        end = None
        for l in text.splitlines(True):
            if end:
                if l.rstrip('\n') == end: end = None
                continue
            m = re.match(r'^(\s*)if\(DSPERATE_PI4\b', l)
            if m: end = m[1] + 'endif()'
            elif not re.match(r'^\s*option\(DSPERATE_PI4\b', l): out.append(l)
        if end: raise ValueError('%s: a block without its end' % name)
        return ''.join(out)
    if not name.endswith(CPP) or not any(ON.match(l) or OFF.match(l) for l in text.splitlines()): return text
    stack = []                                   # per open #if: None, or [kept, the lines kept]
    for l in text.splitlines(True):
        if re.match(r'^\s*#\s*if', l):
            ours = [False, []] if ON.match(l) else [True, []] if OFF.match(l) else None
            stack.append(ours)
            if ours: continue
        elif re.match(r'^\s*#\s*(else|elif)', l) and stack and stack[-1]:
            stack[-1][0] = not stack[-1][0]
            continue
        elif re.match(r'^\s*#\s*endif', l) and stack:
            ours = stack.pop()
            if ours:
                if ours[1] and replaced is not None: replaced.append(''.join(ours[1]))
                continue
        if all(s is None or s[0] for s in stack):
            out.append(l)
            for s in stack:
                if s: s[1].append(l)
    if stack: raise ValueError('%s: a block without its end' % name)
    return ''.join(out)


def git(*a):
    return subprocess.run(['git', *a], check=True, capture_output=True).stdout


def tree(ref):
    return {l.split('\t')[1]: l.split()[2] for l in git('ls-tree', '-r', ref).decode().splitlines()}


def check(ref):
    bad = 0
    files = tree(ref)
    names = list(files)
    missing(names)
    ours = dict(zip(names, git('hash-object', '--no-filters', '--', *names).decode().split()))
    touched = 0
    for n in names:
        if n in FORK or ours.get(n) == files[n]: continue
        touched += 1
        try:
            got = strip(n, open(n, encoding='utf-8').read())
        except (OSError, ValueError, UnicodeDecodeError) as e:
            print('isolation: %s' % e); bad += 1; continue
        if got != git('show', '%s:%s' % (ref, n)).decode():
            print('isolation: %s differs from the original with DSPERATE_PI4 off' % n); bad += 1
    print('isolation: %d files of the original, %d with blocks of ours, %d not the original\'s without them' % (len(files), touched, bad))
    return 1 if bad else 0


def missing(names):
    gone = []
    for n in names:
        try: open(n, 'rb').close()
        except OSError: gone.append(n)
    if gone: sys.exit('isolation: files of the original missing here: ' + ', '.join(gone[:10]))


def drift(ref):
    if git('ls-files', '-u'): sys.exit('isolation: resolve the conflicts first')
    n = 0
    for f in git('ls-files').decode().splitlines():
        if not f.endswith(CPP): continue
        now = []
        try: strip(f, open(f, encoding='utf-8').read(), now)
        except UnicodeDecodeError: continue
        if not now: continue
        was = []
        try: strip(f, git('show', '%s:%s' % (ref, f)).decode(), was)
        except subprocess.CalledProcessError: continue
        for b in now:
            if b not in was:
                n += 1
                print('--- %s: the original now has, where ours stands in for it:\n%s' % (f, b))
    print('isolation: %d replaced pieces of the original changed since %s' % (n, ref))
    return 1 if n else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['check'] and len(a) <= 2:
        sys.exit(check(a[1] if len(a) > 1 else git('merge-base', 'HEAD', 'upstream/main').decode().strip()))
    if a[:1] == ['drift'] and len(a) == 2: sys.exit(drift(a[1]))
    if a[:1] == ['strip'] and len(a) == 2: sys.stdout.write(strip(a[1], open(a[1], encoding='utf-8').read())); sys.exit(0)
    sys.exit(__doc__)
