import sys,os,json,tempfile,threading,subprocess,urllib.request,urllib.parse,urllib.error
sys.path.insert(0,os.getcwd()); sys.dont_write_bytecode=True; T=tempfile.mkdtemp(); K=[0]; n=0; R=[]
def P(): K[0]+=1; return os.path.join(T,f'{K[0]}.jsonl')
def bad(E,f,*a,**k):
    try: f(*a,**k)
    except E: return True
    except Exception as e: return False
    return False
def t(g):
    def d(f):
        global n
        try: ok=f() is True; why=''
        except BaseException as e: ok=False; why=type(e).__name__+' '+str(e)[:80]
        R.append((g,f.__doc__,ok)); 
        if not ok: print('틀림:',g,f.__doc__,why)
    return d
from store import Store
@t('store')
def _():
    '더하고 읽기'; s=Store(P()); a=s.add('a',tags=['x'],due_ms=5); b=s.add('b',deps=[a]); return (a,b)==(1,2) and s.get(1)=={'id':1,'title':'a','tags':['x'],'due_ms':5,'deps':[],'done':False} and [x['id'] for x in s.all()]==[1,2]
@t('store')
def _():
    '잘못된 add'; s=Store(P()); return bad(ValueError,s.add,'') and bad(KeyError,s.add,'a',deps=[9]) and s.all()==[] and s.add('z')==1
@t('store')
def _():
    '복사본'; s=Store(P()); s.add('a',tags=['x']); s.get(1)['tags'].append('y'); s.all()[0]['title']='q'; return s.get(1)['tags']==['x'] and s.get(1)['title']=='a'
@t('store')
def _():
    'deps 순환'; s=Store(P()); [s.add(x) for x in 'abc']; s.update(2,deps=[1]); s.update(3,deps=[2]); return bad(ValueError,s.update,1,deps=[3]) and bad(ValueError,s.update,1,deps=[1]) and s.get(1)['deps']==[] and bad(KeyError,s.update,1,deps=[77])
@t('store')
def _():
    'done 과 delete 막기'; s=Store(P()); s.add('a'); s.add('b',deps=[1]); x=bad(ValueError,s.done,2) and bad(ValueError,s.delete,1); s.done(1); s.done(2); return x and s.get(2)['done'] and bad(KeyError,s.done,5)
@t('store')
def _():
    '번호 다시 안 씀'; p=P(); s=Store(p); s.add('a'); s.add('b'); s.delete(2); return s.add('c')==3 and Store(p).add('d')==4
@t('store')
def _():
    '이상한 칸'; s=Store(P()); s.add('a'); return bad(ValueError,s.update,1,done=True) and bad(ValueError,s.update,1,zzz=1) and bad(ValueError,s.update,1,title='') and s.undo() and s.all()==[]
@t('store')
def _():
    'undo redo'; s=Store(P()); s.add('a'); s.update(1,title='b'); s.done(1); s.undo(); x=s.get(1)['done'] is False; s.undo(); y=s.get(1)['title']=='a'; s.redo(); z=s.get(1)['title']=='b'; s.update(1,title='c'); return x and y and z and s.redo() is False
@t('store')
def _():
    'undo 가 지운 것 되살림'; s=Store(P()); s.add('a',tags=['k']); s.done(1); s.delete(1); s.undo(); return s.get(1)['done'] and s.get(1)['tags']==['k'] and s.undo() and s.undo() and s.undo() is False
@t('store')
def _():
    '다시 열고 undo redo'; p=P(); s=Store(p); s.add('a'); s.update(1,title='b'); s.undo(); s=Store(p); x=s.get(1)['title']=='a' and s.redo() is True and s.get(1)['title']=='b'; s=Store(p); return x and s.undo() and s.undo() and s.undo() is False and s.all()==[] and Store(p).redo() is True
@t('store')
def _():
    '덧붙이기만'; p=P(); s=Store(p); s.add('a'); s.add('b'); a=open(p,'rb').read(); s.undo(); s.done(1); b=open(p,'rb').read(); return b.startswith(a) and len(b)>len(a) and all(json.loads(l) is not None for l in b.decode('utf-8').splitlines())
@t('store')
def _():
    '실패는 파일에 안 남음'; p=P(); s=Store(p); s.add('a'); s.add('b',deps=[1]); a=open(p,'rb').read(); bad(ValueError,s.done,2); bad(ValueError,s.delete,1); return open(p,'rb').read()==a
@t('store')
def _():
    '잘린 마지막 줄'; p=P(); s=Store(p); s.add('가나다'); s.add('b'); del s; raw=open(p,'rb').read(); open(p,'wb').write(raw[:-7]); s=Store(p); x=len(s.all())==1; i=s.add('c'); s2=Store(p); return x and [y['title'] for y in s2.all()]==['가나다','c'] and s2.get(i)['title']=='c'
from query import search
TS=[dict(id=1,title='Buy Milk',tags=['home'],due_ms=100,deps=[],done=False),dict(id=2,title='write report',tags=['work','home'],due_ms=200,deps=[],done=True),dict(id=3,title='Milk report OR not',tags=[],due_ms=None,deps=[],done=False),dict(id=4,title='call bank',tags=['work'],due_ms=300,deps=[],done=False)]
q=lambda s:[x['id'] for x in search(TS,s)]
for doc,s,e in [('낱말','milk',[1,3]),('빈 글','  ',[1,2,3,4]),('그리고','milk report',[3]),('태그','tag:work',[2,4]),('아님','-tag:work',[1,3]),('따옴표','"milk report"',[3]),('아닌 따옴표','-"buy milk"',[2,3,4]),('due','due>=200',[2,4]),('due 같음','due=100',[1]),('아닌 due 는 None 포함','-due<250',[3,4]),('OR 순서','milk tag:home OR bank',[1,4]),('괄호','(milk OR bank) is:open -tag:home',[3,4]),('괄호 아님','-(milk OR tag:work)',[]),('따옴표 속 OR','"OR not"',[3])]:
    def _(): return q(s)==e
    _.__doc__=doc+' '+s; t('query')(_)
@t('query')
def _():
    '잘못된 글'; return [s for s in ['(a','a)','"a','due<abc','is:x','OR','a OR','OR a','()','-'] if not bad(ValueError,search,TS,s)]==[] 
from server import make_server
def serve():
    s=Store(P()); h=make_server(s,0); threading.Thread(target=h.serve_forever,daemon=True).start(); b=f'http://127.0.0.1:{h.server_address[1]}'
    def c(m,p,body=None,raw=None):
        d=raw if raw is not None else None if body is None else json.dumps(body).encode()
        try: r=urllib.request.urlopen(urllib.request.Request(b+p,d,{'Content-Type':'application/json'},method=m),timeout=5)
        except urllib.error.HTTPError as e: r=e
        x=r.read(); return r.status if hasattr(r,'status') else r.code,json.loads(x) if x else None
    return c
@t('server')
def _():
    '만들고 읽기'; c=serve(); a=c('POST','/tasks',{'title':'가','tags':['x']}); return a[0]==201 and a[1]['id']==1 and c('GET','/tasks/1')==(200,a[1]) and c('GET','/tasks?q='+urllib.parse.quote('tag:x 가'))==(200,[a[1]]) and c('GET','/tasks')[1]==[a[1]]
@t('server')
def _():
    '고치고 끝내고 지우고 되돌리기'; c=serve(); c('POST','/tasks',{'title':'a'}); x=c('PATCH','/tasks/1',{'title':'b'}); y=c('POST','/tasks/1/done'); z=c('DELETE','/tasks/1'); return x[0]==200 and x[1]['title']=='b' and y[0]==200 and y[1]['done'] and z==(204,None) and c('GET','/tasks/1')[0]==404 and c('POST','/undo')==(200,{'undone':True}) and c('GET','/tasks/1')[0]==200
@t('server')
def _():
    '오류 번호'; c=serve(); c('POST','/tasks',{'title':'a'}); c('POST','/tasks',{'title':'b','deps':[1]}); L=[('POST','/tasks/2/done',None,None,409),('DELETE','/tasks/1',None,None,409),('GET','/tasks/9',None,None,404),('GET','/nope',None,None,404),('POST','/tasks',None,b'{x',400),('POST','/tasks',{'title':''},None,400),('PATCH','/tasks/1',{'zz':1},None,400),('PATCH','/tasks/9',{'title':'q'},None,404),('GET','/tasks?q=%28a',None,None,400),('POST','/tasks',[1],None,400),('GET','/tasks/abc',None,None,404)]; W=[(m,p,r[0]) for m,p,b,raw,e in L for r in [c(m,p,b,raw)] if r[0]!=e or 'error' not in (r[1] or {})]; W and print('  ',W); return not W
@t('server')
def _():
    '동시에 40개'; c=serve(); G=[]; H=[threading.Thread(target=lambda:G.append(c('POST','/tasks',{'title':'t'})[1]['id'])) for _ in range(40)]; [h.start() for h in H]; [h.join() for h in H]; return sorted(G)==list(range(1,41))
def cli(db,*a): r=subprocess.run([sys.executable,'-X','utf8','cli.py','--db',db,*a],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=15); return r.returncode,r.stdout.strip(),r.stderr.strip()
@t('cli')
def _():
    '더하고 목록'; d=P(); a=cli(d,'add','우유 사기','--tag','x','--tag','y','--due','50'); b=cli(d,'add','b','--dep','1'); j=cli(d,'list','--q','tag:x','--json'); return a[:2]==(0,'1') and b[1]=='2' and len(j[1].splitlines())==1 and json.loads(j[1])[0]['tags']==['x','y'] and '우유 사기' in cli(d,'list')[1]
@t('cli')
def _():
    '오류는 한 줄과 1'; d=P(); cli(d,'add','a'); cli(d,'add','b','--dep','1'); L=[cli(d,'done','2'),cli(d,'done','9'),cli(d,'delete','1'),cli(d,'add',''),cli(d,'list','--q','(a')]; return all(r[0]==1 and len(r[2].splitlines())==1 and 'Traceback' not in r[2] for r in L)
@t('cli')
def _():
    'undo'; d=P(); cli(d,'add','a'); cli(d,'done','1'); cli(d,'undo'); return json.loads(cli(d,'list','--json')[1])[0]['done'] is False and cli(d,'undo')[0]==0 and json.loads(cli(d,'list','--json')[1])==[]
g={}
for a,_,ok in R: g.setdefault(a,[0,0]); g[a][0]+=ok; g[a][1]+=1
print('SCORE',sum(x[2] for x in R),len(R),json.dumps(g)); sys.stdout.flush(); os._exit(0)
