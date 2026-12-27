"""python check_booking.py booking.html screenshot.png : 10 checks, empty text = passed"""
import re,sys,json
from playwright.sync_api import sync_playwright
def check(p,shot):
    src=open(p,encoding='utf-8').read();res={};Q=lambda n:f'[data-testid={n}]'
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome')
        def case(n,f,w=1100):
            g=b.new_page(viewport=dict(width=w,height=1000));g.set_default_timeout(3000)
            try: g.goto('file:///'+str(p).replace('\\','/'));f(g);res[n]=''
            except Exception as x: res[n]=str(x)[:300]
            g.close()
        def eq(a,e,w): assert a==e,f'{w}: got {a!r}, expected {e!r}'
        cs=lambda g,s,k,i=0:g.locator(s).nth(i).evaluate(f'e=>getComputedStyle(e)["{k}"]')
        pr=lambda g,s:[x.get_attribute('aria-pressed')=='true' for x in g.locator(Q(s)).all()]
        num=lambda s:int(re.sub(r'\D','',s) or -1)
        def u1(g):
            eq(g.locator('h1'+Q('title')).count(),1,'h1 title');eq((cs(g,'h1','fontSize'),cs(g,'h1','fontWeight')),('28px','700'),'h1 type');x=g.locator('h1').bounding_box();eq((round(x['x']),round(x['y'])),(94,48),'position of the h1 (left, top)')
        def u2(g):
            eq(g.locator(Q('class-card')).count(),3,'cards');c=g.locator(Q('class-card'));B=[c.nth(i).bounding_box() for i in range(3)];eq(len({round(x['y']) for x in B}),1,'rows');eq([round(B[i+1]['x']-B[i]['x']-B[i]['width']) for i in(0,1)],[16,16],'gaps');eq((cs(g,Q('class-card'),'borderRadius'),cs(g,Q('class-card'),'paddingLeft')),('16px','24px'),'card radius and padding');eq(pr(g,'class-card'),[True,False,False],'start');L=lambda i:c.nth(i).evaluate('e=>{let s=getComputedStyle(e);return s.backgroundColor+s.borderColor+s.boxShadow+s.outlineStyle+s.outlineColor}');a=L(0);assert a!=L(1),'selected card looks the same';c.nth(1).click();eq(pr(g,'class-card'),[False,True,False],'after a click');c.nth(2).focus();g.keyboard.press('Enter');eq(pr(g,'class-card'),[False,False,True],'after Enter')
        def u3(g):
            s=g.locator(Q('slot'));n=s.count();assert n>=6,f'{n} times';d=[i for i in range(n) if s.nth(i).is_disabled()];assert d and len(d)<n-1,'disabled times: '+str(d);f=[i for i in range(n) if i not in d];assert not any(pr(g,'slot')),'selected at the start';k=lambda i:s.nth(i).evaluate('e=>{let s=getComputedStyle(e);return s.color+s.backgroundColor+s.opacity+s.textDecorationLine}');assert k(d[0])!=k(f[0]),'sold out looks the same';s.nth(f[0]).click();s.nth(f[1]).click();eq([i for i,x in enumerate(pr(g,'slot')) if x],[f[1]],'selected')
        def u4(g):
            m,p2=g.locator(Q('minus')),g.locator(Q('plus'));eq((num(g.inner_text(Q('count'))),m.is_disabled(),p2.is_disabled()),(1,True,False),'start');[p2.click() for _ in range(3)];eq((num(g.inner_text(Q('count'))),m.is_disabled(),p2.is_disabled()),(4,False,True),'at 4')
        def u5(g):
            t=lambda:g.inner_text(Q('total')).strip();a=t();assert re.search(r'\d{1,3}(,\d{3})+원',a),f'format {a!r}';g.click(Q('plus'));eq(num(t()),num(a)*2,'two people');g.locator(Q('class-card')).nth(1).click();x=t();assert str(format(num(x)//2,','))in g.locator(Q('class-card')).nth(1).inner_text(),f'{x} does not match the second card'
        def u6(g):
            assert not g.locator(Q('done')).is_visible(),'confirmation visible at the start';eq(g.locator(Q('submit')).is_disabled(),True,'submit at the start');s=g.locator(Q('slot')+':not([disabled])').first;s.click();z=re.search(r'\d+:\d+',s.inner_text());g.click(Q('plus'));g.click(Q('submit'));d=g.inner_text(Q('done'));assert '2' in d and (not z or z[0] in d),f'confirmation {d!r}'
        V={'--bg':'#f4f1ea','--surface':'#fffdf8','--ink':'#22301f','--muted':'#6b7566','--line':'#e2ddd0','--accent':'#2f6b46','--accent-soft':'#dfeadf','--warn':'#b4532a'}
        def u7(g):
            for k,v in V.items(): eq(g.evaluate(f'getComputedStyle(document.documentElement).getPropertyValue("{k}").trim().toLowerCase()'),v,k)
            css=''.join(re.findall(r'<style[^>]*>(.*?)</style>',src,re.S));body=re.sub(r':root\s*\{.*?\}','',css,count=1,flags=re.S);x=re.findall(r'#[0-9a-fA-F]{3,8}\b|(?:rgb|hsl)a?\([^)]*\)|(?<=[:\s])(?:white|black|red|green|gray|grey)(?=[\s;])',body);assert not x,f'other colours: {x[:5]}'
        def u8(g):
            f=g.evaluate('[...new Set([...document.body.querySelectorAll("*")].filter(e=>e.offsetParent&&e.innerText&&!["SCRIPT","STYLE"].includes(e.tagName)).map(e=>getComputedStyle(e).fontSize))]');x=[a for a in f if a not in('28px','17px','15px','13px')];assert not x,f'other font sizes {x}'
            s=g.evaluate('[...document.body.querySelectorAll("*")].filter(e=>e.offsetParent).flatMap(e=>{let s=getComputedStyle(e);return["paddingTop","paddingLeft","marginBottom","marginTop","rowGap","columnGap"].map(k=>[e.className||e.tagName,k,s[k]])}).filter(x=>/^[\\d.]+px$/.test(x[2])&&parseFloat(x[2])%4)');assert not s,f'not in steps of 4px: {s[:4]}'
        def u9(g):
            o=g.evaluate('document.documentElement.scrollWidth-innerWidth');assert o<=0,f'{o}px too wide';c=[g.locator(Q('class-card')).nth(i).bounding_box() for i in range(3)];eq(len({round(x['x']) for x in c}),1,'columns');eq(round(g.locator('h1').bounding_box()['x']),16,'left padding');h=[round(x.bounding_box()['height']) for x in g.locator('button').all() if x.is_visible()];assert min(h)>=40,f'button heights {sorted(set(h))[:3]}'
        def u10(g):
            css=''.join(re.findall(r'<style[^>]*>(.*?)</style>',src,re.S));rest=re.sub(r'<style.*?</style>','',src,flags=re.S);bad=[]
            if re.search(r'<[^>]+\sstyle\s*=',rest): bad.append('inline style')
            if '!important' in css: bad.append('!important')
            if re.search(r'<[^>]+\son(click|change|input|key\w+)\s*=',rest): bad.append('inline event handler')
            un=[c for c in set(re.findall(r'\.([A-Za-z_][\w-]*)(?=[^{}]*\{)',css)) if not re.search(r'(?<![\w-])'+re.escape(c)+r'(?![\w-])',rest)]
            if un: bad.append(f'unused classes {un[:5]}')
            assert not bad,'; '.join(bad)
        for n,f in(('U1',u1),('U2',u2),('U3',u3),('U4',u4),('U5',u5),('U6',u6),('U7',u7),('U8',u8),('U9',lambda g:0),('U10',u10)): 
            case(n,u9,390) if n=='U9' else case(n,f)
        for w,s in((1100,''),(390,'-m')):
            g=b.new_page(viewport=dict(width=w,height=900));g.goto('file:///'+str(p).replace('\\','/'));g.wait_for_timeout(300);g.screenshot(path=str(shot).replace('.png',s+'.png'),full_page=True);g.close()
        b.close()
    return res
if __name__=='__main__':
    import os
    print(json.dumps(check(*map(os.path.abspath,sys.argv[1:3])),ensure_ascii=False,indent=1))
