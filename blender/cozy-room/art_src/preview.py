"""python3 preview.py out.png module[:name,name] [scale]  - contact sheet for checking artwork."""
import sys, importlib, subprocess, os; from kit import *
out, spec = sys.argv[1:3]; sc = float(sys.argv[3]) if len(sys.argv) > 3 else .6; mod, _, names = spec.partition(':'); A = importlib.import_module(mod).A; names = names.split(',') if names else list(A)
x = y = rh = 0; W = 1500; h = ''
for n in names:
    a = A[n]; w_, h_ = a.w * sc, a.h * sc
    if x + w_ > W: x = 0; y += rh + 6; rh = 0
    h += f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w_}px;height:{h_}px;overflow:hidden"><div style="transform:scale({sc});transform-origin:0 0">{a.svg()}</div></div>'; x += w_ + 6; rh = max(rh, h_)
t = os.path.splitext(out)[0] + '.html'; open(t, 'w').write(f'<body style="margin:0;background:#888">{h}'); subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render.mjs'), t, out, str(W), str(int(y + rh)), os.path.splitext(out)[0] + '-chrome'], check=True)
