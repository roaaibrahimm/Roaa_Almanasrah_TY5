"""Score complete six-form OCR variants outside production recognition."""
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'project'),str(ROOT/'tools/harness')]
from app.extraction.validation import normalize_value
from app.extraction.labelled import labelled_values
from scoring import value_equal,field_kind


def normalize(key,value,spec):
    if key=='waybill_number':
        value=labelled_values(value,'form').get(key,value)
    if key=='email':
        match=re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',value)
        value=match[0] if match else None
    return normalize_value(value,spec)


def main():
    data=json.loads((ROOT/'project/state/form_channels.json').read_text(encoding='utf-8'))
    labels=json.loads((ROOT/'project/data/extract_dev/labels.json').read_text(encoding='utf-8'))
    schema=json.loads((ROOT/'project/schemas/form.schema.json').read_text(encoding='utf-8'))
    report=[]
    for channel,psm in [('blue',7),('blue',13),('gray',7),('gray',13),('best',None)]:
        row={'channel':channel,'psm':psm,'correct':0,'total':0,'items':[]}
        for label in labels:
            if label['doc_type']!='form':continue
            fields={}
            for key,readings in data[label['file']].items():
                candidates=[r for r in readings if channel=='best' or r['channel']==channel and r['psm']==psm]
                reading=max(candidates,key=lambda r:r['score'],default={'value':''})
                value=normalize(key,reading['value'],schema['properties'][key])
                fields[key]=value_equal(value,label['fields'][key],field_kind(key,schema['properties'][key],label['fields'][key]),schema['properties'][key])
            row['correct']+=sum(fields.values());row['total']+=len(fields)
            row['items'].append({'file':label['file'],'fields':fields})
        report.append(row)
        print(channel,psm,row['correct'],'/',row['total'])
    out=ROOT/'reports/form_channels/benchmark.json';out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=2),encoding='utf-8')


if __name__=='__main__':main()
