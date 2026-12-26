"""python lv.py file...: RMS / peak per 10 s"""
from ld import *
R = []
for f in sys.argv[1:]:
    x = np.load(f, mmap_mode='r') if f.endswith('npy') else sf.read(f)[0]; m = np.asarray(x, dtype=np.float64); k = SR * 10
    e = 10 * np.log10((m ** 2).mean(1).reshape(-1, k).mean(1) + 1e-12); p = 20 * np.log10(np.abs(m).max(1).reshape(-1, k).max(1) + 1e-9); R.append((e, p))
for i in range(72): print(f'{i*10:4d}', '   '.join(f'{e[i]:6.1f}/{p[i]:6.1f}' for e, p in R), end='\n' if i % 3 == 2 else '  | ')
