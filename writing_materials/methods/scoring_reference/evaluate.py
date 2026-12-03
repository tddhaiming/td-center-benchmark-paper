"""Shared point evaluator v0.1. Greedy score-order one-to-one matching, original pixels."""
import argparse, json, math
from collections import defaultdict
from pathlib import Path

def validate(rows, predictions):
    ids={r['image_id'] for r in rows}
    assert set(predictions)==ids, 'Missing/extra image IDs; empty detections must be [].'
    for iid, ps in predictions.items():
        assert len(ps)<=100, 'Export at most 100 predictions per image.'
        for p in ps:
            assert all(math.isfinite(p[k]) for k in ['x','y','score'])
            assert 0<=p['x']<=640 and 0<=p['y']<=640 and 0<=p['score']<=1

def matches(row, ps, radius, threshold=0):
    used=set(); result=[]
    for order,p in enumerate(sorted(ps,key=lambda p:-p['score'])[:100]):
        if p['score']<threshold: continue
        candidates=[(math.dist((p['x'],p['y']),q),j) for j,q in enumerate(row['centers']) if j not in used]
        d,j=min(candidates,default=(float('inf'),-1))
        hit=d<=radius
        if hit: used.add(j)
        result.append((p['score'],int(hit),d if hit else None,order))
    return result

def evaluate(rows,predictions,threshold=0.5):
    validate(rows,predictions)
    out={}
    for radius in [20,192/7,40,80]:
        allpred=[]; groups=defaultdict(lambda:dict(tp=0,fp=0,gt=0,dist=[]))
        for r in rows:
            allpred.extend((s,t,r['image_id'],o) for s,t,d,o in matches(r,predictions[r['image_id']],radius))
            g=groups[r['group_id']]; g['gt']+=len(r['centers'])
            for s,t,d,o in matches(r,predictions[r['image_id']],radius,threshold):
                g['tp']+=t; g['fp']+=1-t
                if t:g['dist'].append(d)
        allpred.sort(key=lambda x:(-x[0],x[2],x[3]))
        total=sum(len(r['centers']) for r in rows); tp=0; prec=[]; rec=[]
        for k,(_,t,_,_) in enumerate(allpred,1):
            tp+=t; prec.append(tp/k); rec.append(tp/total)
        for i in range(len(prec)-2,-1,-1):prec[i]=max(prec[i],prec[i+1])
        # 101-point interpolated AP, point-distance criterion; NOT COCO box AP.
        ap=sum(next((p for p,r in zip(prec,rec) if r>=q/100),0) for q in range(101))/101
        rr=[g['tp']/g['gt'] for g in groups.values()]
        ff=[2*g['tp']/(g['gt']+g['tp']+g['fp']) for g in groups.values()]
        ds=[d for g in groups.values() for d in g['dist']]
        out[str(radius)]=dict(point_AP=ap,group_mean_recall=sum(rr)/len(rr),group_mean_F1=sum(ff)/len(ff),
              unmatched_predictions_per_image=sum(g['fp'] for g in groups.values())/len(rows),
              matched_mean_error_px=sum(ds)/len(ds) if ds else None,groups=dict(groups))
    return dict(threshold=threshold,n_images=len(rows),n_targets=sum(len(r['centers']) for r in rows),metrics=out)

def select_threshold(rows,predictions):
    # One threshold selected on development data only; high threshold wins ties.
    return max([i/100 for i in range(101)],key=lambda t:(evaluate(rows,predictions,t)['metrics']['20']['group_mean_F1'],t))

def main():
    a=argparse.ArgumentParser();a.add_argument('--manifest',required=True);a.add_argument('--predictions',required=True)
    a.add_argument('--role',required=True);group=a.add_mutually_exclusive_group()
    group.add_argument('--threshold',type=float);group.add_argument('--select-on-dev',action='store_true');group.add_argument('--threshold-file')
    a.add_argument('--out',required=True)
    x=a.parse_args();rows=[r for r in json.loads(Path(x.manifest).read_text()) if r['role']==x.role]
    if not rows:raise ValueError('No rows for requested role')
    pred=json.loads(Path(x.predictions).read_text())
    if x.select_on_dev:
        if x.role!='dev':raise ValueError('Threshold selection is restricted to dev')
        threshold=select_threshold(rows,pred)
    elif x.threshold_file:
        source=json.loads(Path(x.threshold_file).read_text())
        if source.get('role')!='dev' or source.get('threshold_method')!='selected_on_dev':raise ValueError('Threshold file must be selected on dev')
        threshold=source['threshold']
    else:threshold=.5 if x.threshold is None else x.threshold
    if not 0<=threshold<=1:raise ValueError('Threshold must be between 0 and 1')
    result=evaluate(rows,pred,threshold);result['role']=x.role
    result['threshold_method']='selected_on_dev' if x.select_on_dev else ('loaded_from_dev' if x.threshold_file else 'fixed')
    out=Path(x.out).resolve();root=Path(__file__).resolve().parents[1]
    if root not in out.parents:raise ValueError('Output must be within the project run')
    if out.exists():raise FileExistsError(out)
    out.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='metrics'}))
if __name__=='__main__':main()
