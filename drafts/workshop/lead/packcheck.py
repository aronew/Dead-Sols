import json,base64,glob,os,sys
a,d=sys.argv[1],sys.argv[2]
old={os.path.relpath(f,a):open(f,'rb').read() for f in glob.glob(a+'/**/*',recursive=True) if os.path.isfile(f)}
new={}
for f in sorted(glob.glob(d+'/game.[0-9].json')):
    j=json.load(open(f)); print(os.path.basename(f),len(j),'files',os.path.getsize(f))
    for k,v in j.items(): assert k not in new; new[k]=base64.b64decode(v[0])
print(len(old),len(new),'same set',set(old)==set(new),'different:',[k for k in old if old[k]!=new.get(k)][:5])
