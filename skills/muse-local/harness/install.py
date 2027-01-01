"""Connect the harness to pi and omp from a local copy. python install.py [--remove]"""
import pathlib,sys
H=pathlib.Path(__file__).resolve().parent; home=pathlib.Path.home()
for tool in ('pi','omp'):
    d=home/f'.{tool}'/'agent'/'extensions'
    if not d.parent.exists(): continue
    d.mkdir(exist_ok=True); f=d/'common-harness.ts'
    if '--remove' in sys.argv: f.unlink(missing_ok=True); print(tool,'removed'); continue
    f.write_text(f'// Only a link. The harness itself is in the {H.name} folder\nexport {{ default }} from "{(H/(tool+".ts")).as_posix()}";\n',encoding='utf-8'); print(tool,'installed')
