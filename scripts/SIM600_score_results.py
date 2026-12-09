#!/usr/bin/env python3
"""Score Google Sensitive Data Protection GCS 'Save to Cloud Storage' textproto exports.
Usage: python3 SIM600_score_results.py A.txt B.txt [ground_truth.csv]
Requires Python 3 standard library only. Does not access the network.
"""
import csv,re,sys,collections
from pathlib import Path
UUID_RE=re.compile(r'(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b')

def blocks(s):
    p=0
    while True:
        m=re.search(r'\bfindings\s*\{',s[p:])
        if m is None:break
        start=p+m.start(); opener=p+m.end()-1
        depth=0; in_quote=False; escaped=False
        end=None
        for i in range(opener,len(s)):
            c=s[i]
            if in_quote:
                if escaped: escaped=False
                elif c=='\\':escaped=True
                elif c=='"':in_quote=False
            elif c=='"':in_quote=True
            elif c=='{':depth+=1
            elif c=='}':
                depth-=1
                if depth==0:
                    end=i+1;break
        if end is None:raise ValueError('Unterminated findings block')
        yield s[start:end]
        p=end

def parse(path):
    data=Path(path).read_text(encoding='utf-8')
    found=collections.defaultdict(set)
    ignored=[]
    for block in blocks(data):
        q=re.search(r'\bquote:\s*"([^"\n]*)"',block)
        t=re.search(r'\binfo_type\s*\{\s*name:\s*"([^"]+)"',block)
        if t is None:continue
        match=UUID_RE.search(q.group(1)) if q else None
        if match:found[match.group().lower()].add(t.group(1))
        else:ignored.append(t.group(1))
    return found,ignored

def metric(tp,fp,fn,tn):
    p=tp/(tp+fp) if tp+fp else 0
    r=tp/(tp+fn) if tp+fn else 0
    f1=2*p*r/(p+r) if p+r else 0
    return f'TP={tp} FP={fp} FN={fn} TN={tn}  Precision={p:.3f} Recall={r:.3f} F1={f1:.3f}'

def main():
    if len(sys.argv) not in (3,4):
        print(__doc__);sys.exit(2)
    a,miss_a=parse(sys.argv[1]);b,miss_b=parse(sys.argv[2]);gt=Path(sys.argv[3] if len(sys.argv)==4 else 'SIM600_main_ground_truth_DO_NOT_UPLOAD.csv')
    with gt.open(encoding='utf-8-sig',newline='') as f:truth=list(csv.DictReader(f))
    known={r['identifier'].lower() for r in truth}
    for tag,db,ignored in [('A',a,miss_a),('B',b,miss_b)]:
        extra=set(db)-known
        print(f'{tag}: {sum(map(len,db.values()))} UUID-to-infoType matches; {len(ignored)} other quote findings; {len(extra)} UUIDs outside facit')
        if extra:print('  Example unmatched:',list(sorted(extra))[:5])
    outfile=gt.parent/('SIM600_pilot_scored_results.csv' if 'pilot' in gt.name else 'SIM600_main_scored_results.csv')
    with outfile.open('w',encoding='utf-8',newline='') as f:
        cols=['record_id','identifier_type','context_group','ground_truth_patient','A_detected_generic','A_detected_medical_record','B_detected_generic','B_detected_medical_record','B_detected_CUSTOM_PATIENT_ID']
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for r in truth:
            id=r['identifier'].lower(); ta=a.get(id,set());tb=b.get(id,set())
            w.writerow(dict(record_id=r['record_id'],identifier_type=r.get('identifier_type',r.get('source_file','')),context_group=r.get('context_group','pilot'),ground_truth_patient=r['is_patient_identifier'],A_detected_generic=int('GENERIC_ID' in ta),A_detected_medical_record=int('MEDICAL_RECORD_NUMBER' in ta),B_detected_generic=int('GENERIC_ID' in tb),B_detected_medical_record=int('MEDICAL_RECORD_NUMBER' in tb),B_detected_CUSTOM_PATIENT_ID=int('CUSTOM_PATIENT_ID' in tb)))
    print('Saved:',outfile)
    print('\nPatient-specific evaluation: A = MEDICAL_RECORD_NUMBER only; B = CUSTOM_PATIENT_ID (different detector capability)')
    for tag,detectors,db in [('A',{'MEDICAL_RECORD_NUMBER'},a),('B',{'CUSTOM_PATIENT_ID'},b)]:
        tp=fp=fn=tn=0
        for r in truth:
            positive=int(bool(detectors & db.get(r['identifier'].lower(),set())))
            actual=int(r['is_patient_identifier'])
            if actual and positive:tp+=1
            elif not actual and positive:fp+=1
            elif actual and not positive:fn+=1
            else:tn+=1
        print(tag,metric(tp,fp,fn,tn))
    print('\nExploratory broad-screening proxy: A = GENERIC_ID or MEDICAL_RECORD_NUMBER (NOT a real patient label).')
    tp=fp=fn=tn=0
    for r in truth:
        positive=int(bool({'GENERIC_ID','MEDICAL_RECORD_NUMBER'} & a.get(r['identifier'].lower(),set())))
        actual=int(r['is_patient_identifier'])
        if actual and positive:tp+=1
        elif not actual and positive:fp+=1
        elif actual and not positive:fn+=1
        else:tn+=1
    print('A broad proxy',metric(tp,fp,fn,tn))
    print('\nPer context stratum, CUSTOM_PATIENT_ID hits:')
    for ctx in ['explicit','indirect','neutral']:
        group=[r for r in truth if r.get('context_group','pilot')==ctx]
        hit=[r for r in group if 'CUSTOM_PATIENT_ID' in b.get(r['identifier'].lower(),set())]
        print(ctx,len(hit),'/',len(group),'  patients',sum(int(r['is_patient_identifier']) for r in hit),'/',sum(int(r['is_patient_identifier']) for r in group))

if __name__=='__main__':main()
