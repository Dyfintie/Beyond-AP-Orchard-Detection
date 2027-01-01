"""Recompute the primary tables of the Haly.ID preprint. Requires NumPy only."""
import csv
from itertools import chain
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
THRESHOLDS = np.linspace(.50, .95, 10)
SEEDS = (42, 43, 44)

def rows(name):
    with (ROOT / (name + '.csv')).open(newline='') as f:
        yield from csv.DictReader(f)

def inputs():
    labels, dates = defaultdict(list), {}
    predictions = defaultdict(lambda: defaultdict(list))
    for r in rows('reference'):
        labels[r['frame']].append([float(r[k]) for k in 'xywh'])
        dates[r['frame']] = r['date']
    for r in chain(rows('predictions2022'),rows('predictions2023')):
        predictions[r['method']][r['frame']].append(
            [float(r[k]) for k in ('score','x','y','w','h')])
    for r in rows('factors'):
        for key, boxes in predictions['frozen'].items():
            out = predictions[r['method']][key]
            for score, x, y, w, h in boxes:
                a, b = w * float(r['width']), h * float(r['height'])
                left, top = max(0,x+(w-a)/2), max(0,y+(h-b)/2)
                right, bottom = min(5184,x+(w+a)/2), min(3888,y+(h+b)/2)
                out.append([score,left,top,right-left,bottom-top])
    return labels, dates, predictions

def score(labels, predictions, keys, cutoff=.50):
    """Greedy one-to-one matching for each IoU, single class, all areas."""
    matches = [set() for _ in THRESHOLDS]
    flags, scores, results = set(), [], []
    total = sum(len(labels[k]) for k in keys)
    for k in sorted(keys):
        truth = np.array(labels[k])
        pred = np.array(sorted(predictions.get(k,[]),key=lambda b:-b[0])[:100]).reshape(-1,5)
        if len(pred) and pred[0,0] >= cutoff:
            flags.add(k)
        lo = np.maximum(pred[:,None,1:3],truth[None,:,:2])
        hi = np.minimum(pred[:,None,1:3]+pred[:,None,3:],truth[None,:,:2]+truth[None,:,2:])
        inter = np.maximum(hi-lo,0).prod(axis=2)
        iou = inter/(pred[:,None,3:].prod(axis=2)+truth[None,:,2:].prod(axis=2)-inter)
        correct = np.zeros((len(pred),10),dtype=bool)
        for t, minimum in enumerate(THRESHOLDS):
            used = set()
            for i in np.flatnonzero((iou >= minimum).any(axis=1)):
                best = max(((v,j) for j,v in enumerate(iou[i]) if j not in used and v >= minimum),
                           default=None)
                if best is not None:
                    used.add(best[1])
                    correct[i,t] = True
                    if pred[i,0] >= cutoff:
                        matches[t].add((k,best[1]))
        scores.extend(pred[:,0])
        results.append(correct)
    hits = np.concatenate(results)[np.argsort(-np.array(scores),kind='stable')].cumsum(axis=0)
    prec = hits / np.arange(1,len(scores)+1)[:,None]
    envelope = np.maximum.accumulate(prec[::-1],axis=0)[::-1]
    ap = []
    for t in range(10):
        ix = np.searchsorted(hits[:,t]/total,np.linspace(0,1,101))
        ap.append(envelope[ix[ix<len(scores)],t].sum()/101)
    return 100*np.mean(ap), matches[0], matches[5], flags

def summaries():
    labels, dates, preds = inputs()
    for year in ('2022','2023','omit20'):
        keys = [k for k,d in dates.items() if
                (d.startswith('2023') and d!='2023-09-20' if year=='omit20' else d.startswith(year))]
        _, old, old_strict, seen = score(labels,preds['frozen'],keys)
        for m in ['frozen']+[a+str(s) for a in ('ratio','paired','box','partial') for s in SEEDS]:
            ap, hits, strict, flags = score(labels,preds[m],keys)
            new = hits-old
            yield dict(year=year,method=m,ap=ap,m50=len(hits),m75=len(strict),flags=len(flags),
                       correct_frames=len({k for k,j in hits}),coverage=sum(len(labels[k]) for k in flags),
                       opened=len(flags-seen),cleared=len(seen-flags),gained=len(new),lost=len(old-hits),
                       gained_new=sum(k not in seen for k,j in new),strict_gained=len(strict-old_strict),
                       strict_previously_matched=len((strict-old_strict)&old))

def audit():
    results = list(summaries())
    print(*results[0].keys(),sep=',')
    for r in results:
        print(*(round(v,5) if k=='ap' else v for k,v in r.items()),sep=',')
    box = [r for r in results if r['year']=='2023' and r['method'].startswith('box')]
    assert round(np.mean([r['ap'] for r in box]),2)==33.71
    assert sum(r['strict_previously_matched'] for r in box)==154
    assert sum(r['strict_gained'] for r in box)==163
    assert all(r['opened']==r['cleared']==0 for r in results if not r['method'].startswith('partial'))
    for year in ('2022','2023'):
        panel = [r for r in rows('panel') if r['year']==year]
        for arm in ('box','partial'):
            for s in SEEDS:
                m = arm+str(s)
                old = {r['index'] for r in panel if int(r['frozen'])}
                new = {r['index'] for r in panel if int(r[m])}
                if arm=='box':
                    assert old==new
                print('panel',year,m,'flags, opened, cleared',len(new),len(new-old),len(old-new))
        scores = [float(r['score']) for r in rows('maxima') if r['year']==year]
        print('archive',year,len(scores),'flags at 0.50 and 0.30',
              sum(x>=.5 for x in scores),sum(x>=.3 for x in scores))

if __name__=='__main__':
    audit()
