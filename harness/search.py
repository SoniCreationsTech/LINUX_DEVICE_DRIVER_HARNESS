"""Bounded local source indexing. Excerpts are untrusted data, not instructions."""
import argparse
import json
import os
import re
import time
from pathlib import Path
from harness.policy import read_source, DENIED, MAX_QUERY, digest
TOKEN = re.compile(r'[A-Za-z_][A-Za-z_0-9]*')


class SourceIndex:
    def __init__(self, root: Path, max_files=4000, max_bytes=16*1024*1024, seconds=10):
        self.root=root.resolve(strict=True); self.chunks=[]; self.skipped=0; self.truncated=False
        self.fingerprints={}; total=0; count=0; deadline=time.monotonic()+seconds
        for base, dirs, names in os.walk(self.root, followlinks=False):
            dirs[:]=sorted(d for d in dirs if not d.startswith('.') and d.lower() not in DENIED and not (Path(base)/d).is_symlink())
            for name in sorted(names):
                if count>=max_files or total>=max_bytes or time.monotonic()>deadline:
                    self.truncated=True; break
                count+=1; rel=(Path(base)/name).relative_to(self.root).as_posix()
                try:
                    data=read_source(self.root,rel)
                    if total+len(data)>max_bytes: self.truncated=True; break
                    lines=data.decode().splitlines(); total+=len(data)
                    if any(len(line)>16384 for line in lines): self.skipped+=1; continue
                    self.fingerprints[rel]=digest(data)
                except (PermissionError,OSError,UnicodeError): self.skipped+=1; continue
                for start in range(0,len(lines),12):
                    excerpt='\n'.join(lines[start:start+12])[:2048]
                    if excerpt: self.chunks.append((rel,start+1,min(start+12,len(lines)),excerpt,set(TOKEN.findall(excerpt.lower()))))
            if self.truncated: break
        self.snapshot=digest(json.dumps(self.fingerprints,sort_keys=True).encode())

    def identity(self):
        return {'snapshot_sha256':self.snapshot,'files':len(self.fingerprints),'skipped':self.skipped,'truncated':self.truncated,'kind':'cached content snapshot; refresh for current files'}

    def query(self,query,limit=5):
        if not isinstance(query,str) or len(query)>MAX_QUERY or type(limit) is not int or not 1<=limit<=20: raise ValueError('invalid query or limit')
        terms=set(TOKEN.findall(query.lower())); hits=[]
        if not terms:return hits
        for path,start,end,excerpt,tokens in self.chunks:
            score=len(terms & tokens)
            if score: hits.append((score,path,start,end,excerpt))
        result=[]; used=0
        for score,path,start,end,excerpt in sorted(hits,key=lambda x:(-x[0],x[1],x[2]))[:limit]:
            # Reject cached excerpts when their underlying file has changed or vanished.
            try:
                if digest(read_source(self.root,path))!=self.fingerprints[path]: continue
            except (OSError,PermissionError):continue
            hit={'path':path,'start_line':start,'end_line':end,'score':score,'text':excerpt,'snapshot_sha256':self.snapshot,'file_sha256':self.fingerprints[path]}
            size=len(json.dumps(hit).encode())
            if used+size>24000:break
            used+=size; result.append(hit)
        return result


def search(root:Path,query:str,limit:int=5):return SourceIndex(root).query(query,limit)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',required=True,type=Path);p.add_argument('query');p.add_argument('--limit',type=int,default=5);a=p.parse_args()
    index=SourceIndex(a.root);print(json.dumps({'identity':index.identity(),'hits':index.query(a.query,a.limit)},indent=2))

if __name__=='__main__':main()
