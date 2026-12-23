"""python den_hau_ky.py <thư mục khung> <a.wav> <ra.mp4> [rộng]   Hậu kỳ: loé sáng (bloom), chỉnh màu theo cảm xúc, tối góc, hạt phim, tên phim, chuẩn hoá -14 LUFS."""
import sys, os, subprocess, json, re
from concurrent.futures import ThreadPoolExecutor
import numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
import den_kich_ban as K
from motion import smooth, FPS
I, A, OUT = sys.argv[1:4]; W = int(sys.argv[4]) if len(sys.argv) > 4 else 1080; H = W*16//9; HERE = os.path.dirname(os.path.abspath(__file__)); N = round(K.END*FPS)
have = sorted(int(f[:4]) for f in os.listdir(I) if re.fullmatch(r'\d{4}\.png', f)); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vig = 1-.34*np.clip(((xx/W-.5)/.72)**2+((yy/H-.5)/.70)**2-.12, 0, 1)[..., None]
GR = [np.random.default_rng(i).normal(size=(H, W, 1)).astype(np.float32) for i in range(6)]
def title():
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(HERE+'/BeVietnamPro-ExtraBold.ttf', round(W*.088)); s = 'ĐÈN CUỐI PHỐ'; w = sum(d.textlength(c, font=f) for c in s)+W*.006*(len(s)-1); x = (W-w)/2
    for c in s: d.text((x, H*.905), c, font=f, fill=255, anchor='lm'); x += d.textlength(c, font=f)+W*.006
    return im
TI = title(); TS = np.asarray(TI.filter(ImageFilter.GaussianBlur(W*.012)), np.float32)[..., None]/255; TI = np.asarray(TI, np.float32)[..., None]/255
def frame(f):
    t = f/FPS; g = max([h for h in have if h <= f] or have[:1]); im = Image.open(f'{I}/{g:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS); x = np.asarray(im, np.float32)/255; w = float(K.warm(t))
    s = im.resize((W//4, H//4), Image.BOX); b = np.asarray(s, np.float32)/255; l = b.max(2, keepdims=True); b = b*np.clip((l-.74)/.26, 0, 1)**1.2; B = Image.fromarray((np.clip(b, 0, 1)*255).astype(np.uint8)); glow = 0
    for r, k in((W*.0035, .22), (W*.011, .20), (W*.034, .22)): glow = glow+np.asarray(B.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32)/255*k
    x = 1-(1-x)*(1-np.clip(glow*np.array([1, .86, .66], np.float32), 0, 1))                                        # loé sáng ngả ấm như kính phim
    y = (x@np.array([.2126, .7152, .0722], np.float32))[..., None]; lo, hi = (1-y)**2, y**1.5
    cold, warmc = np.array([-.010, .004, .030], np.float32), np.array([.030, .010, -.026], np.float32); x = x+lo*np.array([-.006, .004, .016], np.float32)*1.0+hi*(cold*(1-w)+warmc*w)
    x = y+(x-y)*(1.04+.10*w); x = np.clip(x, 0, 1); x = x+(x*x*(3-2*x)-x)*.22; x = x*vig+GR[f % 6]*.011
    k = float(smooth(17.9, 18.7, t)); x = x*(1-.42*TS*k); x = x*(1-TI*k)+np.array([1., .93, .80], np.float32)*TI*k
    x = x*float(smooth(-.05, .45, t))*float(1-smooth(K.END-.55, K.END-.04, t)); return (np.clip(x, 0, 1)*255+.5).astype(np.uint8).tobytes()
if __name__ == '__main__':
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', A, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex('{'):r.rindex('}')+1])
    af = f"loudnorm=I=-14:TP=-1.2:LRA=14:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', A, '-af', af, '-ar', '48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for c in range(0, N, 16): [p.stdin.write(b) for b in ex.map(frame, range(c, min(N, c+16)))]
    p.stdin.close(); p.wait(); print('xong', OUT, 'LUFS gốc', m['input_i'])
