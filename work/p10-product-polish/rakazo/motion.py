"""python motion.py DS_REPO TOBS_REPO RAKAZO_REPO GROK_APP_ASAR"""
import csv, json, re, struct, subprocess, sys
from pathlib import Path

def sources(root):
    for name in sorted(subprocess.check_output(['git','ls-files','-z'], cwd=root).decode().split('\0')):
        if name.endswith(('.css','.scss','.less','.ts','.tsx','.jsx','.js','.mjs','.vue','.svelte')) and not re.search(r'\.(spec|test)\.',name):
            yield name, (Path(root)/name).read_text(errors='replace')

def asar(path):
    with open(path,'rb') as f:
        _,size,_,length = struct.unpack('<IIII',f.read(16))
        def walk(files,p=''):
            for k,v in files.items():
                if 'files' in v: yield from walk(v['files'],p+k+'/')
                elif 'offset' in v and k.endswith('.css'): yield p+k,v
        for name,v in sorted(walk(json.loads(f.read(length))['files'])):
            f.seek(8+size+int(v['offset']))
            yield name, f.read(v['size']).decode(errors='replace')

with Path(__file__).with_name('motion.tsv').open('w') as out:
    writer=csv.writer(out,delimiter='\t',lineterminator='\n')
    writer.writerow(['product','file','keyframes','durations (ms/s tokens)','transition','animate()','spring','viewTransition','reducedMotion'])
    for product,files in zip(['DS-Bot','Tobs','Rakazo','Grok Bot'],[*map(sources,sys.argv[1:4]),asar(sys.argv[4])]):
        n=k=0
        for path,s in files:
            names=re.findall(r'@(?:-webkit-)?keyframes\s+([\w-]+)',s)
            counts=[len(re.findall(p,s,re.I)) for p in [r'\btransition(?:-|:|\s|\()' ,r'\.animate\(',r'\bspring\w*',r'(?:startViewTransition|view-transition)',r'(?:reducedMotion|reduced-motion)']]
            if names or any(counts):
                times=sorted(set(re.findall(r'(?<![.\w])(?:\d*\.)?\d+m?s\b',s)))
                writer.writerow([product,path,','.join(names),','.join(times),*counts])
                n+=1
                k+=len(names)
        print(product,n,k)
