"""Official COCO box AP on canonical boxes, plus standardized point-derived boxes."""
import argparse, contextlib, io, json, math, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'deps'))
from .evaluate import validate
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

def clip_box(box):
    x1,y1,x2,y2=map(float,box)
    if not all(math.isfinite(x) for x in [x1,y1,x2,y2]) or x2<=x1 or y2<=y1:
        raise ValueError('Invalid bbox_xyxy')
    x1=max(0,min(640,x1));x2=max(0,min(640,x2));y1=max(0,min(640,y1));y2=max(0,min(640,y2))
    if x2<=x1 or y2<=y1:raise ValueError('Empty bbox after clipping')
    return [x1,y1,x2-x1,y2-y1]

def box_scores(rows,predictions,kind):
    validate(rows,predictions)
    if kind not in ['native','standard']:raise ValueError(kind)
    images=[];gt=[];detections=[]
    for i,r in enumerate(rows,1):
        images.append(dict(id=i,file_name=r['image_id'],width=640,height=640))
        for bbox in r['boxes_xywh']:
            gt.append(dict(id=len(gt)+1,image_id=i,category_id=1,bbox=bbox,area=bbox[2]*bbox[3],iscrowd=0))
        for p in sorted(predictions[r['image_id']],key=lambda x:-x['score'])[:100]:
            if kind=='native':
                if 'bbox_xyxy' not in p:raise ValueError('Native box missing; do not substitute standard box')
                bbox=clip_box(p['bbox_xyxy'])
                # The point must represent this detection's actual box center, before image-edge clipping.
                x1,y1,x2,y2=p['bbox_xyxy']
                if abs(p['x']-(x1+x2)/2)>0.01 or abs(p['y']-(y1+y2)/2)>0.01:
                    raise ValueError('Point and native box center differ')
            else:
                h=160/7; bbox=clip_box([p['x']-h,p['y']-h,p['x']+h,p['y']+h])
            detections.append(dict(image_id=i,category_id=1,bbox=bbox,score=float(p['score'])))
    if not detections:
        return dict(kind=kind,AP_50_95=0.0,AP_50=0.0,AP_75=0.0,n_predictions=0)
    capture=io.StringIO()
    with contextlib.redirect_stdout(capture):
        c=COCO();c.dataset=dict(info={},images=images,annotations=gt,categories=[dict(id=1,name='TD')]);c.createIndex()
        dt=c.loadRes(detections);e=COCOeval(c,dt,'bbox');e.params.imgIds=[x['id'] for x in images]
        e.params.maxDets=[1,10,100];e.evaluate();e.accumulate();e.summarize()
    return dict(kind=kind,AP_50_95=float(e.stats[0]),AP_50=float(e.stats[1]),AP_75=float(e.stats[2]),
                n_predictions=len(detections),coco_output=capture.getvalue())

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',required=True);ap.add_argument('--predictions',required=True)
    ap.add_argument('--role',required=True);ap.add_argument('--kind',choices=['standard','native'],required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();rows=[r for r in json.loads(Path(a.manifest).read_text()) if r['role']==a.role]
    result=box_scores(rows,json.loads(Path(a.predictions).read_text()),a.kind)
    out=Path(a.out).resolve();assert ROOT in out.parents,'Output must be under the project run'
    if out.exists():raise FileExistsError(out)
    out.write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='coco_output'}))
if __name__=='__main__':main()
