# -*- coding: utf-8 -*-
"""Giao diện Web chạy trực tiếp trên máy tính cho Xưởng Video (http://127.0.0.1:8765)."""
import datetime, json, os, subprocess, sys, threading, webbrowser
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import uvicorn

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

ROOT = Path(__file__).resolve().parent
OUT_ROOT = ROOT / 'video_xuat'
OUT_ROOT.mkdir(exist_ok=True)
PY = sys.executable

app = FastAPI(title='Xưởng Video Local')

STATE = {
    'running': False,
    'logs': [],
    'last_dir': '',
    'last_video': '',
    'last_cover': '',
    'error': '',
}

SAMPLES = {
    'anime': ('anime/mau/nhieu_vai.txt', 'anime/lam_phim.py'),
    'kich_tinh': ('tong_tai/phim/trong_sinh_thu.txt', 'tong_tai/lam_phim.py'),
    'ke_chuyen': ('ke_chuyen/MAU_HU_RUOC.txt', 'ke_chuyen/dung_phim.py'),
    've_tay': ('KICH_BAN_MAU.txt', 'engine/lam_video.py'),
}

PROMPTS = {
    'anime': '''Bạn là biên kịch video ngắn cho kênh MediaTop (Marketing, kinh doanh, công sở & đời sống). Hãy viết một kịch bản phim hoạt hình Anime 3D tiếng Việt (khoảng 45-60 giây) theo ĐÚNG định dạng dưới đây để phần mềm tự động dựng phim:

TÊN: <Tên phim ngắn gọn, gây tò mò>
NHẠC: nhẹ
VAI: Minh = nhân viên; Tư vấn = tư vấn viên; Mẹ = mẹ quê

CẢNH: văn phòng | Minh, Tư vấn
[Minh: làm việc, buồn]
Minh (buồn): <Lời thoại nhân vật 1>
Tư vấn (cười): <Lời thoại nhân vật 2>
KỂ: <Lời dẫn chuyện ngắn gọn, tự nhiên>

CẢNH: văn phòng, đêm + trong nhà, mâm cơm | Minh, Mẹ
[Minh: gọi điện, cười]
[Mẹ: gọi điện]
Mẹ (cười): <Lời thoại ấm áp>
Minh (cười): <Lời đáp>

KẾT: <Thông điệp dòng 1> | <Dòng 2> | <Câu hỏi tương tác cuối video?>

Quy tắc: Cảm xúc trong ngoặc chỉ dùng (bình thường, cười, mừng rỡ, buồn, khóc, giận, ngạc nhiên, lạnh, vênh). Mỗi câu ngắn gọn dưới 18 chữ, số viết bằng chữ.
Chủ đề tôi muốn viết là: [ĐIỀN CHỦ ĐỀ CỦA BẠN VÀO ĐÂY]''',
    'kich_tinh': '''Bạn là biên kịch phim ngắn kịch tính cho kênh MediaTop. Hãy viết kịch bản phim ngắn nhịp nhanh, có cú lật bất ngờ (khoảng 45-60 giây) theo ĐÚNG các từ khóa TÊN:, NHẠC:, VAI:, CẢNH:, CÓ:, VÀO:, KỂ:, XOÁY:, KẾT: như mẫu sau:

TÊN: <Tên phim kịch tính>
NHẠC: tram_lang
VAI: Vy = nữ chính nghèo; Khang = thiếu gia; Phong = tổng tài

CẢNH: văn phòng
CÓ: Vy (bình thường)
KỂ (Vy): <Lời dẫn mở đầu gay cấn ngay 3 giây đầu>
Khang (vênh, chỉ tay): <Lời thoại đối đầu>
Vy (lạnh): <Lời thoại phản công>
VÀO: Phong
Phong (lạnh, đút túi): <Lời thoại lật ngược tình thế>
KẾT: <Câu chốt dòng 1> | <Dòng 2>

Chủ đề / Cốt truyện tôi muốn viết là: [ĐIỀN CHỦ ĐỀ TÌNH HUỐNG / THƯƠNG TRƯỜNG / TỔNG TÀI CỦA BẠN]''',
    'ke_chuyen': '''Bạn là biên kịch phim hoạt hình người que của MediaTop (Marketing đa nền tảng & câu chuyện kinh doanh thực chiến). Hãy viết kịch bản khoảng 60-90 giây theo công thức 30% hài hước mở đầu + 30% kiến thức/bảng biểu thực tế + 40% bài học đọng lại, đúng định dạng sau:

TÊN: <Tên video 2 vế gây tò mò>
NHẠC: tươi

CẢNH: cửa hàng tiện lợi | Nam, Tuấn
Nam (lo): <Câu mở đầu đánh trúng nỗi đau kinh doanh/công việc>
Tuấn (ngạc nhiên, chốt): <Câu đáp hài hước>

BẢNG: <Tiêu đề bảng con số> | ghi chú: Minh họa thực tế
KỂ: <Lời dẫn trước bảng>
+ <Khoản 1> = <Số liệu>
+ <Khoản 2> = <Số liệu>
KỂ: <Lời giải thích ngắn gọn>

CẢNH: văn phòng | Nam, Tư vấn
Tư vấn (cười): <Lời tháo gỡ của chuyên gia MediaTop>

DANH SÁCH: <3 giải pháp hành động>
+ ✗ <Sai lầm cần dừng ngay>
+ ✓ <Giải pháp đúng số 1>
+ ✓ <Giải pháp đúng số 2>
KỂ: <Lời dẫn tóm tắt giải pháp>
DẤU: <Thông điệp đóng dấu đỏ dưới 4 chữ>
KỂ: <Kết quả sau khi thay đổi>

KẾT: <Câu đúc kết vế 1>, | <vế 2>. | <Câu hỏi mời khán giả bình luận?>
CHỮ BÌA: <Dòng 1 ngắn> | <Dòng 2 gây tò mò>

Chủ đề tôi muốn viết là: [ĐIỀN CHỦ ĐỀ MARKETING / KINH DOANH CỦA BẠN]''',
    've_tay': '''Bạn là biên tập viên kịch bản video vẽ tay bảng trắng (khung dọc 9:16 TikTok/Reels/Shorts) của MediaTop. Hãy viết kịch bản khoảng 45-60 giây (7 đến 9 Ô) theo ĐÚNG định dạng dưới đây:

TIÊU ĐỀ: <Tiêu đề thu hút>
NGUỒN: MediaTop – Giải pháp Marketing đa nền tảng

<Chữ to tối đa 18 ký tự> | <chữ nhỏ tối đa 28 ký tự>
<Câu lời đọc mở đầu gây tò mò ngay 3 giây đầu, viết số bằng chữ>.

1. <Ý chính 1> | <chữ phụ ngắn>
Một: <Lời đọc giải thích ngắn gọn 1-2 câu>.

2. <Ý chính 2> | <chữ phụ ngắn>
Hai: <Lời đọc giải thích ngắn gọn 1-2 câu>.

3. <Ý chính 3> | <chữ phụ ngắn>
Ba: <Lời đọc giải thích ngắn gọn 1-2 câu>.

<Tóm tắt giải pháp> | <ghi chú ngắn> @danhsach
- <Việc cần làm 1>
- <Việc cần làm 2>
- <Việc cần làm 3>
<Lời đọc tổng kết ngắn gọn>.

<Lời kêu gọi ngắn> | Nhắn ngay MediaTop! @logo
<Câu hỏi tương tác và mời bình luận hoặc nhắn tin cho MediaTop để được tư vấn>.

Chủ đề tôi muốn viết là: [ĐIỀN CHỦ ĐỀ MARKETING / DỊCH VỤ / KIẾN THỨC CỦA BẠN]''',
}


class RenderReq(BaseModel):
    loai: str = 'anime'
    script: str
    fake_tts: bool = False
    khung: str = 'doc'


def _run_job(req: RenderReq):
    STATE['running'] = True
    STATE['logs'] = []
    STATE['error'] = ''
    STATE['last_video'] = ''
    STATE['last_cover'] = ''
    try:
        if req.loai not in SAMPLES:
            raise RuntimeError('Loại video không hợp lệ.')
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        out_dir = OUT_ROOT / f'{req.loai}_{stamp}'
        out_dir.mkdir(parents=True, exist_ok=True)
        STATE['last_dir'] = str(out_dir)

        job = {
            'id': stamp,
            'script': req.script,
            'voice': 'auto:nam',
            'khung': req.khung,
            'nhac_vol': 50,
        }
        job_file = out_dir / 'job.json'
        job_file.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding='utf-8')

        env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
        if req.fake_tts:
            env['FAKE_TTS'] = '1'
        else:
            env.pop('FAKE_TTS', None)

        py_script = str(ROOT / SAMPLES[req.loai][1])
        STATE['logs'].append(f'>>> Bắt đầu dựng ({req.loai}) -> {out_dir.name}')
        proc = subprocess.Popen(
            [PY, '-u', py_script, str(job_file), str(out_dir)],
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace',
        )
        for line in proc.stdout:
            s = line.rstrip()
            if s:
                if s.startswith('{"ok":') and s.endswith('}'):
                    try:
                        inf = json.loads(s)
                        sec = inf.get('seconds', '')
                        phut = inf.get('phut_dung', '')
                        mat = len(inf.get('cau_mat_tieng') or [])
                        cb = len(inf.get('canh_bao') or [])
                        s = f'📊 Kiểm định đầu ra: Dài {sec}s · Thời gian dựng {phut} phút · Cảnh báo kịch bản: {cb} · Câu mất tiếng: {mat}'
                    except Exception:
                        pass
                STATE['logs'].append(s)
                print(s, flush=True)
        rc = proc.wait()
        mp4s = sorted([p for p in out_dir.glob('*.mp4') if not p.name.endswith('.t.mp4')], key=lambda p: p.stat().st_mtime, reverse=True)
        jpgs = sorted(list(out_dir.glob('*.jpg')), key=lambda p: p.stat().st_mtime, reverse=True)
        if rc != 0 or not mp4s:
            err_msg = f'Máy dựng dừng với mã lỗi {rc}.'
            info_f = out_dir / 'info.json'
            if info_f.exists():
                try:
                    err_msg = json.loads(info_f.read_text(encoding='utf-8')).get('error') or err_msg
                except Exception:
                    pass
            STATE['error'] = err_msg
            STATE['logs'].append('❌ LỖI: ' + err_msg)
        else:
            STATE['last_video'] = f'{out_dir.name}/{mp4s[0].name}'
            if jpgs:
                STATE['last_cover'] = f'{out_dir.name}/{jpgs[0].name}'
            STATE['logs'].append(f'✅ HOÀN TẤT! Đã xuất video: {mp4s[0].name}')
    except Exception as e:
        STATE['error'] = str(e)
        STATE['logs'].append(f'❌ LỖI: {e}')
    finally:
        STATE['running'] = False


@app.get('/api/sample/{loai}')
def get_sample(loai: str):
    if loai not in SAMPLES:
        raise HTTPException(404)
    p = ROOT / SAMPLES[loai][0]
    txt = p.read_text(encoding='utf-8') if p.exists() else ''
    return {'script': txt, 'prompt': PROMPTS.get(loai, '')}


@app.post('/api/render')
def start_render(req: RenderReq):
    if STATE['running']:
        raise HTTPException(409, 'Đang có một video đang dựng, vui lòng chờ hoàn tất.')
    if len(req.script.strip()) < 15:
        raise HTTPException(400, 'Kịch bản quá ngắn, hãy nhập hoặc nạp kịch bản mẫu.')
    threading.Thread(target=_run_job, args=(req,), daemon=True).start()
    return {'ok': True}


@app.get('/api/status')
def get_status():
    vids = []
    for d in sorted(OUT_ROOT.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)[:12]:
        if d.is_dir():
            for mp4 in d.glob('*.mp4'):
                if not mp4.name.endswith('.t.mp4'):
                    vids.append({'name': mp4.name, 'folder': d.name, 'path': f'{d.name}/{mp4.name}'})
    return {**STATE, 'history': vids}


@app.post('/api/open-folder')
def open_folder():
    target = STATE['last_dir'] if STATE['last_dir'] and os.path.exists(STATE['last_dir']) else str(OUT_ROOT)
    if sys.platform == 'win32':
        os.startfile(target)
    return {'ok': True}


@app.get('/logo.png')
def serve_logo():
    return FileResponse(str(ROOT / 'engine' / 'assets' / 'app_icon_180.png'))


@app.get('/huong-dan')
def serve_guide():
    p = ROOT / 'HUONG_DAN_SU_DUNG_MEDIATOP.md'
    txt = p.read_text(encoding='utf-8') if p.exists() else ''
    import html as _h
    body = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Cẩm nang sử dụng MediaTop</title>
    <link rel="icon" href="/logo.png">
    <style>body{{margin:0;padding:28px 18px;background:#0f172a;color:#e2e8f0;font-family:'Segoe UI',system-ui,sans-serif}}
    .wrap{{max-width:920px;margin:0 auto;background:#1e293b;border:1px solid #334155;border-radius:14px;padding:28px}}
    pre{{white-space:pre-wrap;word-break:break-word;font-family:'Segoe UI',Consolas,sans-serif;font-size:14.5px;line-height:1.65;margin:0}}</style>
    </head><body><div class="wrap"><pre>{_h.escape(txt)}</pre></div></body></html>"""
    return HTMLResponse(body)


@app.get('/media/{folder}/{filename}')
def serve_media(folder: str, filename: str):
    p = (OUT_ROOT / folder / filename).resolve()
    if not str(p).startswith(str(OUT_ROOT.resolve())) or not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p))


HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MediaTop — Xưởng Video</title>
<link rel="icon" href="/logo.png">
<style>
  :root{--bg:#0f172a;--card:#1e293b;--line:#334155;--pri:#3b82f6;--pri2:#2563eb;--txt:#f8fafc;--sub:#94a3b8;--ok:#22c55e}
  *{box-sizing:border-box} body{margin:0;font-family:'Segoe UI',system-ui,sans-serif;background:var(--bg);color:var(--txt)}
  header{padding:16px 24px;background:#0b1120;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
  header h1{margin:0;font-size:20px;display:flex;align-items:center;gap:10px}
  .badge{font-size:12px;background:#1d4ed8;padding:4px 10px;border-radius:99px;font-weight:600}
  main{max-width:1280px;margin:20px auto;padding:0 18px;display:grid;grid-template-columns:1.15fr 0.85fr;gap:20px}
  @media(max-width:920px){main{grid-template-columns:1fr}}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}
  .tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:14px}
  .tab{padding:10px 8px;border:1px solid var(--line);background:#0f172a;color:var(--txt);border-radius:10px;cursor:pointer;font-weight:600;text-align:center;transition:.15s}
  .tab.active{background:var(--pri);border-color:var(--pri)}
  textarea{width:100%;height:340px;background:#0b1120;color:#e2e8f0;border:1px solid var(--line);border-radius:10px;padding:12px;font-family:Consolas,monospace;font-size:14px;line-height:1.5;resize:vertical}
  .row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:12px 0}
  button{padding:10px 16px;border-radius:9px;border:1px solid var(--line);background:#0f172a;color:var(--txt);cursor:pointer;font-weight:600;font-size:14px}
  button:hover{border-color:#64748b}
  button.primary{background:var(--pri);border-color:var(--pri);font-size:15px;padding:12px 22px}
  button.primary:hover{background:var(--pri2)}
  button:disabled{opacity:.5;cursor:not-allowed}
  select,label{font-size:14px;color:var(--sub)}
  select{background:#0b1120;color:var(--txt);border:1px solid var(--line);padding:8px 10px;border-radius:8px}
  pre{background:#0b1120;border:1px solid var(--line);border-radius:10px;padding:12px;height:210px;overflow:auto;font-size:12.5px;margin:10px 0;color:#cbd5e1;white-space:pre-wrap}
  video{width:100%;max-height:460px;background:#000;border-radius:10px;margin-top:8px}
  .hist a{display:block;padding:8px 10px;border-radius:8px;color:#93c5fd;text-decoration:none;font-size:13.5px;border-bottom:1px solid #1e293b}
  .hist a:hover{background:#0f172a}
</style>
</head>
<body>
<header>
  <h1><img src="/logo.png" alt="MediaTop" style="width:34px;height:34px;border-radius:8px;vertical-align:middle"> MediaTop · Xưởng Video <span class="badge">Chạy trực tiếp trên máy · GPU GTX 1660 SUPER</span></h1>
  <div style="display:flex;gap:8px">
    <a href="/huong-dan" target="_blank" style="text-decoration:none"><button>📖 Cẩm nang & Mẫu ChatGPT</button></a>
    <button onclick="openFolder()">📂 Mở thư mục chứa video</button>
  </div>
</header>
<main>
  <section class="card">
    <div class="tabs">
      <div class="tab active" onclick="pickType('anime',this)">1. Anime 3D</div>
      <div class="tab" onclick="pickType('kich_tinh',this)">2. Kịch tính</div>
      <div class="tab" onclick="pickType('ke_chuyen',this)">3. Kể chuyện</div>
      <div class="tab" onclick="pickType('ve_tay',this)">4. Vẽ tay</div>
    </div>
    <div class="row" style="justify-content:space-between">
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button onclick="loadSample()">📄 Nạp kịch bản mẫu</button>
        <button onclick="copyPrompt()">📋 Chép câu lệnh cho ChatGPT/Claude</button>
      </div>
      <span id="toast" style="color:var(--ok);font-size:13px;font-weight:600"></span>
    </div>
    <textarea id="script" placeholder="Dán kịch bản chữ vào đây..."></textarea>
    <div class="row" style="justify-content:space-between;margin-top:14px">
      <div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">
        <label>Giọng đọc:
          <select id="tts">
            <option value="0">Giọng tiếng Việt thật (VieNeu-TTS)</option>
            <option value="1">Tiếng bíp (Dựng thử nhanh vài giây)</option>
          </select>
        </label>
        <label>Khung hình:
          <select id="khung">
            <option value="doc">Dọc 9:16 (TikTok / Reels / Shorts)</option>
            <option value="ngang">Ngang 16:9 (YouTube)</option>
          </select>
        </label>
      </div>
      <button id="btnRender" class="primary" onclick="startRender()">🎬 Bắt đầu dựng phim</button>
    </div>
  </section>

  <section class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:8px;flex-wrap:wrap">
      <h3 style="margin:0;font-size:16px">Tiến trình & Kết quả</h3>
      <div style="display:flex;align-items:center;gap:8px">
        <span id="logToast" style="color:var(--ok);font-size:13px;font-weight:600"></span>
        <button onclick="copyLogs()" style="padding:7px 12px;font-size:13px">📋 Copy toàn bộ</button>
      </div>
    </div>
    <pre id="logs">Sẵn sàng. Chọn kiểu phim, dán kịch bản rồi bấm "Bắt đầu dựng phim".</pre>
    <div id="playerWrap" style="display:none">
      <video id="player" controls></video>
      <div class="row">
        <a id="dlLink" download><button>⬇️ Tải video MP4</button></a>
        <button onclick="openFolder()">📂 Mở thư mục file</button>
      </div>
    </div>
    <h4 style="margin:16px 0 6px;font-size:14px;color:var(--sub)">Video đã dựng gần đây trên máy</h4>
    <div id="hist" class="hist" style="max-height:170px;overflow:auto"></div>
  </section>
</main>
<script>
let curType = 'anime', curPrompt = '', lastShownVideo = '';
async function pickType(t, el){
  curType = t;
  document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
  el.classList.add('active');
  await loadSample();
}
async function loadSample(){
  const r = await fetch('/api/sample/' + curType);
  const d = await r.json();
  document.getElementById('script').value = d.script || '';
  curPrompt = d.prompt || '';
}
async function copyPrompt(){
  if(!curPrompt) await loadSample();
  await navigator.clipboard.writeText(curPrompt + '\\n\\nMẪU THAM KHẢO:\\n' + document.getElementById('script').value);
  const el = document.getElementById('toast');
  el.textContent = '✓ Đã chép câu lệnh! Hãy dán vào ChatGPT/Gemini/Claude.';
  setTimeout(()=>el.textContent='', 3500);
}
async function startRender(){
  const script = document.getElementById('script').value;
  const fake_tts = document.getElementById('tts').value === '1';
  const khung = document.getElementById('khung').value;
  const r = await fetch('/api/render', {method:'POST', headers:{'content-type':'application/json'}, body:JSON.stringify({loai:curType, script, fake_tts, khung})});
  if(!r.ok){ const e = await r.json(); alert(e.detail || 'Lỗi'); return; }
  lastShownVideo = '';
  poll();
}
async function openFolder(){ await fetch('/api/open-folder', {method:'POST'}); }
async function copyLogs(){
  const txt = document.getElementById('logs').innerText || document.getElementById('logs').textContent || '';
  try {
    await navigator.clipboard.writeText(txt);
  } catch (e) {
    const ta = document.createElement('textarea');
    ta.value = txt;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
  }
  const el = document.getElementById('logToast');
  el.textContent = '✓ Đã copy!';
  setTimeout(()=>el.textContent='', 2500);
}
function playMedia(path, cover){
  const wrap = document.getElementById('playerWrap'), v = document.getElementById('player'), dl = document.getElementById('dlLink');
  wrap.style.display = 'block';
  if(cover) v.poster = '/media/' + cover; else v.removeAttribute('poster');
  v.src = '/media/' + path;
  dl.href = '/media/' + path;
}
async function poll(){
  try{
    const r = await fetch('/api/status');
    const d = await r.json();
    document.getElementById('btnRender').disabled = d.running;
    document.getElementById('btnRender').textContent = d.running ? '⏳ Đang dựng phim...' : '🎬 Bắt đầu dựng phim';
    if(d.logs && d.logs.length){
      const pre = document.getElementById('logs');
      pre.textContent = d.logs.join('\\n');
      pre.scrollTop = pre.scrollHeight;
    }
    if(d.last_video && d.last_video !== lastShownVideo){
      lastShownVideo = d.last_video;
      playMedia(d.last_video, d.last_cover || '');
    }
    const h = document.getElementById('hist');
    h.innerHTML = (d.history||[]).map(x=>`<a href="#" onclick="playMedia('${x.path}');return false">🎞️ ${x.name} <span style="color:#64748b">(${x.folder})</span></a>`).join('') || '<span style="color:#64748b;font-size:13px">Chưa có video nào.</span>';
  }catch(e){}
}
loadSample();
poll();
setInterval(poll, 1800);
</script>
</body>
</html>"""


@app.get('/', response_class=HTMLResponse)
def index():
    return HTML


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8765'))
    if os.environ.get('NO_BROWSER') != '1':
        threading.Timer(1.2, lambda: webbrowser.open(f'http://127.0.0.1:{port}')).start()
    print(f'==========================================================')
    print(f'  XUONG VIDEO DANG CHAY TAI: http://127.0.0.1:{port}')
    print(f'  (Giu cua so nay mo khi dang dung, tat cua so de dung)')
    print(f'==========================================================')
    uvicorn.run(app, host='127.0.0.1', port=port, log_level='warning')
