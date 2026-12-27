"""python check_code.py sheet|kv|bugs FOLDER : runs the module in FOLDER, one RES line per check, empty text = passed
It runs the code it is given. Use it only on code you trust or inside a sandbox."""
import sys,os,time,json,random,tempfile,threading,importlib,traceback
kind,where=sys.argv[1:3];sys.path.insert(0,where);R=random.Random(7)
def eq(a,b,w=''):
    if type(a) is bool or type(b) is bool: assert type(a)==type(b) and a==b,f'{w}: got {a!r}, expected {b!r}'
    elif isinstance(b,float): assert isinstance(a,(int,float)) and abs(a-b)<1e-9,f'{w}: got {a!r}, expected {b!r}'
    else: assert a==b,f'{w}: got {str(a)[:200]!r}, expected {str(b)[:200]!r}'
def rs(e,f,w):
    try: f()
    except e: return
    except Exception as x: raise AssertionError(f'{w}: expected {e.__name__}, got {type(x).__name__}: {x}')
    raise AssertionError(f'{w}: expected {e.__name__}, nothing raised')
T={}
def t(f): T[f.__name__.upper()]=f;return f
if kind=='sheet':
    M=importlib.import_module('sheet')
    def S(**k):
        s=M.Sheet()
        for c,v in k.items(): s.set(c,v)
        return s
    def F(x,**k): s=S(**k);s.set('Z99',x);return s.get('Z99')
    @t
    def s1():
        s=S(a1=5,B2='hi',zz9999=1);eq(s.get('A1'),5,'A1');eq(s.get('b2'),'hi','b2');eq(s.get('ZZ9999'),1,'ZZ9999');eq(s.get('C1'),None,'empty');s.set('A1','');eq(s.get('A1'),None,'cleared');s.set('B2',None);eq(s.get('B2'),None,'cleared')
    @t
    def s2():
        for x,v in(('=1+2*3',7),('=-2^2',-4),('=2^-1',.5),('=2^3^2',512),('= ( 1 + 2 ) * 3 ',9),('=10-4-3',3),('=8/4/2',1),('=--3',3),('=2*-3',-6),('=.5+1.25',1.75),('=-2^-2',-.25),('=(-2)^2',4)): eq(F(x),v,x)
    @t
    def s3():
        s=S(A1=2,B1='=a1*3+C1');eq(s.get('B1'),6,'B1');s.set('A1',5);eq(s.get('B1'),15,'B1 after change');s.set('C1','x');eq(s.get('B1'),'#VALUE!','text');s.set('C1','');eq(s.get('B1'),15,'cleared again')
    @t
    def s4():
        k=dict(A1=1,A2='x',B1=4,B3=10,A3=-2)
        for x,v in(('=SUM(A1:B3)',13),('=sum(B3:A1)',13),('=SUM(A3:B1)',13),('=MIN(A1:B3)',-2),('=MAX(A1:B3, 99)',99),('=COUNT(A1:B3,1,2)',6),('=MIN(D1:D4)',0),('=MAX(D1:D4)',0),('=SUM(A1,B1*2,SUM(A1:A3))',8)): eq(F(x,**k),v,x)
    @t
    def s5():
        for x,v in(('=1+1=2',True),('=1<>1',False),('=2>=3',False),('=IF(1<2,10,1/0)',10),('=IF(1>2,1/0,7)',7),('=IF(0,1,2)+1',3),('=if(A1=5,"x",1)' if 0 else '=if(A1=5,8,1)',8)): eq(F(x,A1=5),v,x)
        s=S(A1='=IF(B1>0,1,A1)',B1=1);eq(s.get('A1'),1,'cycle in the branch not chosen');s.set('B1',0);eq(s.get('A1'),'#CYCLE!','cycle in the chosen branch')
    @t
    def s6():
        for x,v in(('=1/0','#DIV/0!'),('=1+','#ERROR!'),('=(1','#ERROR!'),('=FOO(1)','#ERROR!'),('=1 2','#ERROR!'),('=A1+B1','#DIV/0!'),('=B1+A1','#VALUE!'),('=SUM(A1:B1)','#DIV/0!'),('=0^-1','#DIV/0!'),('=A1=1','#DIV/0!'),('=COUNT(A1:A3)','#DIV/0!')): eq(F(x,A1='=1/0',B1='=C1+1',C1='t'),v,x)
    @t
    def s7():
        s=S(A1='=B1',B1='=C1+1',C1='=A1',D1='=B1*2',E1='=SUM(A1:C1)')
        for c in('D1','A1','B1','C1','E1'): eq(s.get(c),'#CYCLE!',c)
        s.set('C1',4);eq([s.get(c) for c in('A1','B1','D1','E1')],[5,5,10,14],'after repair');s.set('F1','=F1');eq(s.get('F1'),'#CYCLE!','self');s.set('G1','=SUM(G1:G3)');eq(s.get('G1'),'#CYCLE!','own range')
    @t
    def s8():
        s=S(A1=1,A2=2,B1=10,B2=20,C1='=A1+$A1*A$1+$A$1')
        s.copy('C1','C2');eq(s.get('C2'),2+2*1+1,'C2');s.copy('C1','D2');eq(s.get('D2'),20+2*10+1,'D2');s.copy('C1','B5');eq(s.get('B5'),'#REF!','off sheet');s.set('E1','text');s.copy('E1','E2');eq(s.get('E2'),'text','text');s.copy('H1','E2');eq(s.get('E2'),None,'copy of empty')
        s=S(Z1=3,AA1=4,B3='=SUM(Y1:Z1)');s.copy('B3','C3');eq(s.get('C3'),7,'Z to AA');s.copy('B3','B2');eq(s.get('B2'),'#REF!','range off sheet')
    @t
    def s9():
        s=S(A1=1,A2=2,A3=3,B1='=SUM(A1:A3)',B3='=$A$3+A1',C1='=A2');s.insert_row(2);eq(s.get('A2'),None,'new row');eq(s.get('A4'),3,'A4');eq(s.get('B4'),4,'B4');eq(s.get('B1'),6,'B1');eq(s.get('C1'),2,'C1');s.set('A2',100);eq(s.get('B1'),106,'grown range');s.insert_row(1);eq(s.get('B2'),106,'insert at the top');s.insert_row(50);eq(s.get('B2'),106,'insert below')
    @t
    def s10():
        s=S(A1=1)
        for i in range(2,3002): s.set(f'A{i}',f'=A{i-1}+1')
        z=time.time();eq(s.get('A3001'),3001,'chain');s.set('B1',1)
        for i in range(2,62): s.set(f'B{i}',f'=B{i-1}+B{i-1}')
        eq(s.get('B61'),2**60,'doubling');assert time.time()-z<4,f'took {time.time()-z:.1f} s'
if kind=='kv':
    M=importlib.import_module('kv');tmp=tempfile.mkdtemp();N=[0];C=[1000.0];ck=lambda:C[0]
    def P(): N[0]+=1;return os.path.join(tmp,f'{N[0]}.db')
    O=lambda p:M.Store(p,clock=ck)
    st=lambda s:{k:s.get(k) for k in s.keys()}
    @t
    def k1():
        s=O(P());s.set('b',None);s.set('a',[1,{'x':'é\n'}]);s.set('ab',2);eq(s.keys(),['a','ab','b'],'keys');eq(s.keys('a'),['a','ab'],'prefix');eq(s.get('b',5),None,'None value');eq(s.get('q',5),5,'default');eq(s.delete('a'),True,'delete');eq(s.delete('a'),False,'delete again')
    @t
    def k2():
        s=O(P());v={'l':[1]};s.set('a',v);v['l'].append(2);eq(s.get('a'),{'l':[1]},'after changing the input');s.get('a')['l'].append(3);eq(s.get('a'),{'l':[1]},'after changing the output');s.begin();s.set('b',v);v['l'].append(9);eq(s.get('b'),{'l':[1,2]},'in a transaction');s.commit();eq(s.get('b'),{'l':[1,2]},'after commit')
    @t
    def k3():
        s=O(P());s.set('a',1);s.begin();s.set('a',2);s.begin();s.delete('a');eq(s.get('a'),None,'inner delete');eq(s.keys(),[],'keys inside');s.rollback();eq(s.get('a'),2,'after inner rollback');s.begin();s.set('b',3);s.commit();eq(s.get('b'),3,'merged');s.rollback();eq(st(s),{'a':1},'outer rollback');rs(RuntimeError,s.commit,'commit');rs(RuntimeError,s.rollback,'rollback')
    @t
    def k4():
        p=P();s=O(p);s.set('a',1);eq(st(O(p)),{'a':1},'set');s.begin();s.set('b',2);s.begin();s.delete('a');s.commit();eq(st(O(p)),{'a':1},'open transaction');s.commit();eq(st(O(p)),{'b':2},'committed');s.close();eq(st(O(p)),{'b':2},'closed')
    def build(p):
        s=O(p);S=[{}]
        s.set('a','x\ny');S.append(st(s));s.begin();[s.set(f'k{i}',i) for i in range(4)];s.delete('a');s.commit();S.append(st(s));s.set('é',{'n':[1,2]});S.append(st(s));s.delete('k1');S.append(st(s));s.close();return S,open(p,'rb').read()
    @t
    def k5():
        S,b=build(P());last=0
        for n in range(len(b)+1):
            p=P();open(p,'wb').write(b[:n]);x=O(p);g=st(x);x.close();assert g in S,f'cut at byte {n} of {len(b)}: state {g} never existed';i=S.index(g);assert i>=last,f'cut at byte {n}: went back';last=i
        eq(last,len(S)-1,'complete file')
    @t
    def k6():
        S,b=build(P())
        for n in range(0,len(b)+1,3):
            p=P();open(p,'wb').write(b[:n]);x=O(p);g=st(x);x.set('new',n);x.close();y=O(p);eq(st(y),{**g,'new':n},f'cut at byte {n}, write, reopen');y.close()
    @t
    def k7():
        p=P();s=O(p);s.set('a',1);n=os.path.getsize(p);s.set('b','hello world');s.close();b=open(p,'rb').read()
        for i in range(n,len(b)-1):
            q=P();c=bytearray(b);c[i]^=1;open(q,'wb').write(c);x=O(q);eq(st(x),{'a':1},f'byte {i-n} of the last record changed');x.close()
    @t
    def k8():
        C[0]=1000.;p=P();s=O(p);s.set('a',1,ttl=10);s.set('b',2,ttl=10);s.set('b',3);s.set('c',4,ttl=5);C[0]=1005.;eq(s.get('c'),None,'at expiry');eq(s.keys(),['a','b'],'keys');eq(s.delete('c'),False,'delete expired');eq(O(p).keys(),['a','b'],'reopened');C[0]=1009.9;eq(O(p).get('a'),1,'just before');C[0]=1010.;eq(O(p).keys(),['b'],'reopened later');eq(s.snapshot().keys(),['b'],'snapshot')
    @t
    def k9():
        s=O(P());s.set('a',[1]);x=s.snapshot();s.set('a',2);s.set('b',1);eq((x.get('a'),x.keys()),([1],['a']),'old snapshot');s.begin();s.set('c',1);y=s.snapshot();s.rollback();eq(y.keys(),['a','b','c'],'in a transaction');eq(x.get('zz',7),7,'default');C[0]=2000.;s.set('t',1,ttl=5);z=s.snapshot();C[0]=2100.;eq(z.get('t'),1,'taken before expiry, whatever happens later')
    @t
    def k10():
        C[0]=1000.;p=P();s=O(p)
        for i in range(500): s.set('a',i);s.set(f'x{i}',i);s.delete(f'x{i}')
        s.set('t',1,ttl=10);s.compact();assert os.path.getsize(p)<1000,f'{os.path.getsize(p)} bytes left';s.set('b',2);eq(st(O(p)),{'a':499,'b':2,'t':1},'reopened');C[0]=1010.;eq(st(O(p)),{'a':499,'b':2},'expiry kept');s.begin();rs(RuntimeError,s.compact,'compact')
if kind=='bugs':
    C=[0.];ck=lambda:C[0]
    @t
    def b1():
        from lru import Cache
        C[0]=0;c=Cache(2,10,ck);c.put('a',1);c.put('b',2);c.get('a');c.put('c',3);eq((c.get('a'),c.get('b'),c.get('c')),(1,None,3),'read counts as use');c.put('a',5);eq(len(c),2,'overwrite');eq((c.get('a'),c.get('c')),(5,3),'overwrite evicts nothing')
        C[0]=0;c=Cache(2,10,ck);c.put('a',1);C[0]=5;c.put('b',2);c.get('a');C[0]=10;eq(c.get('a'),None,'at expiry');c=Cache(2,10,ck);C[0]=0;c.put('old',1);C[0]=5;c.put('b',2);c.get('old');C[0]=11;c.put('c',3);eq((c.get('b'),c.get('c'),len(c)),(2,3,2),'expired entry goes before live ones');C[0]=99;eq(len(c),0,'len')
    @t
    def b2():
        from money import split
        eq(split(100,[1,1,1]),[34,33,33],'100');eq(split(-100,[1,1,1]),[-34,-33,-33],'-100')
        for _ in range(400):
            w=[R.randrange(0,9) for _ in range(R.randrange(1,7))]
            if not sum(w): continue
            n=R.randrange(-10**R.choice((3,20)),10**4);p=split(n,w);eq(sum(p),n,f'sum of split({n},{w})');eq(split(-n,w),[-x for x in p],'mirror');assert all(abs(x*sum(w)-n*y)<sum(w) for x,y in zip(p,w)),f'split({n},{w}) is off by a cent or more'
        rs(ValueError,lambda:split(5,[0]),'zero weights')
    @t
    def b3():
        from rate import Limiter
        C[0]=0;l=Limiter(2,60,ck);eq([l.allow('a') for _ in range(4)],[True,True,False,False],'first');C[0]=30;eq(l.allow('a'),False,'retry');C[0]=60;eq([l.allow('a') for _ in range(3)],[True,True,False],'exactly one window later');l.allow('b');C[0]=200;eq(l.clients(),0,'clients');eq(l.allow('b'),True,'b');eq(l.clients(),1,'clients')
    @t
    def b4():
        from order import build_order,Cycle
        d={'app':['lib','lib','core'],'lib':['core']};c=json.dumps(d);eq(build_order(d),['core','lib','app'],'duplicate need');eq(json.dumps(d),c,'input unchanged');eq(build_order(d),['core','lib','app'],'second call');eq(build_order({'z':[],'b':['a'],'a':[],'c':['a']}),['a','b','c','z'],'alphabetical');rs(Cycle,lambda:build_order({'a':['b'],'b':['a']}),'cycle');rs(Cycle,lambda:build_order({'a':['a']}),'self')
    @t
    def b5():
        from table import parse
        for x,y in(('a,b\n',[['a','b']]),('a,\n,b',[['a',''],['','b']]),('"x ""y"", z",1\r\n2,3',[['x "y", z','1'],['2','3']]),('"a\nb",c\n',[['a\nb','c']]),('a\n\nb',[['a'],[''],['b']]),('""',[['']]),('"a\r\nb"\r\n',[['a\r\nb']]),('',[]),(' a , b ',[[' a ',' b ']]),('a\x0bb,c\u2028d',[['a\x0bb','c\u2028d']])): eq(parse(x),y,repr(x))
    @t
    def b6():
        from invoice import Invoices
        r={'EUR':1_000_000,'USD':1_100_000};i=Invoices(r,ck);L=[('a',5),('b',5),('c',5),('d',-3)];a=i.render(1,L,'EUR');b=i.render(1,L,'USD');eq((a['total'],b['total'],b['currency']),(12,13,'USD'),'two currencies');eq(b['notes'],['rate 1100000'],'notes');eq(i.render(2,L,'EUR')['notes'],['rate 1000000'],'notes of another invoice');n=['x'];eq(i.render(3,L,'EUR',n)['notes'],['x','rate 1000000'],'own notes');eq(n,['x'],'caller notes');a['lines'].clear();a['notes'].append('q');z=i.render(1,L,'EUR');eq((len(z['lines']),z['notes']),(4,['rate 1000000']),'after changing a result');r['USD']=2_000_000;eq(i.render(1,L,'USD')['total'],24,'after a rate change')
        for _ in range(200):
            r['X']=R.randrange(1,3*10**6);L=[(str(j),R.randrange(-50,500)) for j in range(6)];o=i.render(9,L,'X');eq(sum(c for _,c in o['lines']),o['total'],f'sum of lines at rate {r["X"]}')
res={}
def run():
    for n,f in T.items():
        try: f();res[n]=''
        except BaseException as x: res[n]=(str(x) or type(x).__name__)[:350] if isinstance(x,AssertionError) else f'{type(x).__name__}: {x}'[:350]
        print('RES '+json.dumps({n:res[n]}),flush=True)
run();os._exit(0)
