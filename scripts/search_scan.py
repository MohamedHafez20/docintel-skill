#!/usr/bin/env python3
"""Standalone lexical retrieval, contractual candidate scan, and fact comparison."""
import argparse, json, math, re, sys
from collections import Counter

STOP=set('a an and are as at be been being by for from has have in into is it its of on or that the their this to was were will with within under over if then than'.split())
SYN={
 'renew':['renewal','extend','extension','successive term','automatic renewal'],
 'terminate':['termination','terminate','cancel','cancellation','expiry','expire'],
 'indemnity':['indemnify','indemnification','hold harmless','defend'],
 'liability':['liable','liability cap','limitation of liability','damages','cap'],
 'discretion':['sole discretion','unilateral','without consent','at its option'],
 'venue':['jurisdiction','governing law','venue','court'],
 'survival':['survive','survival','after termination'],
 'penalty':['penalty','penalties','late fee','liquidated damages','forfeit']}
PATTERNS={
 'automatic_renewal':r'\b(auto(?:matic(?:ally)?)?[- ]renew(?:al|s|ed)?|renew(?:s|al|ed)? automatically|successive term)\b',
 'unilateral_discretion':r'\b(sole discretion|unilateral(?:ly)?|without (?:prior )?(?:notice|consent)|at its (?:sole )?option)\b',
 'indemnification':r'\b(indemnif(?:y|ies|ication)|hold harmless|duty to defend)\b',
 'liability_limitation':r'\b(limitation of liability|liability cap|aggregate liability|exclude[sd]? .*damages|consequential damages)\b',
 'termination':r'\b(terminat(?:e|es|ed|ion)|cancel(?:lation)?|early exit)\b',
 'governing_law_venue':r'\b(governing law|exclusive jurisdiction|venue|courts? of)\b',
 'survival':r'\b(surviv(?:e|es|al|ing)|remain in force after termination)\b',
 'penalties':r'\b(penalt(?:y|ies)|liquidated damages|late fee|forfeit(?:ure)?)\b'}

def toks(s): return [x for x in re.findall(r'[a-z0-9]+',s.lower()) if x not in STOP and len(x)>1]
def pages(index): return index.get('pages',[])
def passages(index):
 out=[]
 for p in pages(index):
  text=p.get('text',''); paras=[x.strip() for x in re.split(r'\n{2,}',text) if x.strip()]
  if not paras and text.strip(): paras=[text.strip()]
  for para in paras:
   out.append({'page':p.get('page'),'synthetic':p.get('synthetic',False),'text':para,'file':index.get('file','document')})
 return out

def search(index,query,limit=8):
 docs=passages(index); q=toks(query); expanded=list(q)
 for term in q:
  for key,vals in SYN.items():
   if term==key or term in toks(key) or any(term in toks(v) for v in vals): expanded += toks(' '.join(vals))
 qtf=Counter(expanded); dterms=[Counter(toks(d['text'])) for d in docs]; avg=sum(sum(x.values()) for x in dterms)/max(1,len(dterms)); N=len(docs); df=Counter(t for c in dterms for t in c)
 results=[]
 for d,c in zip(docs,dterms):
  dl=sum(c.values()); score=0.0
  for term,qt in qtf.items():
   f=c.get(term,0)
   if f:
    idf=math.log(1+(N-df[term]+0.5)/(df[term]+0.5)); score += qt*idf*(f*2.2)/(f+1.2*(0.25+0.75*dl/max(1,avg)))
  if score: results.append({**d,'score':round(score,4)})
 return sorted(results,key=lambda x:x['score'],reverse=True)[:limit]

def scan(index):
 out=[]
 for p in pages(index):
  text=p.get('text','')
  for para in re.split(r'(?<=[.;])\s+|\n+',text):
   para=para.strip()
   # Ignore short section headings; the agent will inspect the clause body.
   if len(para) < 45 and not re.search(r'\b(?:shall|must|may|will|is|are|unless|except|provided)\b',para,re.I): continue
   for category,pat in PATTERNS.items():
    m=re.search(pat,para,re.I)
    if m:
     out.append({'category':category,'candidate_only':True,'page':p.get('page'),'synthetic':p.get('synthetic',False),'matched_text':m.group(0),'context':para.strip()[:1200]})
 return out

def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
 s=sub.add_parser('search'); s.add_argument('index'); s.add_argument('--query',required=True); s.add_argument('--limit',type=int,default=8)
 sc=sub.add_parser('scan'); sc.add_argument('index')
 c=sub.add_parser('compare'); c.add_argument('index_a'); c.add_argument('index_b')
 a=ap.parse_args()
 def load(p): return json.load(open(p,encoding='utf-8'))
 if a.cmd=='search': print(json.dumps({'query':a.query,'results':search(load(a.index),a.query,a.limit)},ensure_ascii=False,indent=2))
 elif a.cmd=='scan': print(json.dumps({'warning':'Matches are candidates, not findings or severity assessments. Read each clause in context.','candidates':scan(load(a.index))},ensure_ascii=False,indent=2))
 else:
  A,B=load(a.index_a),load(a.index_b); pa,pb=passages(A),passages(B)
  def norm(x): return set(toks(x))
  pairs=[]
  for x in pa:
   best=max(pb,key=lambda y:len(norm(x['text'])&norm(y['text']))/max(1,len(norm(x['text'])|norm(y['text']))),default=None)
   if best:
    sim=len(norm(x['text'])&norm(best['text']))/max(1,len(norm(x['text'])|norm(best['text'])))
    if sim>=0.12: pairs.append({'a':x,'b':best,'lexical_similarity':round(sim,3)})
  print(json.dumps({'document_a':A.get('file'),'document_b':B.get('file'),'aligned_passages':pairs,'note':'Lexical alignment aid only. Agent must review full clauses and independently assess meaning/favorability.'},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
