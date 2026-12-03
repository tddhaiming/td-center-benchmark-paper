from pathlib import Path
import os,json,statistics as st,csv,shutil,hashlib
P=Path(__file__).resolve().parent; R=P/'source_data'
os.environ['MPLCONFIGDIR']=str(P/'mpl_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
A=R/'final_benchmark_20261123_01/报告与图表';B=R/'lead_gap_audit_20261129_01';C=R/'supplement_final_intake_20261201_01'
inputs=[]
def load(p):
 inputs.append(p);return json.loads(p.read_text())
t=load(A/'table.json');per=load(A/'per_job.json');ci=load(A/'paired_intervals.json');post=load(R/'critical_review_20261124_01/posthoc_diagnostics.json');v=load(C/'table.json');extra=load(B/'additional_posthoc_statistics.json')
seeds=[6,7,22];rad=[5,10,15,20,192/7,40,80]
fams=['R1_yolov8n','R1_frcnn_mobilenet','R1_rtdetr_l','R1_point_resnet18'];names=dict(zip(fams,['YOLOv8n','Faster R-CNN','RT-DETR-L','Point heatmap']))
widths=['R2_yolo_box3','R1_yolov8n','R2_yolo_box7'];names.update({'R2_yolo_box3':'YOLO 3 deg','R2_yolo_box7':'YOLO 7 deg'})
for f in [25,50,100]:
 for init in ['coco','random']:names[f'R3_yolo_f{f}_{init}']=f'{f}% / {init}'
def save(fig,name):
 for ext in ['pdf','svg','png']:fig.savefig(P/(name+'.'+ext),dpi=220,bbox_inches='tight')
 plt.close(fig)
def vals(f):return np.array([[post['by_job'][f+f'_s{s:02d}']['AP_by_radius'][str(r)] for r in rad] for s in seeds])
def radius(ax,fs,labels):
 for f,label in zip(fs,labels):
  x=vals(f);ax.errorbar(rad,x.mean(0),yerr=x.std(0,ddof=1),marker='o',capsize=2,label=label,lw=1.4)
 ax.axvline(192/7,color='.45',ls='--',lw=1,label='Primary radius (27.43 px)');ax.set(xlabel='Matching radius (original-image pixels)',ylabel='Test centre AP',ylim=(0,1));ax.legend(fontsize=8);ax.grid(alpha=.15)
fig,ax=plt.subplots(figsize=(6.7,4.3),layout='constrained');radius(ax,fams,[names[f] for f in fams]);save(fig,'F_model_tolerance')
fig=plt.figure(figsize=(8.4,6.2),layout='constrained');gs=fig.add_gridspec(2,2);ax=[fig.add_subplot(gs[0,0]),fig.add_subplot(gs[0,1]),fig.add_subplot(gs[1,:])]
for metric,label in [('AP','Centre AP')]:
 z=[[per[f+f'_s{s:02d}'][metric] for s in seeds] for f in widths];ax[0].errorbar([3,5,7],list(map(st.mean,z)),yerr=list(map(st.stdev,z)),marker='o',capsize=3)
ax[0].set(xticks=[3,5,7],xlabel='Training-box width (degrees)',ylabel='Test centre AP',ylim=(0,1),title='(a) Primary radius: 27.43 px')
radius(ax[1],widths,['3 degree box','5 degree box','7 degree box']);ax[1].set_title('(b) Dependence on tolerance')
for field,label in [('native','Native boxes'),('standard','Rebuilt 5-degree boxes')]:
 z=[[per[f+f'_s{s:02d}'][field]['AP_50_95'] for s in seeds] for f in widths];ax[2].errorbar([3,5,7],list(map(st.mean,z)),yerr=list(map(st.stdev,z)),marker='o',capsize=3,label=label)
ax[2].set(xticks=[3,5,7],xlabel='Training-box width (degrees)',ylabel='Box AP50:95',ylim=(0,.25),title='(c) Common 5-degree reference');ax[2].legend(fontsize=8);save(fig,'F_box_width')
fig,ax=plt.subplots(figsize=(6.7,4.2),layout='constrained')
for init,label in [('coco','COCO initialisation'),('random','Random initialisation')]:
 rows=[t[f'R3_yolo_f{f}_{init}'] for f in [25,50,100]];ax.errorbar(range(3),[x['mean'] for x in rows],yerr=[x['sd'] for x in rows],marker='o',capsize=3,label=label)
ax.set_xticks(range(3),['25% groups\n235 images; 131 updates','50% groups\n396 images; 215 updates','100% groups\n863 images; 464 updates']);ax.set(ylabel='Test centre AP (27.43 px)',ylim=(0,.8));ax.legend();save(fig,'F_data_initialisation')
fig,ax=plt.subplots(figsize=(7.3,4.2),layout='constrained')
for i,(k,x) in enumerate(ci.items()):ax.plot(x[1:],[i,i],color='C0');ax.plot(x[0],i,'o',color='C0')
ax.set_yticks(range(len(ci)),[' − '.join(names[z] for z in k.split(' minus ')) for k in ci]);ax.axvline(0,color='.4',ls='--');ax.invert_yaxis();ax.set_xlabel('Test AP difference; paired group-bootstrap 95% interval');save(fig,'S_paired_differences')
fig,ax=plt.subplots(figsize=(7.3,4.1),layout='constrained');xx=np.arange(len(v))
for offset,tag,label in [(-.12,'30','30-epoch recipe'),(.12,'90','90-epoch recipe')]:ax.errorbar(xx+offset,[x[f'AP{tag}_mean'] for x in v.values()],yerr=[x[f'AP{tag}_sd'] for x in v.values()],fmt='o',capsize=3,label=label)
ax.set_xticks(xx,['Faster R-CNN\nCOCO','RT-DETR-L\nCOCO','YOLOv8n\nCOCO','YOLOv8n\nRandom','Heatmap\nImageNet']);ax.set(ylabel='Selected validation centre AP',ylim=(0,.8));ax.legend();save(fig,'S_training_recipes_val')
fig,ax=plt.subplots(figsize=(6.7,3.8),layout='constrained')
z=np.array([[(118-extra['top1_single_image'][f+f'_s{s:02d}']['failures_including_no_output']['10'])/118 for s in seeds] for f in fams]);ax.errorbar(range(4),z.mean(1),yerr=z.std(1,ddof=1),fmt='o',capsize=3);ax.set_xticks(range(4),[names[f] for f in fams]);ax.set(ylabel='Top-1 success fraction within 10 px',ylim=(0,1));save(fig,'S_top1')
fig,ax=plt.subplots(figsize=(7.3,4.2),layout='constrained')
for i,(k,d) in enumerate(extra['paired_group_sensitivity'].items()):ax.plot([d['min'],d['max']],[i,i],color='C0');ax.plot(d['full_sample_mean_delta'],i,'o',color='C1')
ax.set_yticks(range(len(ci)),[' − '.join(names[z] for z in k.split(' minus ')) for k in extra['paired_group_sensitivity']]);ax.axvline(0,color='.4',ls='--');ax.invert_yaxis();ax.set_xlabel('Test AP difference; leave-one-group-out range (not a CI)');save(fig,'S_group_sensitivity')
def table(name,head,rows):
 with (P/(name+'.csv')).open('w',newline='') as f:csv.writer(f).writerows([head]+rows)
 def esc(x):return str(x).replace('&',r'\&').replace('%',r'\%').replace('_',r'\_')
 tex='\\begin{tabular}{'+('l'*len(head))+'}\n\\toprule\n'+' & '.join(map(esc,head))+r' \\'+'\n\\midrule\n'+'\n'.join(' & '.join(map(esc,row))+r' \\' for row in rows)+'\n\\bottomrule\n\\end{tabular}\n'
 (P/(name+'.tex')).write_text(tex)
def fmt(x):return f'{x:.4f}'
table('T_main30',['Model','Seed 06','Seed 07','Seed 22','Mean','Seed SD'],[[names[f],*[fmt(t[f]['seeds'][f'{s:02d}']) for s in seeds],fmt(t[f]['mean']),fmt(t[f]['sd'])] for f in fams])
table('T_box_width',['Width (deg)','AP27.43 mean','SD','AP10 mean','SD'],[[w,fmt(t[f]['mean']),fmt(t[f]['sd']),fmt(vals(f)[:,1].mean()),fmt(vals(f)[:,1].std(ddof=1))] for w,f in zip([3,5,7],widths)])
table('T_data_init',['Group fraction','Init','Mean AP','Seed SD'],[[f'{f}%',init,fmt(t[f'R3_yolo_f{f}_{init}']['mean']),fmt(t[f'R3_yolo_f{f}_{init}']['sd'])] for f in [25,50,100] for init in ['coco','random']])
table('T_val_recipes',['Model','30 mean','30 SD','90 mean','90 SD','Difference'],[[k,*[fmt(x[q]) for q in ['AP30_mean','AP30_sd','AP90_mean','AP90_sd','delta_mean']]] for k,x in v.items()])
table('T_split',['Split','Years','Images','Centres','Groups'],[['Train','2016--2023',863,919,126],['Validation','2024',99,105,16],['Test','2025',121,124,18]])
table('T_matrix',['Question','Comparison','New runs','Reused runs'],[['R1','Four methods x three seeds',12,0],['R2','Three box widths x three seeds',6,3],['R3','Three data fractions x two initialisations x three seeds',18,0]])
for f in fams:
 actual=[per[f+f'_s{s:02d}']['AP'] for s in seeds];assert abs(st.mean(actual)-t[f]['mean'])<1e-12;assert abs(st.stdev(actual)-t[f]['sd'])<1e-12
for src in [A/'Fig5_cases.png',A/'cases.json',C/'Fig3_heatmap_candidate_grid.png',C/'heatmap_selection_grid_diagnostic.json']:
 shutil.copy2(src,P/src.name);inputs.append(src)
(P/'source_manifest.json').write_text(json.dumps([{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in inputs],indent=2))
print('Generated 7 figures x 3 formats, 6 tables x 2 formats; verified R1 means/SD.')
