import sys,os,json,subprocess,tempfile
sys.path.insert(0,os.getcwd()); sys.dont_write_bytecode=True; from sheet import Sheet
R=[]; T=tempfile.mkdtemp()
def bad(f):
    try: f()
    except ValueError: return True
    return False
def S(**k): s=Sheet(); [s.set(a,b) for a,b in k.items()]; return s
def v(f,**k): s=S(**k); s.set('Z9',f); x=s.get('Z9'); return x
def eq(a,b): return type(a) is type(b) and a==b if not isinstance(b,str) else isinstance(a,str) and str(a)==b
def t(g,doc,f):
    try: ok=f(); ok=ok is True; w=''
    except BaseException as e: ok=False; w=type(e).__name__+' '+str(e)[:70]
    R.append((g,ok)); ok or print('틀림:',g,doc,w)
def V(g,f,e,**k): t(g,f'{f} -> {e!r}',lambda:eq(v(f,**k),e))
for f,e,k in [('=1+2*3',7,{}),('=-2^2',4,{}),('=2^3^2',64,{}),('=2*-3',-6,{}),('=6/3',2,{}),('=7/2',3.5,{}),('="a""b"&1/2','a"b0.5',{}),('=1&2+3','15',{}),('=1+2=3',True,{}),('="abc"="ABC"',True,{}),('=99<"a"',True,{}),('=A1="",',"#ERR!",{}),('=A1=""',True,{}),('=A1=0',True,{}),('=A1+1',1,{}),('=A1+1',6,dict(A1='5')),('="5"+1',6,{}),('="x"+1','#VALUE!',{}),('=TRUE+1',2,{}),('=TRUE&A1','TRUE',{}),('=A1&"x"','3x',dict(A1='=6/2')),('=a1+$A$1',8,dict(A1='4')),('=(1','#ERR!',{}),('=1 2','#ERR!',{}),('=','#ERR!',{}),('=A1:A2','#VALUE!',{})]: V('식',f,e,**k)
D=dict(A1='1',A2='x',A4='=TRUE',A5='2.5')
for f,e,k in [('=SUM(A1:A5)',3.5,D),('=COUNT(A1:A5)',2,D),('=AVG(A1:A5)',1.75,D),('=sum(A1:A5,"4",TRUE)',8.5,D),('=SUM(A1:A5,"q")','#VALUE!',D),('=MIN(B1:B3)',0,D),('=AVG(B1:B3)','#DIV/0!',D),('=IF(1,2,1/0)',2,D),('=IF(0,1)',False,D),('=IF(1)','#VALUE!',D),('=ROUND(2.5,0)',3,{}),('=ROUND(-2.5,0)',-3,{}),('=ROUND(1.005,2)',1.01,{}),('=ROUND(1250,-2)',1300,{}),('=LEN(12.0)',2,{}),('=FOO(1)','#NAME?',{}),('=foo','#NAME?',{}),('=SUM(A5:A1)',3.5,D)]: V('함수',f,e,**k)
for f,e,k in [('=1/0','#DIV/0!',{}),('=A1+"x"','#DIV/0!',dict(A1='=1/0')),('=SUM(A1:A2)','#NAME?',dict(A2='=zz')),('=IF(1,5,A1)',5,dict(A1='=1/0'))]: V('오류',f,e,**k)
t('오류','도는 식과 그것을 쓰는 칸',lambda:(lambda s:[str(s.get(x)) for x in('A1','A2','A3','B1')]==['#CYCLE!']*4 and s.get('B2')==1)(S(A1='=A2',A2='=A3',A3='=A1+1',B1='=A2+1',B2='1')))
t('오류','IF 가 안 고른 쪽은 돌지 않음',lambda:S(A1='=IF(1,3,A1)').get('A1')==3)
t('오류','고치면 풀림',lambda:(lambda s:(s.get('A1'),s.set('A2','5'),s.get('A1'))[2]==5)(S(A1='=A2',A2='=A1')))
t('오류','긴 사슬 300칸',lambda:(lambda s:([s.set(f'A{i}',f'=A{i-1}+1') for i in range(2,301)],s.get('A300')==300)[1])(S(A1='1')))
def ins(f,m,a,e,at='A1'): 
    def g(): s=Sheet(); s.set(at,f); getattr(s,m)(*a); got=[s.raw(x) for x in('A1','B1','A2','A3','C1','A10','A12','J1') if s.raw(x)]; return got==[e] or got
    t('옮기기',f'{f} {m}{a}',lambda:g())
ins('=A5+$b$6','insert_rows',(3,2),'=A7+$b$8'); ins('=sum( A2:A5 )&"A5"','insert_rows',(3,),'=sum( A2:A6 )&"A5"'); ins('=SUM(A2:A5)','insert_rows',(2,),'=SUM(A3:A6)'); ins('=SUM(A2:A5)','insert_rows',(6,),'=SUM(A2:A5)'); ins('=A5+A6','delete_rows',(5,),'=#REF!+A5'); ins('=SUM(A3:A8)','delete_rows',(2,3),'=SUM(A2:A5)'); ins('=SUM(A3:A4)+1','delete_rows',(2,4),'=SUM(#REF!)+1'); ins('=SUM(A3:A8)','delete_rows',(7,5),'=SUM(A3:A6)'); ins('=Z1+AA2+$C3','insert_cols',(3,),'=AA1+AB2+$D3'); ins('=C1+D1','delete_cols',(3,),'=#REF!+C1'); ins('=SUM(B1:D4)','delete_cols',(4,),'=SUM(B1:C4)'); ins('=LOG10(A5)','insert_rows',(2,),'=LOG10(A6)'); ins('A5','insert_rows',(3,),'A5')
t('옮기기','칸도 움직임',lambda:(lambda s:(s.insert_rows(2),s.raw('A1')=='1' and s.raw('A2')=='' and s.raw('A3')=='2' and s.get('B3')==2)[1])(S(A1='1',A2='2',B2='=A2')))
t('옮기기','지운 뒤 값',lambda:(lambda s:(s.delete_rows(1),str(s.get('B1'))=='#REF!')[1])(S(A1='1',B2='=A1')))
def cpy(k,a,b,e): t('복사',f'{k} {a}->{b}',lambda:(lambda s:(s.copy(a,b),[s.raw(x) for x in e]==list(e.values()) or [s.raw(x) for x in e])[1])(S(**k)))
cpy(dict(B2='=A1+$A1+A$1+$A$1'),'B2','C4',dict(C4='=B3+$A3+B$1+$A$1',B2='=A1+$A1+A$1+$A$1')); cpy(dict(B2='=A1'),'B2','B1',dict(B1='=#REF!')); cpy(dict(A1='1',A2='2',A3='3'),'A1:A3','A2',dict(A1='1',A2='1',A3='2',A4='3')); cpy(dict(A1='1',C1='9',C2='8'),'A1:A2','C1',dict(C1='1',C2='')); cpy(dict(B3='=SUM(B1:B2)&"B1"'),'B3','D3',dict(D3='=SUM(D1:D2)&"B1"'))
def undo():
    s=S(A1='1',A2='=A1'); s.insert_rows(1); s.copy('A3','B3'); a=s.raw('B3'); s.undo(); b=s.raw('B3'); s.undo(); c=s.raw('A2'); s.redo(); d=s.raw('A3'); s.set('C1','z'); return [a,b,c,d,s.redo()]==['=B2','','=A1','=A2',False] and s.undo() and s.undo() and s.undo() and s.undo() and s.undo() is False and s.get('A1') is None
t('되돌리기','섞어서',undo); t('되돌리기','틀린 이름은 안 남음',lambda:(lambda s:([1 for r in('A0','1A','','A1:B2') if not bad(lambda:s.set(r,'1'))]==[] and s.undo() is False))(Sheet()))
def rt():
    s=S(A1='a,"b"\nc',C2='=1/2',B3='=TRUE'); x=s.to_csv(); q=Sheet.from_csv(x); return q.raw('A1')=='a,"b"\nc' and q.raw('C2')=='=1/2' and q.to_csv()==x and [l.split(',') for l in q.to_csv(True).replace('"a,""b""\nc"','K').splitlines()]==[['K','',''],['','','0.5'],['','TRUE','']]
t('csv','왕복',rt)
def cli(*a): r=subprocess.run([sys.executable,'-X','utf8','cli.py',*a],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=15); return r.returncode,r.stdout.strip(),r.stderr.strip()
f=os.path.join(T,'a.csv')
t('cli','넣고 읽기',lambda:cli(f,'set','A1','3')[0]==0 and cli(f,'set','B1','=A1*2')[0]==0 and cli(f,'get','B1')[:2]==(0,'6') and cli(f,'show')[1]=='3,6')
t('cli','오류',lambda:all(r[0]==1 and len(r[2].splitlines())==1 for r in [cli(os.path.join(T,'no.csv'),'get','A1'),cli(f,'get','1A'),cli(f,'zzz')]))
g={}
for a,ok in R: g.setdefault(a,[0,0]); g[a][0]+=ok; g[a][1]+=1
print('SCORE',sum(x[1] for x in R),len(R),json.dumps(g,ensure_ascii=False))
