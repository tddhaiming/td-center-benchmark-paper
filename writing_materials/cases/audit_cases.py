from pathlib import Path
import json,sys,zipfile,hashlib,statistics,os
P=Path(__file__).resolve().parent;M=P.parent.parent;W=M.parent
os.environ['MPLCONFIGDIR']=str(P/'mpl_cache')
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
sys.path.insert(0,str(W/'run_20261101_member1_01/runner'))
from shared_metrics.evaluate import matches
rows=json.loads((W/'run_20261028_benchmark_v1_audit_01/results/manifest_test.json').read_text())
old=json.loads((M/'reviews/final_benchmark_20261123_01/报告与图表/cases.json').read_text())
preds={}
for role in ['A','B','Lead']:
 with zipfile.ZipFile(M/'outgoing/final_dispatch_20261120_01/inbox'/f'RETURN_{role}.zip') as z:
  for n in z.namelist():
   if n.endswith('/test/predictions.json') and '_s06/' in n and '/R1_' in n:preds[n.split('/')[1].removesuffix('_s06')]=json.loads(z.read(n))
names=['R1_frcnn_mobilenet','R1_rtdetr_l','R1_yolov8n','R1_point_resnet18'];labels=['Faster R-CNN','RT-DETR-L','YOLOv8n','Point heatmap'];used=set();chosen={};detail={}
fig,axs=plt.subplots(4,4,figsize=(11,10.5),layout='constrained')
for row_i,cat in enumerate(['All hit','Two centers','All miss','Unmatched']):
 pool=[]
 for r in rows:
  hits=[matches(r,preds[n][r['image_id']],192/7,.25) for n in names];ds=[d for h in hits for s,t,d,o in h if t];fps=[s for h in hits for s,t,d,o in h if not t]
  if cat=='All hit' and len(r['centers'])==1 and len(ds)==4:pool.append((statistics.mean(ds),r['image_id']))
  if cat=='Two centers' and len(r['centers'])==2:pool.append((0,r['image_id']))
  if cat=='All miss' and not ds:pool.append((0,r['image_id']))
  if cat=='Unmatched' and fps:pool.append((-max(fps),r['image_id']))
 med=statistics.median(v for v,i in pool) if cat=='All hit' else 0
 ranked=sorted((abs(v-med) if cat=='All hit' else v,i) for v,i in pool if i not in used)
 iid=ranked[0][1];chosen[cat]=iid;used.add(iid);assert iid==old[cat]
 r=next(r for r in rows if r['image_id']==iid);path=Path('/Volumes/SanDiskE61/SSA-data/datasets')/r['source_relpath'];assert hashlib.sha256(path.read_bytes()).hexdigest()==r['image_sha256']
 detail[cat]={'image_id':iid,'image_sha256':r['image_sha256'],'models':{}}
 for j,(n,label) in enumerate(zip(names,labels)):
  ax=axs[row_i,j];ax.imshow(Image.open(path),cmap='gray');ax.axis('off')
  for x,y in r['centers']:ax.plot(x,y,'+',color='lime',ms=8,mew=1.3)
  for pr in preds[n][iid]:
   if pr['score']>=.25:ax.plot(pr['x'],pr['y'],'o',mfc='none',color='orange',ms=6)
  h=matches(r,preds[n][iid],192/7,.25);tp=sum(t for _,t,_,_ in h);fp=sum(not t for _,t,_,_ in h)
  ax.set_title(f'{label} | {cat}\nTP {tp}, FN {len(r["centers"])-tp}, unmatched {fp}',fontsize=8)
  detail[cat]['models'][n]={'tp':tp,'fn':len(r['centers'])-tp,'unmatched':fp}
fig.suptitle('Fixed seed 06 cases | green +: reference; orange circle: score >= 0.25',fontsize=11)
for ext in ['pdf','png']:fig.savefig(P/('cases_verified.'+ext),dpi=180,bbox_inches='tight')
(P/'case_audit.json').write_text(json.dumps({'selection_reproduced':chosen==old,'details':detail},indent=2));print('PASS: four selection rules reproduced; images hash checked; four-model overlays rebuilt')
