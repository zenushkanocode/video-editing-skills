#!/usr/bin/env python3
"""words.json -> captions.json in Anushka's caption system (see references/style-spec.md, "Captions").

Usage:
  PY caption_plan.py <project_dir> [--hero "spend,startup"] [--accent "marketing"] [--emph "Swiggy,NEO"]
                     [--hook 3.0] [--no-caps] [--base 108]

Input  <project>/words.json   [{"text": "Here's", "start": 0.03, "end": 0.29}, ...]  (video-edit transcribe_cut.py)
Output <project>/captions.json {"base_px":108, "phrases":[{"start","end","words":[{"t","text","tier","accent","y"}]}]}

Rules it applies (all measured from her projects):
- one word per caption moment by default; 2-3 word builds for very short words (< 0.14 s) and number + unit chunks
- each phrase stays until the next one starts (no gaps), unless the pause is > 0.8 s
- tiers: base (100%), emph (~145%, lifted), hero (~240%, upper zone). 15-30% of words get emph.
- emphasis = numbers / money / %, words in --emph, acronyms (AI, LLM, YC), capitalised brand words mid-sentence
- hero = words in --hero, else the strongest 1-2 emphasis/content words in the first --hook seconds
- emphasis and hero words are written in CAPS (her habit) unless --no-caps
"""
import argparse
import json
import os
import re

STOP = set("""a an the and or but so to of in on at for with as is are was were be been i i'm i've i'll you your
it it's this that these those my me we our they their them he she his her if then than there here what which who
how when where just also very really can could will would should do does did have has had not no yes from by up
about into over under out more most some any all every one""".split())
UNITS = {'k', 'l', 'lakh', 'lakhs', 'rupees', 'rs', '%', 'percent', 'crore', 'cr', 'month', 'months', 'a', 'per',
         'days', 'day', 'year', 'years', 'emis', 'emi', 'thousand', 'million', 'billion', 'grams', 'x'}
NUM = re.compile(r"^[₹$]?\d[\d,.]*(k|l|cr|%|x|m)?[.,!?]?$", re.I)
ACRO = re.compile(r"^[A-Z]{2,6}s?[.,!?]?$")


def clean(w):
    return re.sub(r"[.,!?;:]+$", "", w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--hero', default='')
    ap.add_argument('--accent', default='')
    ap.add_argument('--emph', default='')
    ap.add_argument('--hook', type=float, default=3.0)
    ap.add_argument('--no-caps', action='store_true')
    ap.add_argument('--base', type=int, default=108)
    a = ap.parse_args()
    proj = os.path.expanduser(a.project)
    words = json.load(open(os.path.join(proj, 'words.json'), encoding='utf-8'))
    words = [dict(w, text=w['text'].strip()) for w in words if w['text'].strip()]
    lst = lambda s: {x.strip().lower() for x in s.split(',') if x.strip()}
    hero_l, acc_l, emph_l = lst(a.hero), lst(a.accent), lst(a.emph)

    # --- score emphasis
    prev_end_punct = True
    for w in words:
        t = w['text']; c = clean(t); lc = c.lower()
        score = 0
        if NUM.match(t) or c.startswith(('₹', '$')):
            score = 5
        elif lc in emph_l:
            score = 4
        elif ACRO.match(c) and lc not in ('i', 'a'):
            score = 3
        elif c[:1].isupper() and not prev_end_punct and lc not in STOP and lc != "i'm":
            score = 2
        w['score'] = score
        prev_end_punct = t.endswith(('.', '!', '?'))
    n = len(words)
    cand = sorted([w for w in words if w['score'] > 0], key=lambda w: -w['score'])
    keep = {id(w) for w in cand[:max(1, int(n * 0.28))]}

    # --- hero words in the hook
    hero_ids = set()
    if hero_l:
        hero_ids = {id(w) for w in words if clean(w['text']).lower() in hero_l}
    else:
        hook = [w for w in words if w['start'] < a.hook and clean(w['text']).lower() not in STOP]
        hook.sort(key=lambda w: (-w['score'], -len(clean(w['text']))))
        hero_ids = {id(w) for w in hook[:2]}
    acc_ids = {id(w) for w in words if clean(w['text']).lower() in acc_l}
    if not acc_l:   # her habit: one accent-font word in the hook (the hero word that is not a number)
        for w in words:
            if id(w) in hero_ids and not NUM.match(w['text']):
                acc_ids = {id(w)}; break

    for w in words:
        w['tier'] = 'hero' if id(w) in hero_ids else ('emph' if id(w) in keep else 'base')

    # --- group into phrases
    phrases, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < n else None
        short = (w['end'] - w['start']) < 0.14 and w['tier'] == 'base'
        unit = nxt is not None and (NUM.match(w['text']) and clean(nxt['text']).lower() in UNITS)
        gap = nxt is None or nxt['start'] - w['end'] > 0.35
        if len(cur) < 3 and not gap and (short or unit) and not w['text'].endswith(('.', '!', '?')):
            continue
        phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)

    out = []
    for k, ph in enumerate(phrases):
        start = ph[0]['start']
        nxt_start = phrases[k + 1][0]['start'] if k + 1 < len(phrases) else None
        last_end = ph[-1]['end']
        end = nxt_start if nxt_start is not None and nxt_start - last_end <= 0.8 else last_end + 0.25
        ws = []
        for w in ph:
            txt = w['text']
            if w['tier'] != 'base' and not a.no_caps:
                txt = txt.upper()
            y = {'base': 1100, 'emph': 1010, 'hero': 470}[w['tier']]
            ws.append({'t': round(w['start'], 3), 'text': txt, 'tier': w['tier'], 'accent': id(w) in acc_ids, 'y': y})
        out.append({'start': round(start, 3), 'end': round(end, 3), 'words': ws})

    res = {'base_px': a.base, 'tiers': {'base': 1.0, 'emph': 1.45, 'hero': 2.4}, 'phrases': out}
    json.dump(res, open(os.path.join(proj, 'captions.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    tiers = [w['tier'] for p in out for w in p['words']]
    singles = sum(1 for p in out if len(p['words']) == 1)
    print(f"captions.json: {len(out)} phrases, {len(tiers)} words, single-word phrases {100 * singles // max(1, len(out))}%, "
          f"emph {tiers.count('emph')}, hero {tiers.count('hero')}, accent {sum(w['accent'] for p in out for w in p['words'])}")
    for p in out[:12]:
        print(f"  {p['start']:6.2f}-{p['end']:6.2f}  " + ' '.join(
            (w['text'] if w['tier'] == 'base' else f"[{w['text']}:{w['tier']}{'*' if w['accent'] else ''}]") for w in p['words']))


if __name__ == '__main__':
    main()
