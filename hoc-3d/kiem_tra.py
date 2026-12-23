"""Đo chất lượng chuyển động trước khi render: chân trượt, chân lún đất, tay với tới sao, bước nhảy đột ngột. Vẽ biểu đồ so sánh."""
import sys; from nhay import *
from PIL import Image, ImageDraw
def report(name, L):
    f = lambda k: np.array([k(S) for S in L]); ok = True
    foot = f(lambda S: S['leg'][0][2]); want = f(lambda S: V(*S['feet'][0][:3])); gnd = [i for i, S in enumerate(L) if S['hip'][2] < 1.05 and S['feet'][0][3] < 1]
    slide = max([np.linalg.norm(foot[i][:2]-foot[i-1][:2]) for i in gnd if i-1 in gnd]+[0]); miss = np.linalg.norm(foot-want, axis=1).max()
    g = min(L, key=lambda S: abs(S['grab'])); reach = np.linalg.norm(g['arm'][1][2]-STAR)
    hand = f(lambda S: S['arm'][1][2]); head = f(lambda S: S['neck']); j = lambda p: np.linalg.norm(np.diff(p, 3, axis=0), axis=1).max()
    print(f"{name}: truot chan {slide:.4f} | chan lech dich {miss:.3f} | co tay-sao luc bat {reach:.2f} | hong thap nhat {f(lambda S:S['hip'][2]).min():.2f} cao nhat {f(lambda S:S['hip'][2]).max():.2f} | ankle min {foot[:,2].min():.2f} | jerk tay {j(hand):.2f} dau {j(head):.2f}")
    return hand, f(lambda S: S['hip'][2]), f(lambda S: S['head'][0]), f(lambda S: S['gaze'][0]*300), f(lambda S: S['head'][2])
if __name__ == '__main__':
    A, B = after(), before(); a, b = report('SAU  ', A), report('TRUOC', B)
    im = Image.new('RGB', (1300, 900), 'white'); d = ImageDraw.Draw(im)
    for r, (x, col) in enumerate(((b, '#d33'), (a, '#17a'))):
        for h, col2 in((x[0], col),):
            pts = [(330*(1+r*1.9)-250+p[0]*170, 420-p[2]*85) for p in h]; d.line(pts, fill='#bbb'); [d.ellipse((u-3, v-3, u+3, v+3), fill=col2) for u, v in pts]
        for k, (y0, sc) in enumerate(((620, 60), (760, 1.5), (0, 0), (0, 0))):
            if sc: d.line([(20+i*11, y0-(v*sc)) for i, v in enumerate(x[1+k])], fill=col, width=2)
        d.line([(20+i*11, 870-v) for i, v in enumerate(x[3])], fill=col); d.line([(20+i*11, 870-v) for i, v in enumerate(x[4])], fill=col, width=3)
    im.save(sys.argv[1])
