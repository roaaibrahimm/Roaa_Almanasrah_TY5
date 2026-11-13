"""Private regional OCR experiment; recognition never reads labels or filenames."""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageOps

sys.path[:0] = ["/app", str(Path(__file__).resolve().parents[1] / "project")]
from app.config import Settings
from app.extraction.form_layout import checkbox_rows
from app.ingestion.loaders import pdf_image
from app.ingestion.ocr import preprocess


def candidates(image, source):
    rgb = np.array(ImageOps.exif_transpose(image).convert("RGB"))
    if max(rgb.shape[:2]) > 3400:
        rgb = cv2.resize(rgb, None, fx=3400/max(rgb.shape[:2]), fy=3400/max(rgb.shape[:2]))
    gray0 = cv2.normalize(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),None,0,255,cv2.NORM_MINMAX)
    lines = cv2.HoughLinesP(cv2.Canny(gray0,60,180),1,np.pi/1800,100,minLineLength=gray0.shape[1]//4,maxLineGap=30)
    angles = [] if lines is None else [np.degrees(np.arctan2(y2-y1,x2-x1)) for x1,y1,x2,y2 in lines.reshape(-1,4)
                                      if abs(np.degrees(np.arctan2(y2-y1,x2-x1))) < 12]
    if angles and abs(np.median(angles)) > .15:
        h,w=rgb.shape[:2]
        rgb=cv2.warpAffine(rgb,cv2.getRotationMatrix2D((w/2,h/2),float(np.median(angles)),1),(w,h),borderValue=(255,255,255))
    with preprocess(image) as prepared:
        gray=np.array(prepared)
    r,g,b=rgb.astype(np.int16).transpose(2,0,1)
    blue=np.where((b-r>18)&(b-g>5)&(b>55),0,255).astype(np.uint8)
    rows=checkbox_rows(gray)
    pairs=[(a,b) for a in rows for b in rows if len(a)==4 and len(b)==2
           and 35<np.mean([v[1] for v in b])-np.mean([v[1] for v in a])<gray.shape[0]*.22]
    if len(pairs)!=1:
        return {}
    claim,currency=pairs[0]
    y4=float(np.mean([y+h/2 for _,y,_,h in claim])); y6=float(np.mean([y+h/2 for _,y,_,h in currency]))
    step=(y6-y4)/2
    rtl=sum("\u0600"<=c<="\u06ff" for c in source)/max(len(source),1)>.15
    w=gray.shape[1]
    left=int(w*.035) if rtl else max(0,min(a[0] for a in claim)-int(step*.3))
    right=min(w,max(x+bw for x,_,bw,_ in claim)+int(step*.6)) if rtl else int(w*.97)
    result={}
    for row,key in [(1,"waybill_number"),(2,"claimant_name"),(3,"mobile"),(5,"declared_value"),
                    (7,"weight_kg"),(8,"incident_date"),(9,"email")]:
        center=y4+(row-4)*step
        top,bottom=max(0,int(center-step*.48)),min(gray.shape[0],int(center+step*.32))
        readings=[]
        for channel,canvas in [("blue",blue),("gray",gray)]:
            region=canvas[top:bottom,left:right]
            _,ink=cv2.threshold(region,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
            if channel=="gray":
                horizontal=cv2.morphologyEx(ink,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(max(20,region.shape[1]//3),1)))
                ink=cv2.subtract(ink,horizontal)
            count,labels,stats,_=cv2.connectedComponentsWithStats(ink,8)
            for i in range(1,count):
                if stats[i,cv2.CC_STAT_AREA]<3:
                    ink[labels==i]=0
            yy,xx=np.where(ink>0)
            if len(xx)<30:
                continue
            region=255-ink[max(0,yy.min()-3):yy.max()+4,max(0,xx.min()-3):xx.max()+4]
            region=cv2.copyMakeBorder(region,12,12,12,12,cv2.BORDER_CONSTANT,value=255)
            scale=min(3.,120/region.shape[0])
            region=cv2.resize(region,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
            for psm in (7,13):
                config=f"--psm {psm}"
                whitelist={"waybill_number":"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789","mobile":"0123456789",
                           "declared_value":"0123456789.","weight_kg":"0123456789.","incident_date":"0123456789/.-"}
                if key in whitelist:
                    config+=" -c tessedit_char_whitelist="+whitelist[key]
                lang="ara" if rtl and key=="claimant_name" else "eng"
                data=pytesseract.image_to_data(region,lang=lang,config=config,output_type=pytesseract.Output.DICT,timeout=8)
                words=[(t,float(c)) for t,c in zip(data['text'],data['conf']) if t.strip()]
                readings.append({"channel":channel,"psm":psm,"value":" ".join(t for t,_ in words),
                                 "score":float(np.mean([max(0,c) for _,c in words]))/100 if words else 0.})
        result[key]=readings
    return result


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args()
    settings=Settings()
    texts=json.loads(Path('/state/extraction_ocr.json').read_text(encoding='utf-8'))
    output={}
    for path in sorted((settings.data_dir.parent/'extract_dev').glob('form_*')):
        image=pdf_image(path,0,settings.ocr_dpi) if path.suffix=='.pdf' else Image.open(path)
        try:
            output[path.name]=candidates(image,texts[path.name][0]['text'])
        finally:
            image.close()
        Path(args.out).write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
        print(path.name,'complete',flush=True)


if __name__=='__main__':
    main()
