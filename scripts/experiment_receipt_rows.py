"""Read receipt rows/columns geometrically, without labels/model ground truth."""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pytesseract
from PIL import Image,ImageOps

sys.path[:0]=['/app',str(Path(__file__).resolve().parents[1]/'project')]
from app.config import Settings
from app.ingestion.loaders import pdf_image
from app.ingestion.ocr import preprocess


def read_region(region,lang='eng',numeric=False):
    if not region.size:return ''
    region=cv2.copyMakeBorder(region,5,5,8,8,cv2.BORDER_CONSTANT,value=255)
    scale=min(3.,100/region.shape[0])
    region=cv2.resize(region,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    config='--psm 7'
    if numeric:config+=' -c tessedit_char_whitelist=0123456789.'
    return pytesseract.image_to_string(region,lang=lang,config=config,timeout=8).strip()


def receipt_canvas(image):
    gray=np.array(ImageOps.grayscale(ImageOps.exif_transpose(image)))
    _,paper=cv2.threshold(gray,150,255,cv2.THRESH_BINARY)
    contours,_=cv2.findContours(paper,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        contour=max(contours,key=cv2.contourArea)
        if .35<cv2.contourArea(contour)/gray.size<.96:
            polygon=cv2.approxPolyDP(contour,.02*cv2.arcLength(contour,True),True)
            points=polygon.reshape(4,2).astype(np.float32) if len(polygon)==4 else cv2.boxPoints(cv2.minAreaRect(contour))
            sums,diffs=points.sum(axis=1),np.diff(points,axis=1).ravel()
            ordered=np.array([points[np.argmin(sums)],points[np.argmin(diffs)],points[np.argmax(sums)],points[np.argmax(diffs)]])
            w=int(max(np.linalg.norm(ordered[1]-ordered[0]),np.linalg.norm(ordered[2]-ordered[3])))
            h=int(max(np.linalg.norm(ordered[3]-ordered[0]),np.linalg.norm(ordered[2]-ordered[1])))
            matrix=cv2.getPerspectiveTransform(ordered,np.array([[0,0],[w-1,0],[w-1,h-1],[0,h-1]],np.float32))
            gray=cv2.warpPerspective(gray,matrix,(w,h),borderValue=255)
    if gray.shape[1]<1500:
        scale=1500/gray.shape[1];gray=cv2.resize(gray,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    k=max(25,gray.shape[1]//20)
    background=cv2.morphologyEx(gray,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    gray=cv2.divide(gray,np.maximum(background,1),scale=255)
    with preprocess(Image.fromarray(gray)) as prepared:gray=np.array(prepared)
    return gray


def read_rows(image,rtl,clean=False,flatten=False):
    if flatten:gray=receipt_canvas(image)
    else:
        with preprocess(image,clean=clean) as prepared:gray=np.array(prepared)
    _,ink=cv2.threshold(gray,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    h,w=gray.shape
    horizontal=cv2.morphologyEx(ink,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(max(20,w//3),1)))
    ink=cv2.subtract(ink,horizontal)
    active=np.sum(ink[:,int(w*.02):int(w*.98)]>0,axis=1)>max(10,w*.025)
    active=cv2.morphologyEx(active.astype(np.uint8).reshape(-1,1),cv2.MORPH_CLOSE,np.ones((max(4,int(w*.006)),1),np.uint8)).ravel()>0
    transitions=np.diff(np.r_[False,active,False].astype(int))
    result=[]
    for top,bottom in zip(np.where(transitions==1)[0],np.where(transitions==-1)[0]):
        if bottom-top<5:continue
        margin=max(4,int(w*.008))
        region=gray[max(0,top-margin):min(h,bottom+margin),:]
        left=region[:,int(w*.015):int(w*.5)]
        value=region[:,:int(w*.3)] if rtl else region[:,int(w*.74):]
        desc=region[:,int(w*.32):] if rtl else region[:,:int(w*.73)]
        result.append({'y':int(top),'height':int(bottom-top),
                       'text':read_region(region,'ara' if rtl else 'eng'),
                       'latin':read_region(left) if rtl else '',
                       'amount':read_region(value,numeric=True),
                       'description':read_region(desc,'ara' if rtl else 'eng')})
    return result


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--clean',action='store_true');ap.add_argument('--flatten',action='store_true');args=ap.parse_args()
    s=Settings();texts=json.loads(Path('/state/extraction_ocr.json').read_text(encoding='utf-8'))
    out={}
    for path in sorted((s.data_dir.parent/'extract_dev').glob('receipt_*')):
        text=texts[path.name][0]['text'];rtl=sum('\u0600'<=c<='\u06ff' for c in text)/max(len(text),1)>.15
        image=pdf_image(path,0,s.ocr_dpi) if path.suffix=='.pdf' else Image.open(path)
        try:out[path.name]={'rtl':rtl,'rows':read_rows(image,rtl,args.clean,args.flatten)}
        finally:image.close()
        Path(args.out).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
        print(path.name,'rows',len(out[path.name]['rows']),flush=True)


if __name__=='__main__':main()
