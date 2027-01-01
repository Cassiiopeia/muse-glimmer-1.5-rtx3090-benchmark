"""pi 와 omp 에 공통 하네스를 잇는다. python install.py [--remove]"""
import pathlib,sys
H=pathlib.Path(__file__).resolve().parent; home=pathlib.Path.home()
for tool in ('pi','omp'):
    d=home/f'.{tool}'/'agent'/'extensions'
    if not d.parent.exists(): continue
    d.mkdir(exist_ok=True); f=d/'common-harness.ts'
    if '--remove' in sys.argv: f.unlink(missing_ok=True); print(tool,'뺌'); continue
    f.write_text(f'// 본체: {H.name} 폴더. 여기는 연결만 한다\nexport {{ default }} from "{(H/(tool+".ts")).as_posix()}";\n',encoding='utf-8'); print(tool,'이음')
