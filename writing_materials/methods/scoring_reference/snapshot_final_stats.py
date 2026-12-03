"""Private scoring after all returns. No model training or inference."""
import json,random,statistics,sys
from pathlib import Path
def publish(root,folder,predictions,*,val_rehearsal=False):
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from PIL import Image
    base=root.parents[2]
    sys.path.insert(0,str(base/'run_20261101_member1_01/runner'))
    from shared_metrics.evaluate import evaluate,matches
    from shared_metrics.box_evaluate import box_scores
    read=lambda p:json.loads(p.read_bytes())
    rows=read(base/'run_20261028_benchmark_v1_audit_01/results'/('manifest_val.json' if val_rehearsal else 'manifest_test.json'))
    expected=99 if val_rehearsal else 121
    assert len(rows)==expected
    dest=folder/('val_report_preview' if val_rehearsal else 'locked_test_results');dest.mkdir(exist_ok=False)
    save=lambda n,v:(dest/n).write_text(json.dumps(v,indent=2,allow_nan=False),encoding='utf-8')
    radius=192/7;gids=sorted({r['group_id'] for r in rows});gt=np.array([sum(len(r['centers']) for r in rows if r['group_id']==g) for g in gids])
    rng=random.Random(271027);draws=[[rng.randrange(len(gids)) for _ in gids] for _ in range(2000)]
    pooled={};boot={};qc={};curves={}
    for job,pred in predictions.items():
        report=evaluate(rows,pred,.25)['metrics'];primary=report[str(radius)]
        qc[job]={'AP':primary['point_AP'],'radii':{k:r['point_AP'] for k,r in report.items()},'diagnostics025':primary}
        if 'point_resnet' not in job:
            for kind in ('native','standard'):
                qc[job][kind]={k:v for k,v in box_scores(rows,pred,kind).items() if k!='coco_output'}
        name,seed=job.rsplit('_s',1);pooled.setdefault(name,{})[seed]=primary['point_AP']
        chunks=[]
        for group in gids:
            hits=[]
            for row in sorted(rows,key=lambda r:r['image_id']):
                if row['group_id']==group:hits.extend(matches(row,pred[row['image_id']],radius))
            chunks.append((np.array([-s for s,t,d,o in hits]),np.array([t for s,t,d,o in hits],dtype=int)))
        def ap(groups):
            neg=np.concatenate([chunks[g][0] for g in groups]);tp=np.concatenate([chunks[g][1] for g in groups])[np.argsort(neg,kind='stable')].cumsum()
            if not len(tp):return 0.
            pre=np.maximum.accumulate((tp/np.arange(1,len(tp)+1))[::-1])[::-1]
            rec=tp/gt[groups].sum()
            return float(np.r_[pre,0][np.searchsorted(rec,np.arange(101)/100)].mean())
        boot[job]=np.array([ap(g) for g in draws])
        if name.startswith('R1_'):
            curve=[]
            for threshold in (.001,.05,.1,.25,.5,.75):
                hits=[d for row in rows for _,t,d,_ in matches(row,pred[row['image_id']],radius,threshold) if t]
                curve.append([threshold,int(gt.sum()-len(hits)),statistics.mean(hits) if hits else None])
            curves[job]=curve
    table={k:dict(seeds=v,mean=statistics.mean(v.values()),sd=statistics.stdev(v.values())) for k,v in pooled.items()}
    y='R1_yolov8n';comparisons=[(n,y) for n in pooled if n!=y and n.startswith(('R1_','R2_'))]+[(f'R3_yolo_f{f}_coco',f'R3_yolo_f{f}_random') for f in (25,50,100) if f'R3_yolo_f{f}_coco' in pooled]
    intervals={}
    for a,b in comparisons:
        vals=np.mean([boot[a+'_s'+s]-boot[b+'_s'+s] for s in ('06','07','22')],axis=0)
        vals.sort();intervals[a+' minus '+b]=[table[a]['mean']-table[b]['mean'],float(vals[49]),float(vals[1949])]
    save('table.json',table);save('per_job.json',qc);save('paired_intervals.json',intervals);save('curves.json',curves)
    label='VALIDATION rehearsal' if val_rehearsal else '2025 holdout';names=[n for n in table if n.startswith('R1_')]
    fig,axes=plt.subplots(1,3,figsize=(13,4))
    for n in names:
        axes[0].errorbar(n[3:],table[n]['mean'],yerr=table[n]['sd'],fmt='o',capsize=3)
        cc=list(zip(*(curves[n+'_s'+s] for s in ('06','07','22'))))
        for i in (1,2):axes[i].plot([c[0][0] for c in cc],[statistics.mean(v[i] for v in c) if all(v[i]!=None for v in c) else np.nan for c in cc],'.-',label=n[3:])
    for ax,title in zip(axes,['Center AP (mean +/- seed SD)','Missed centers vs confidence','Matched mean error (px) vs confidence']):ax.set_title(title)
    axes[0].tick_params(axis='x',labelrotation=25);axes[1].legend(fontsize=7);fig.suptitle(label);fig.tight_layout();fig.savefig(dest/'R1.png',dpi=155);plt.close(fig)
    widths=['R2_yolo_box3',y,'R2_yolo_box7'];fig,axes=plt.subplots(1,2,figsize=(8,4))
    for key,ax in [('AP',axes[0]),('native',axes[1]),('standard',axes[1])]:
        vals=[[qc[n+'_s'+s]['AP'] if key=='AP' else qc[n+'_s'+s][key]['AP_50_95'] for s in ('06','07','22')] for n in widths]
        ax.errorbar([3,5,7],list(map(statistics.mean,vals)),yerr=list(map(statistics.stdev,vals)),label=key,marker='o');ax.legend();ax.set_xlabel('Training box width (deg)')
    axes[0].set_ylabel('Center AP');axes[1].set_ylabel('Box AP50:95');fig.suptitle(label);fig.tight_layout();fig.savefig(dest/'R2.png',dpi=155);plt.close(fig)
    if 'R3_yolo_f25_coco' in table:
        fig,ax=plt.subplots()
        for init in ('coco','random'):
            keys=[f'R3_yolo_f{f}_{init}' for f in (25,50,100)]
            ax.errorbar([25,50,100],[table[k]['mean'] for k in keys],yerr=[table[k]['sd'] for k in keys],label=init,marker='o')
        ax.set_xlabel('Training groups (%)');ax.set_ylabel('Center AP');ax.legend();ax.set_title(label+' | 30 epochs');fig.savefig(dest/'R3.png',dpi=155);plt.close(fig)
    cats=['All hit','Two centers','All miss','Unmatched'];cases={};used=set();fig,axes=plt.subplots(4,len(names),figsize=(10,10))
    for rowaxes,cat in zip(axes,cats):
        pool=[]
        for r in rows:
            iid=r['image_id'];hits=[matches(r,predictions[n+'_s06'][iid],radius,.25) for n in names]
            d=[v for h in hits for _,t,v,_ in h if t];fp=[s for h in hits for s,t,_,_ in h if not t]
            if cat=='All hit' and len(r['centers'])==1 and len(d)==len(names):pool.append((statistics.mean(d),iid))
            if cat=='Two centers' and len(r['centers'])==2:pool.append((0,iid))
            if cat=='All miss' and not d:pool.append((0,iid))
            if cat=='Unmatched' and fp:pool.append((-max(fp),iid))
        med=statistics.median(v for v,i in pool) if cat=='All hit' and pool else 0
        ranked=sorted((abs(v-med) if cat=='All hit' else v,i) for v,i in pool if i not in used)
        for ax in rowaxes:ax.axis('off')
        if not ranked:rowaxes[0].set_title(cat+': none');continue
        iid=ranked[0][1];used.add(iid);cases[cat]=iid;r=next(r for r in rows if r['image_id']==iid)
        for ax,n in zip(rowaxes,names):
            ax.imshow(Image.open(root/'Lead'/('val' if val_rehearsal else 'test')/(iid+'.png')),cmap='gray')
            for x,y in r['centers']:ax.plot(x,y,'+',color='lime')
            for p in predictions[n+'_s06'][iid]:
                if p['score']>=.25:ax.plot(p['x'],p['y'],'o',mfc='none',color='orange',ms=6)
            ax.set_title(n[3:]+' | '+cat,fontsize=7)
    fig.suptitle(label+' | seed 06: green + reference; orange prediction');fig.tight_layout();fig.savefig(dest/'cases.png',dpi=160);plt.close(fig);save('cases.json',cases)
