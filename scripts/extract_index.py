#!/usr/bin/env python3
"""Standalone PDF/DOCX/TXT extractor. Emits JSON with source-aware pages."""
import argparse, json, os, re, shutil, subprocess, sys, zipfile
from xml.etree import ElementTree as ET

MAX_BYTES = 10 * 1024 * 1024
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

def clean(text):
    text = text.replace('\r\n', '\n').replace('\r', '\n').replace('\u00ad', '')
    text = re.sub(r'(?<=\w)-\n(?=\w)', '', text)
    lines = [re.sub(r'[ \t]+', ' ', x).strip() for x in text.split('\n')]
    out = []
    for line in lines:
        if not line:
            if out and out[-1] != '': out.append('')
            continue
        # Join wrapped prose, but preserve numbered/list/heading lines.
        if out and out[-1] and not re.match(r'^(?:\(?[a-z0-9]+[.)]|\d+(?:\.\d+)*\s|[•*-]\s|#{1,6}\s)', line, re.I) and not re.match(r'^(?:\(?[a-z0-9]+[.)]|\d+(?:\.\d+)*\s|[•*-]\s|#{1,6}\s)', out[-1], re.I):
            out[-1] += ' ' + line
        else: out.append(line)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip()

def docx_pages(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    body = root.find('w:body', NS)
    pages, buf, explicit = [], [], False
    def emit():
        nonlocal buf
        value = clean('\n'.join(buf))
        if value: pages.append({'page': len(pages)+1, 'synthetic': not explicit, 'text': value})
        buf = []
    for child in list(body):
        tag = child.tag.split('}')[-1]
        if tag == 'sectPr': continue
        if tag == 'p':
            parts = []
            for node in child.iter():
                local = node.tag.split('}')[-1]
                if local == 't' and node.text: parts.append(node.text)
                elif local == 'tab': parts.append('\t')
                elif local in ('br', 'lastRenderedPageBreak'):
                    typ = node.attrib.get('{%s}type' % NS['w'])
                    if typ == 'page' or local == 'lastRenderedPageBreak': parts.append('\n<<PAGE_BREAK>>\n')
                    else: parts.append('\n')
            s = ''.join(parts)
            for piece in s.split('<<PAGE_BREAK>>'):
                if piece.strip(): buf.append(piece)
                if len(s.split('<<PAGE_BREAK>>')) > 1:
                    explicit = True; emit()
        elif tag == 'tbl':
            rows=[]
            for tr in child.findall('.//w:tr', NS):
                cells=[]
                for tc in tr.findall('./w:tc', NS):
                    paras=[]
                    for p in tc.findall('.//w:p', NS):
                        paras.append(''.join(t.text or '' for t in p.findall('.//w:t', NS)))
                    cells.append(' / '.join(x for x in paras if x))
                rows.append(' | '.join(cells))
            if rows: buf.append('[TABLE]\n' + '\n'.join(rows) + '\n[/TABLE]')
    if buf: emit()
    return pages, 'ok' if pages else 'no_text'

def pdf_pages(path):
    if shutil.which('pdftotext'):
        p = subprocess.run(['pdftotext', '-layout', path, '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=90)
        if p.returncode == 0:
            chunks = p.stdout.split('\f')
            pages = [{'page': i+1, 'synthetic': False, 'text': clean(t)} for i,t in enumerate(chunks) if clean(t)]
            if pages: return pages, 'ok'
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        pages = [{'page': i+1, 'synthetic': False, 'text': clean(pg.extract_text() or '')} for i,pg in enumerate(reader.pages)]
        if any(x['text'] for x in pages): return [x for x in pages if x['text']], 'ok'
    except Exception: pass
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            pages = [{'page': i+1, 'synthetic': False, 'text': clean(pg.extract_text() or '')} for i,pg in enumerate(pdf.pages)]
        if any(x['text'] for x in pages): return [x for x in pages if x['text']], 'ok'
    except Exception: pass
    return [], 'no_text'

def txt_pages(path):
    raw = open(path, 'r', encoding='utf-8-sig', errors='replace').read()
    chunks = raw.split('\f')
    if len(chunks) > 1:
        pages = [{'page': i+1, 'synthetic': False, 'text': clean(t)} for i,t in enumerate(chunks) if clean(t)]
    else:
        text = clean(raw)
        # Keep manageable pseudo-pages; these are never represented as physical pages.
        pages = [{'page': i+1, 'synthetic': True, 'text': text[i:i+3000]} for i in range(0, len(text), 3000) if text[i:i+3000].strip()]
    return pages, 'ok' if pages else 'no_text'

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('input'); ap.add_argument('--out'); args=ap.parse_args()
    path=os.path.abspath(args.input); ext=os.path.splitext(path)[1].lower()
    result={'file':os.path.basename(path),'format':ext.lstrip('.'),'status':'unreadable','pages':[],'notes':[]}
    try:
        if not os.path.isfile(path): raise FileNotFoundError(path)
        size=os.path.getsize(path)
        if size > MAX_BYTES: result['status']='unsupported'; result['notes'].append('File exceeds 10 MB extraction limit.');
        elif ext not in ('.pdf','.docx','.txt'): result['status']='unsupported'; result['notes'].append('Supported formats: PDF, DOCX, TXT.')
        else:
            if ext=='.pdf': pages,status=pdf_pages(path)
            elif ext=='.docx': pages,status=docx_pages(path)
            else: pages,status=txt_pages(path)
            result.update({'pages':pages,'status':status})
            if status=='no_text': result['notes'].append('No readable text extracted. PDF may be scanned/image-only; OCR may be required.')
            if ext=='.docx' and any(p['synthetic'] for p in pages): result['notes'].append('DOCX page labels are synthetic because physical pagination is not reliably represented in the file.')
            if ext=='.txt' and any(p['synthetic'] for p in pages): result['notes'].append('TXT page labels are synthetic character-range chunks, not physical pages.')
            if sum(len(p['text']) for p in pages)<10: result['status']='no_text'
    except Exception as e: result['notes'].append(type(e).__name__+': '+str(e))
    data=json.dumps(result,ensure_ascii=False,indent=2)
    if args.out: open(args.out,'w',encoding='utf-8').write(data+'\n')
    else: print(data)
    if result['status'] not in ('ok','partial'): sys.exit(2)
if __name__=='__main__': main()
