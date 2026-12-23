"""Giọng thoại tiếng Việt kèm mốc thời gian từng chữ (để khớp miệng).
    python giong_viet.py thoai.json out/
thoai.json: [{"ma":"a1","giong":"nam","loi":"Ê, mày thấy đèn kia không?","nhanh":12,"cao":18}, ...]
  giong: nam | nu    nhanh: % nhanh/chậm    cao: Hz cao/thấp hơn giọng gốc (đổi để tách từng nhân vật)
Ra: out/<ma>.wav (48 kHz mono, đã cắt khoảng lặng đầu) và out/moc.json {ma: {dai, chu: [[bắt đầu, dài, chữ], ...]}}
Lời thoại được gửi tới dịch vụ giọng đọc của Microsoft (edge-tts, cần mạng). Có bản tự thu thì dùng bản đó.
"""
import asyncio, json, os, subprocess, sys
import certifi
if os.environ.get('SSL_CERT_FILE'): certifi.where = lambda: os.environ['SSL_CERT_FILE']   # chạy sau proxy: dùng chứng chỉ của máy, vẫn kiểm chứng TLS
import edge_tts

GIONG = {'nam': 'vi-VN-NamMinhNeural', 'nu': 'vi-VN-HoaiMyNeural'}


async def mot_cau(c, out):
    e = edge_tts.Communicate(c['loi'], GIONG[c.get('giong', 'nam')], rate=f"{c.get('nhanh', 0):+d}%", pitch=f"{c.get('cao', 0):+d}Hz", boundary='WordBoundary')
    mp3, chu = f"{out}/{c['ma']}.mp3", []
    with open(mp3, 'wb') as f:
        async for x in e.stream():
            if x['type'] == 'audio': f.write(x['data'])
            elif x['type'] == 'WordBoundary': chu.append([x['offset']/1e7, x['duration']/1e7, x['text']])
    cat = max(0., chu[0][0]-.05); dai = chu[-1][0]+chu[-1][1]+.25-cat
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{cat:.3f}', '-t', f'{dai:.3f}', '-i', mp3, '-ac', '1', '-ar', '48000', f"{out}/{c['ma']}.wav"], check=True)
    os.remove(mp3)
    return c['ma'], {'dai': round(dai, 3), 'chu': [[round(a-cat, 3), round(b, 3), t] for a, b, t in chu]}


async def main(src, out):
    os.makedirs(out, exist_ok=True)
    kq = dict(await asyncio.gather(*(mot_cau(c, out) for c in json.load(open(src, encoding='utf8')))))
    json.dump(kq, open(f'{out}/moc.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for m, v in kq.items(): print(m, f"{v['dai']:.2f}s", ' '.join(t for _, _, t in v['chu']))

if __name__ == '__main__': asyncio.run(main(sys.argv[1], sys.argv[2]))
