#!/usr/bin/env python3
"""Standalone citation verification and factual comparison helper."""
import argparse, json, re, sys

def norm(s): return re.sub(r'\s+',' ',s or '').strip().casefold()
def load(p): return json.load(open(p,encoding='utf-8'))
def verify(index,citations):
 pages={str(p.get('page')):p for p in index.get('pages',[])}; out=[]
 for c in citations:
  p=pages.get(str(c.get('page'))); excerpt=c.get('excerpt',''); exists=bool(p and excerpt and norm(excerpt) in norm(p.get('text','')))
  out.append({'document':index.get('file'),'page':c.get('page'),'excerpt':excerpt,'page_exists':bool(p),'excerpt_found_verbatim':exists,'verified':exists})
 return out

def facts(index):
 text='\n'.join(p.get('text','') for p in index.get('pages',[]))
 patterns=[('duration',r'\b(?:term|period|duration)\b.{0,90}?\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|eighteen|twenty|twenty-four|thirty|sixty|ninety)\s+(?:calendar |business )?(?:days?|months?|years?)\b'),('notice_period',r'\b(?:at least |no less than )?(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|thirty|sixty|ninety)\s+(?:calendar |business )?days?\s+(?:prior |before |after )?(?:written )?notice\b|\b(?:at least |no less than )?(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|thirty|sixty|ninety)\s+(?:calendar |business )?days? before the end\b'),('percentage',r'\b\d+(?:\.\d+)?\s*%'),('currency_amount',r'(?:[$€£]|\b(?:USD|EUR|GBP|EGP)\s*)\s?\d[\d,]*(?:\.\d{1,2})?')]
 out={}
 for name,pat in patterns:
  out[name]=sorted(set(re.findall(pat,text,re.I)))
 return out

def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
 v=sub.add_parser('verify'); v.add_argument('index'); v.add_argument('citations')
 c=sub.add_parser('compare'); c.add_argument('index_a'); c.add_argument('index_b')
 a=ap.parse_args()
 if a.cmd=='verify':
  result=verify(load(a.index),load(a.citations)); print(json.dumps({'results':result,'all_verified':all(x['verified'] for x in result)},ensure_ascii=False,indent=2)); sys.exit(0 if all(x['verified'] for x in result) else 1)
 A,B=load(a.index_a),load(a.index_b)
 print(json.dumps({'document_a':A.get('file'),'document_b':B.get('file'),'facts_a':facts(A),'facts_b':facts(B),'note':'Extracted values are candidates. Confirm their context and source page before interpreting differences.'},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
