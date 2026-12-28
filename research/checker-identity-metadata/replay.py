import urllib.request,hashlib,re,json,time
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urlsplit
PINS=json.loads("{\"alien\":\"717f4656cc626e325521e766df80cdd69c86b455\",\"bean\":\"517ae8f75f18bcf0aa0d44527a51cb078656c262\",\"canonical-min\":\"0a20d19b8278f352e12f55ae7deff2c06948a5c6\",\"con-agua\":\"35450ca4e716337efccabd498701f559c10c3155\",\"con-leche\":\"e2fbfc3a78b4484fa88f6dd163335c11e3e6345e\",\"con-panqueque\":\"c2de2183440292006ca8fbc9ef2911e1b08d28e9\",\"con-ron\":\"869af721c6e6c228af466ab6c06b6fbaabff1b98\",\"con-ron-stream\":\"99746d7e2e441fc6b44a595cf04ce2ab4f960f31\",\"diesis\":\"aae30d16335173be03b7b4ffb3f553b1598e70de\",\"eink0rn\":\"f2a33eb6ccd1b39b262312c2b622279f732a8d37\",\"evmlean\":\"a215fcb6c2dfffbdfcd0410011fb172c545df212\",\"gruszka\":\"ca63d564ddeabf2d78b3ce17d6e229d784102239\",\"hyperlean\":\"a9d2ce3026de5dbcee408fa15560e728cef86adb\",\"ind-models\":\"8e4d1b6ce000c11613eccfeeb1b6a203e694e16f\",\"kefir\":\"1e97ecafc8a24eda69fa1928d18072d75e0e3bc0\",\"kefir-wasm\":\"d2dd46a6d7a7fb239520b83b871f62b8c98f5127\",\"kiota\":\"162e251fc04b402d3d3b7ef1be19424ebd45ac27\",\"lazylean\":\"e7f5a298cbaf2e0516fd88e1b953cdbfb25b210c\",\"lean-ember\":\"004c007e5a5aca89e1cdd833fcde8d516f29e47d\",\"lean-jl\":\"0991ddaf198e8fac68fa733a08ea62f6291ddd5f\",\"lean4cobol\":\"2fa57235c81336c1ac5bf628da9a8d54f423b78f\",\"lean4lean\":\"9bc2913adfb4873468778b29114fe24aea7abbb4\",\"leap-kernel\":\"8d1f01cd20169a9c4232a1c42404932fd4bb0451\",\"leck-kernel\":\"d929c78b86b08f4bc46caa95314dd8e610b52b9e\",\"logos-kernel\":\"a84840969525a4f9bf134f03596be8f3ac40003a\",\"mathgraph\":\"f5a351b687de9d6b4126952ea73dc83d9967bc13\",\"mathpaperlean\":\"ab8a44a2bd61c83bb353a54edb11b0fcdd44f3b6\",\"mean\":\"203740e91197c8b94c167da8cbd86a48321a3329\",\"metalean-fast\":\"7a607196eb6fec0d9c1e8b9d19916ef279ff5c92\",\"metalean-slow\":\"a6c9d865879fe87bdbd3423e6b418981c21273e8\",\"mini\":\"6cd69675174d267a8daab34d42a73dfbfe4a0743\",\"nano-lean\":\"2081f49a7334144c845dd0f1a92386d52a4bfbd7\",\"nanobruijn\":\"d83c324f96414c90e92abe25b1616c858fe47f2b\",\"nanoclo\":\"943aaae1656a40832acba80707e19b6fede6979b\",\"nanoclo-fortran\":\"4d6cff6ba019b90bc201c2afdfab9ad45e01a1f1\",\"nanoda\":\"d4ba9df39f0d2522aad433123d114c28cc6f1ddc\",\"official\":\"e46c2e4d7fc68b15ce42bb94d4305fa1e354d1d1\",\"official-nightly\":\"2440f91dda29c90cdaa7e2854659840e525c573b\",\"overfull\":\"4613cad248c6f66ad2d03d3fb48df67cefcc650a\",\"pestka\":\"fab37e83c3946db0d6c2e33a882dda5b087975ae\",\"pestka-wasm\":\"9cdd7ff86000cb8162dd9d3330822554fe6ac338\",\"rpylean\":\"de5e235b9ea116aba9d01bbe3331ad87993224d0\",\"sedno\":\"6dc1e862514cf76d46a0ffec54aad17d98ff5cd7\",\"sieve\":\"107a9e0c1e7b7161da80853cee886bbede224354\",\"slean\":\"5ae6c23402889b70abfd3cd029d652c73611b3ea\",\"sokonanoda\":\"f2f17f4474c36b48fd22caa3853d33eeda7a3a7f\",\"tenet\":\"e08e206e99afeac7fb027d34052e09081a5fe37a\",\"tenet-hs\":\"2b00f91f1bf5a834f6be1fd83970c5254c426059\",\"tenet-jvm\":\"477b44fa676a14930f3b2dc623afe9000d8d8252\",\"vow-lean-kernel\":\"29025c1dda29c180b5b46770d64cb0f979bd7374\"}")
COMMIT='1f5c82b5622d84acd6248c59d40edd1db881ae32'
PAGE='https://arena.lean-lang.org/round/2026-12/test/mathlib/'
class Table(HTMLParser):
 def __init__(self):
  super().__init__();self.table=0;self.row=None;self.cell=None;self.rows=[]
 def handle_starttag(self,tag,attrs):
  if tag=='table':self.table+=1
  if self.table==1 and tag=='tr':self.row=[]
  if self.row is not None and tag=='td':self.cell=''
 def handle_data(self,data):
  if self.cell is not None:self.cell+=data
 def handle_endtag(self,tag):
  if tag=='td' and self.cell is not None:self.row.append(self.cell.strip());self.cell=None
  if tag=='tr' and self.row is not None:
   if self.row:self.rows.append(self.row)
   self.row=None
  if tag=='table':self.table-=1

def get(u,limit):
 with urllib.request.urlopen(u,timeout=20) as r:
  b=r.read(limit+1)
  assert len(b)<=limit
  return b
def normalize(url):
 p=urlsplit(url)
 assert p.scheme=='https' and p.hostname=='github.com' and not p.query and not p.fragment
 x=p.path.strip('/').lower()
 if x.endswith('.git'):x=x[:-4]
 assert len(x.split('/'))==2
 return ('github.com/'+x)
def fields(name,raw):
 blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 assert blob==PINS[name]
 s=raw.decode()
 # Only parse top-level explicit identity fields. Never run declarations.
 def field(k):
  v=re.search(r'^'+re.escape(k)+r':\s*([^\r\n]+)$',s,re.M)
  return v.group(1).strip().strip("\"'") if v else None
 u,rev=field('url'),field('rev')
 if u:
  assert rev and re.fullmatch(r'[0-9a-f]{40}',rev)
  return (name,normalize(u),rev)
 assert re.search(r'\bleanprover/lean4:[A-Za-z0-9.\-]+',s), 'missing explicit official toolchain evidence'
 return (name,None,None)
def read(name):
 return fields(name,get('https://raw.githubusercontent.com/leanprover/lean-kernel-arena/'+COMMIT+'/checkers/'+name+'.yaml',65536))
def stats(rows):
 repo=Counter(r for _,r,_ in rows if r)
 rev=Counter((r,v) for _,r,v in rows if r and v)
 return dict(rows=len(rows),with_explicit_repo=sum(bool(r) for _,r,_ in rows),missing_explicit_repo=sum(not r for _,r,_ in rows),distinct_repo=len(repo),distinct_repo_rev=len(rev),duplicate_repo_groups=sorted(n for n in repo.values() if n>1),duplicate_repo_rev_groups=sorted(n for n in rev.values() if n>1))
def replay():
 raw=get(PAGE,1024*1024)
 assert hashlib.sha256(raw).hexdigest()=='02de03b7eddfa4bb2270c5ef6f6974c601e7e016c18d69c3f816206ef99f81e2'
 assert b'1f5c82b5' in raw and b'50462745411' in raw
 p=Table();p.feed(raw.decode())
 assert len(p.rows)==50 and all(len(r)==7 for r in p.rows)
 names={r[0] for r in p.rows}
 assert names==set(PINS)
 accepted={r[0] for r in p.rows if r[2]=='👍'}
 rows=[]
 for name in sorted(names):
  rows.append(read(name))
  time.sleep(.2)
 out=dict(page_sha256=hashlib.sha256(raw).hexdigest(),page_bytes=len(raw),all=stats(rows),accepted=stats([r for r in rows if r[0] in accepted]))
 assert len(accepted)==34
 assert out['all']['distinct_repo_rev']==44 and out['accepted']['distinct_repo_rev']==30
 print(json.dumps(out,sort_keys=True))
if __name__=='__main__':replay()
