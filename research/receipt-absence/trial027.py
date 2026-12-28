import sqlite3,itertools,json

def trial(committed,closed,prune,gap):
 c=sqlite3.connect(':memory:')
 c.executescript('''CREATE TABLE state(key TEXT PRIMARY KEY,v TEXT NOT NULL); INSERT INTO state VALUES ('T','X'),('U','X'); CREATE TABLE fence(open INTEGER NOT NULL); INSERT INTO fence VALUES (1); CREATE TABLE retention(key TEXT PRIMARY KEY,cutoff INTEGER NOT NULL); INSERT INTO retention VALUES ('T',0),('U',0),('*',0); CREATE TABLE audit(seq INTEGER PRIMARY KEY AUTOINCREMENT,event TEXT UNIQUE NOT NULL,actor TEXT NOT NULL,key TEXT NOT NULL,val TEXT NOT NULL); INSERT INTO audit(event,actor,key,val) VALUES ('seed','B','T','X'); CREATE TRIGGER retain_boundary AFTER DELETE ON audit BEGIN UPDATE retention SET cutoff=max(cutoff,OLD.seq) WHERE key=OLD.key OR key='*'; END;''')
 scalar=lambda q,p=():c.execute(q,p).fetchone()[0]
 start=scalar("SELECT seq FROM sqlite_sequence WHERE name='audit'")
 def apply(event,actor,key,val):
  with c:
   n=c.execute("UPDATE state SET v=? WHERE key=? AND (?!='A' OR (SELECT open FROM fence)=1)",(val,key,actor)).rowcount
   if n:c.execute('INSERT INTO audit(event,actor,key,val) VALUES (?,?,?,?)',(event,actor,key,val))
   return n
 if committed: assert apply('original','A','T','Y')==1
 if gap:
  with c:c.execute("INSERT OR IGNORE INTO audit(event,actor,key,val) VALUES ('seed','B','T','X')")
 assert apply('other','B','U','Y')==1
 if prune!='none':
  with c:c.execute('DELETE FROM audit' if prune=='all' else "DELETE FROM audit WHERE key='U'")
 assert apply('later','B','T','Z')==1
 if closed:
  with c:c.execute('UPDATE fence SET open=0')
 c.execute('BEGIN')
 end=scalar("SELECT seq FROM sqlite_sequence WHERE name='audit'")
 gc=scalar("SELECT cutoff FROM retention WHERE key='*'"); sc=scalar("SELECT cutoff FROM retention WHERE key='T'")
 f=not scalar('SELECT open FROM fence'); seen=bool(scalar("SELECT COUNT(*) FROM audit WHERE event='original' AND actor='A' AND key='T'"))
 rows=[x[0] for x in c.execute('SELECT seq FROM audit WHERE seq>? AND seq<=? ORDER BY seq',(start,end))]
 contiguous=rows==list(range(start+1,end+1))
 native=bool(scalar("SELECT (SELECT open FROM fence)=0 AND (SELECT cutoff FROM retention WHERE key='T')<=? AND NOT EXISTS(SELECT 1 FROM audit WHERE event='original' AND actor='A' AND key='T')",(start,)))
 c.commit()
 policies=dict(missing_only=not seen,final_highwater=not seen and f,contiguous=not seen and f and contiguous,global_cutoff=not seen and f and gc<=start,scoped_cutoff=not seen and f and sc<=start,native_sql=native)
 later=0 if committed else apply('original','A','T','Y'); truth=not committed and not later
 out=dict(committed=committed,closed=closed,prune=prune,gap=gap,start=start,end=end,global_cut=gc,scope_cut=sc,rows=rows,seen=seen,later=later,safe_absence=truth,policies=policies)
 c.close(); return out
args=list(itertools.product((False,True),(False,True),('none','other','all'),(False,True)))
res=[trial(*x) for x in args]; assert res==[trial(*x) for x in args]
summary={k:dict(true_absence=sum(r['policies'][k] and r['safe_absence'] for r in res),false_absence=sum(r['policies'][k] and not r['safe_absence'] for r in res),missed_safe_absence=sum(not r['policies'][k] and r['safe_absence'] for r in res)) for k in res[0]['policies']}
print(json.dumps(dict(sqlite=sqlite3.sqlite_version,summary=summary,rows=res),indent=2))
