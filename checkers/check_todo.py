"""python check_todo.py index.html screenshot.png : 11 checks, empty text = passed"""
import json,re,sys,time,os,pathlib

def check_ui(p,shot):
    from playwright.sync_api import sync_playwright
    r={};q=lambda n:f'[data-testid={n}]'
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome')
        def case(name,f,w=1100):
            c=b.new_context(viewport={'width':w,'height':800},offline=True);g=c.new_page();g.set_default_timeout(3000);er=[];g.on('pageerror',lambda e:er.append(str(e)))
            try: g.goto(p.as_uri());f(g);r[name]=''
            except Exception as x: r[name]=(str(x).split('Call log')[0].strip()+(' | JS error: '+er[0] if er else ''))[:300]
            c.close()
        def add(g,*a):
            for x in a: g.fill(q('new-task'),x);g.press(q('new-task'),'Enter')
        vis=lambda g:[e.inner_text().strip() for e in g.locator(q('task-text')).all() if e.is_visible()]
        def eq(a,e,w): assert a==e,f'{w}: got {a!r}, expected {e!r}'
        def r1(g): add(g,'a','  ','b');eq(vis(g),['a','b'],'after adding a, blank, b');eq(g.input_value(q('new-task')),'','input after Enter')
        def r2(g): add(g,'a');[eq(g.locator(q('task')).locator(q(n)).count(),1,n+' inside task') for n in('task-text','toggle','delete')]
        def tog(g,i): g.locator(q('toggle')).nth(i).click(force=True)
        def r3(g): add(g,'a','b','c');tog(g,1);g.click(q('filter-active'));eq(vis(g),['a','c'],'active filter');g.click(q('filter-done'));eq(vis(g),['b'],'done filter');g.click(q('filter-all'));eq(vis(g),['a','b','c'],'all filter')
        def r4(g): add(g,'a','b');tog(g,0);eq(g.inner_text(q('remaining')).strip(),'1','remaining')
        def r5(g):
            add(g,'a');g.dblclick(q('task-text'));eq(g.input_value(q('edit')),'a','edit value');g.fill(q('edit'),'z');g.press(q('edit'),'Escape');eq(vis(g),['a'],'after Escape')
            g.dblclick(q('task-text'));g.fill(q('edit'),'z');g.press(q('edit'),'Enter');eq(vis(g),['z'],'after Enter')
        drag=lambda g,i,j:g.locator(q('task')).nth(i).drag_to(g.locator(q('task')).nth(j))
        def r6(g): add(g,'a','b','c');drag(g,2,0);eq(vis(g),['c','a','b'],'after dragging c onto a');drag(g,0,2);eq(vis(g),['a','b','c'],'after dragging c onto the last task b')
        def r7(g): add(g,'a','b','c');tog(g,1);drag(g,2,0);g.reload();eq(vis(g),['c','a','b'],'after reload');eq(g.inner_text(q('remaining')).strip(),'2','remaining after reload')
        def r8(g):
            add(g,'a','b','c');t=g.locator(q('task')).nth(1);t.hover();t.locator(q('delete')).click();eq(vis(g),['a','c'],'after delete');g.evaluate('document.activeElement&&document.activeElement.blur()');g.keyboard.press('Control+z');eq(vis(g),['a','b','c'],'after Ctrl+Z')
        def r9(g): add(g,'a','b','c','d');tog(g,1);g.click(q('filter-active'));drag(g,2,0);eq(vis(g),['d','a','c'],'active filter after dragging d onto a');g.click(q('filter-all'));eq(sorted(vis(g)),['a','b','c','d'],'all tasks')
        def r10(g): x='<b>x</b><img src=x onerror=alert(1)>';add(g,x);eq(vis(g),[x],'literal text')
        def r11(g): add(g,'긴 할 일 '*20,'w'*120);o=g.evaluate('document.documentElement.scrollWidth-innerWidth');assert o<=0,f'page is {o}px too wide at 390px'
        for n,f in enumerate((r1,r2,r3,r4,r5,r6,r7,r8,r9,r10),1): case(f'R{n}',f)
        case('R11',r11,390)
        if shot:
            def s(g): add(g,'장보기: 우유, 계란','보고서 초안 쓰기','운동 30분','책 20쪽 읽기');tog(g,1);g.screenshot(path=str(shot))
            case('_',s);r.pop('_')
        b.close()
    return r


if __name__ == '__main__':
    print(json.dumps(check_ui(pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()), ensure_ascii=False, indent=1))
