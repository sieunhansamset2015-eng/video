# -*- coding: utf-8 -*-
"""Giao diện Web Studio chạy trực tiếp trên máy tính cho MediaTop (http://127.0.0.1:8765)."""
import datetime, html as _html, json, os, subprocess, sys, threading, webbrowser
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

app = FastAPI(title='MediaTop — Xưởng Video Local')

STATE = {
    'running': False,
    'logs': [],
    'last_dir': '',
    'last_video': '',
    'last_cover': '',
    'error': '',
}

ENGINES = {
    'anime': 'anime/lam_phim.py',
    'kich_tinh': 'tong_tai/lam_phim.py',
    'ke_chuyen': 'ke_chuyen/dung_phim.py',
    've_tay': 'engine/lam_video.py',
}

MAU_DOI_LOCAL = """TÊN: Cùng 200 triệu mở quán, sao kết quả trái ngược?
NHẠC: nhẹ
KIỂU: song song
TRÁI: Nam | Xây thương hiệu | Xanh
PHẢI: Tuấn | Đua giảm giá | Cam

THỜI GIAN: Tháng khai trương
CẢNH TRÁI: Cửa hàng tiện lợi
CẢNH PHẢI: Cửa hàng tiện lợi
TÀI CHÍNH TRÁI:
Tiết kiệm = 200000000
Nợ = 0
Học tập = 10
TÀI CHÍNH PHẢI:
Tiết kiệm = 200000000
Nợ = 0
[Nam: làm việc]
[Tuấn: cười]
Tuấn (cười): Tao treo biển giảm nửa giá kéo khách kín quán luôn!
Nam (cười): Tao giữ giá chuẩn, dành ngân sách làm video và chăm khách cũ.

THỜI GIAN: Sau 3 tháng
CẢNH TRÁI: Văn phòng
CẢNH PHẢI: Cửa hàng tiện lợi
[Nam: làm việc]
[Tuấn: lau mồ hôi]
CHI PHÍ PHẢI: Bù lỗ khuyến mãi | 140000000
TIỀN TRÁI: +35000000
HỌC TRÁI: 60%
KỂ: Hết đợt giảm giá, khách săn khuyến mãi bỏ đi hết, vốn của Tuấn vơi quá nửa.
CHI PHÍ TRÁI: Đầu tư kênh video | 25000000
KỂ: Kênh video của tôi bắt đầu có tệp khách quen đặt lại đều đặn.

THỜI GIAN: Sau 1 năm
CẢNH TRÁI: Văn phòng
CẢNH PHẢI: Quán trà đá
HỌC TRÁI: 100%
TIỀN TRÁI: +180000000
CHI PHÍ PHẢI: Trả mặt bằng | 50000000
KỂ: Sau một năm, thương hiệu của tôi mở thêm cơ sở hai.
PHÓNG TO: PHẢI
Tuấn (buồn): Càng giảm giá càng kiệt vốn mày ạ.
PHÓNG TO: TRÁI
Nam (cười): Sang đây làm chung với tao, mình xây lại bài bản từ đầu!
PHÓNG TO: CẢ HAI
SO KẾT: Sau 1 năm · Giả định
KỂ: Cạnh tranh bằng giá thì mệt mỏi, cạnh tranh bằng giá trị mới đi đường dài.
KẾT: Giảm giá chỉ được lúc đầu, | thương hiệu mới giữ khách lâu. | Bạn chọn hướng đi nào?
NGUỒN: Tình huống và số liệu giả định minh họa kinh doanh, đơn vị VND."""

MAU_SK_LOCAL = """TÊN: Làm theo hứng hay có chiến lược
KIỂU: sân khấu
NHẠC: nhẹ

CẢNH: sân khấu | Nam, Hùng
NHÃN: Nam = CHIẾN LƯỢC | Hùng = CẢM TÍNH
[Nam: đứng]
[Hùng: cười]
KỂ: Hai người cùng bắt đầu xây kênh bán hàng cho doanh nghiệp.
Hùng (cười): Hôm nào rảnh có hứng, tao quay một lèo năm video!
Nam: Tao lên lịch đều đặn mỗi ngày một video đúng chân dung khách hàng.

CẢNH: sân khấu | Nam, Hùng
BẬC THANG: Hành trình xây kênh ra đơn
LEO: Nam = 4 | Hùng = 2
+ Định vị tệp khách
KỂ: Tuần đầu, cả hai đều hào hứng đăng những video đầu tiên.
+ Duy trì lịch đăng
KỂ: Tháng thứ hai bận việc, Hùng bỏ bẵng kênh cả chục ngày.
+ Tối ưu chuyển đổi
KỂ: Tháng thứ ba, Nam đọc số liệu và điều chỉnh kịch bản sát nhu cầu khách.
+ Đơn hàng tự nhiên
KỂ: Tháng thứ sáu, kênh của Nam mang khách về đều đặn mỗi ngày.

CẢNH: sân khấu | Nam, Hùng
[Nam: cười]
[Hùng: buồn]
Hùng (buồn): Tao cứ chờ có trend mới làm, nên kênh mãi chẳng ai nhớ.
Nam (cười): Marketing là đường dài, cứ đi đều từng bậc một thôi.

KẾT: Hứng nhất thời dễ tắt, | chiến lược đều mới thắng. | Kênh của bạn đang ở bậc mấy?
CHỮ BÌA: Làm theo hứng | hay có chiến lược?"""

SUBMODES = {
    'anime': [
        {'id': 'duhoc', 'label': 'Tình huống nhiều vai', 'file': 'anime/mau/nhieu_vai.txt'},
        {'id': 'ke', 'label': 'Một người kể', 'file': 'anime/mau/mot_nguoi_ke.txt'},
        {'id': 'cotich', 'label': 'Truyện cổ tích', 'file': 'anime/mau/co_tich.txt'},
    ],
    'kich_tinh': [
        {'id': 'nhieu_vai', 'label': 'Drama nhiều vai / Tổng tài', 'file': 'tong_tai/phim/trong_sinh_thu.txt'},
        {'id': 'mot_nguoi', 'label': 'Kể chuyện một người', 'file': 'tong_tai/phim/du_hoc_mot_nguoi_ke.txt'},
    ],
    'ke_chuyen': [
        {'id': 'duhoc', 'label': 'Kinh doanh & Marketing', 'file': 'ke_chuyen/MAU_HU_RUOC.txt'},
        {'id': 'phim', 'label': 'Phim nền tranh', 'file': 'ke_chuyen/MAU_PHIM.txt'},
        {'id': 'doi', 'label': 'Hai cuộc đời song song', 'inline': MAU_DOI_LOCAL},
        {'id': 'sankhau', 'label': 'Sân khấu ẩn dụ', 'inline': MAU_SK_LOCAL},
    ],
    've_tay': [
        {'id': 'kienthuc', 'label': 'Kiến thức Marketing & Kinh doanh', 'file': 'KICH_BAN_MAU.txt'},
        {'id': 'dichvu', 'label': 'Giới thiệu Dịch vụ / Thương hiệu', 'file': 'KICH_BAN_TRUONG_MAU.txt'},
    ],
}

PROMPTS = {
    'anime': '''Bạn là biên kịch video ngắn cho kênh MediaTop (Marketing, kinh doanh, công sở & đời sống). Hãy viết một kịch bản phim hoạt hình Anime 3D tiếng Việt (khoảng 45-60 giây) theo ĐÚNG định dạng mẫu kèm theo bên dưới để phần mềm tự động dựng phim.
Quy tắc: Cảm xúc trong ngoặc chỉ dùng (bình thường, cười, mừng rỡ, buồn, khóc, giận, ngạc nhiên, lạnh, vênh). Mỗi câu ngắn gọn dưới 18 chữ, số viết bằng chữ.
Chủ đề tôi muốn viết là: [ĐIỀN CHỦ ĐỀ CỦA BẠN VÀO ĐÂY]''',
    'kich_tinh': '''Bạn là biên kịch phim ngắn cho kênh MediaTop. Hãy viết kịch bản phim ngắn nhịp nhanh, có cú lật bất ngờ ở gần cuối (khoảng 45-60 giây) theo ĐÚNG cấu trúc từ khóa của kịch bản mẫu bên dưới (giữ đúng các lệnh TÊN:, NHẠC:, VAI:, CẢNH:, KỂ:, KẾT:).
Chủ đề / Cốt truyện tôi muốn viết là: [ĐIỀN CHỦ ĐỀ TÌNH HUỐNG / CÔNG SỞ / THƯƠNG TRƯỜNG / TỔNG TÀI CỦA BẠN]''',
    'ke_chuyen': '''Bạn là biên kịch phim hoạt hình người que của MediaTop (Marketing đa nền tảng & câu chuyện kinh doanh thực chiến). Hãy viết kịch bản khoảng 60-90 giây theo công thức 30% mở đầu chạm nỗi đau/hài hước + 30% kiến thức/bảng biểu trực quan + 40% bài học chuyển đổi thực tế, tuân thủ ĐÚNG định dạng mẫu bên dưới.
Chủ đề tôi muốn viết là: [ĐIỀN CHỦ ĐỀ MARKETING / KINH DOANH CỦA BẠN]''',
    've_tay': '''Bạn là biên tập viên kịch bản video vẽ tay bảng trắng (khung dọc 9:16 TikTok/Reels/Shorts) của MediaTop. Hãy viết kịch bản khoảng 45-60 giây (7 đến 9 Ô, mỗi Ô cách nhau 1 dòng trống, dòng trên dạng "Chữ to tối đa 18 ký tự | chữ nhỏ", dòng dưới là lời đọc viết số bằng chữ, Ô cuối có @logo) theo ĐÚNG định dạng mẫu bên dưới.
Chủ đề tôi muốn viết là: [ĐIỀN CHỦ ĐỀ MARKETING / DỊCH VỤ / KIẾN THỨC CỦA BẠN]''',
}


class RenderReq(BaseModel):
    loai: str = 'anime'
    che: str = ''
    script: str
    fake_tts: bool = False
    khung: str = 'doc'
    voice: str = 'auto:nam'
    nhac: str = ''
    nhac_vol: int = 50
    kenh: str = 'MediaTop'
    phone: str = ''


def _run_job(req: RenderReq):
    STATE['running'] = True
    STATE['logs'] = []
    STATE['error'] = ''
    STATE['last_video'] = ''
    STATE['last_cover'] = ''
    try:
        if req.loai not in ENGINES:
            raise RuntimeError('Loại video không hợp lệ.')
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        out_dir = OUT_ROOT / f'{req.loai}_{stamp}'
        out_dir.mkdir(parents=True, exist_ok=True)
        STATE['last_dir'] = str(out_dir)

        giong_ke = '' if req.voice.startswith('auto:') else req.voice
        job = {
            'id': stamp,
            'script': req.script,
            'che': req.che,
            'voice': req.voice or 'auto:nam',
            'giong_ke': giong_ke,
            'khung': req.khung,
            'nhac': req.nhac,
            'nhac_vol': max(0, min(100, int(req.nhac_vol))),
            'kenh': (req.kenh or 'MediaTop').strip()[:60],
            'phone': (req.phone or '').strip()[:60],
            'cta': True,
        }
        job_file = out_dir / 'job.json'
        job_file.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding='utf-8')

        env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
        if req.fake_tts:
            env['FAKE_TTS'] = '1'
        else:
            env.pop('FAKE_TTS', None)

        py_script = str(ROOT / ENGINES[req.loai])
        STATE['logs'].append(f'>>> Bắt đầu dựng ({req.loai}{" · " + req.che if req.che else ""}) -> {out_dir.name}')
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
def get_sample(loai: str, che: str = ''):
    if loai not in SUBMODES:
        raise HTTPException(404)
    modes = SUBMODES[loai]
    chosen = next((m for m in modes if m['id'] == che), modes[0])
    if 'inline' in chosen:
        txt = chosen['inline']
    else:
        p = ROOT / chosen['file']
        txt = p.read_text(encoding='utf-8') if p.exists() else ''
    return {
        'script': txt,
        'prompt': PROMPTS.get(loai, ''),
        'che': chosen['id'],
        'modes': [{'id': m['id'], 'label': m['label']} for m in modes],
    }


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
    for d in sorted(OUT_ROOT.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)[:15]:
        if d.is_dir():
            jpgs = sorted(list(d.glob('*.jpg')), key=lambda p: p.stat().st_mtime, reverse=True)
            cover = f'{d.name}/{jpgs[0].name}' if jpgs else ''
            for mp4 in d.glob('*.mp4'):
                if not mp4.name.endswith('.t.mp4'):
                    vids.append({'name': mp4.name, 'folder': d.name, 'path': f'{d.name}/{mp4.name}', 'cover': cover})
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


@app.get('/font/montserrat.ttf')
def serve_font():
    return FileResponse(str(ROOT / 'engine' / 'assets' / 'fonts' / 'Montserrat.ttf'))


@app.get('/huong-dan')
def serve_guide():
    p = ROOT / 'HUONG_DAN_SU_DUNG_MEDIATOP.md'
    txt = p.read_text(encoding='utf-8') if p.exists() else ''
    body = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Cẩm nang sử dụng MediaTop</title>
    <link rel="icon" href="/logo.png">
    <style>
    @font-face{{font-family:'MTDisplay';src:url('/font/montserrat.ttf') format('truetype');font-weight:600 800}}
    body{{margin:0;background:#F4F5FB;color:#191534;font-family:'Segoe UI',system-ui,sans-serif}}
    .ribbon{{height:4px;background:linear-gradient(90deg,#FFB800 0%,#F24416 48%,#4F1CE8 100%)}}
    header{{background:#FFFFFF;border-bottom:1px solid #E1E4F2;padding:16px 28px;display:flex;align-items:center;gap:12px}}
    header h1{{margin:0;font-family:'MTDisplay','Segoe UI',sans-serif;font-size:19px;color:#191534}}
    .wrap{{max-width:940px;margin:24px auto 40px;background:#FFFFFF;border:1px solid #E1E4F2;border-radius:16px;padding:30px 34px;box-shadow:0 8px 28px rgba(32,20,90,.05)}}
    pre{{white-space:pre-wrap;word-break:break-word;font-family:'Segoe UI',Consolas,sans-serif;font-size:15px;line-height:1.7;margin:0;color:#242042}}
    </style>
    </head><body><div class="ribbon"></div>
    <header><img src="/logo.png" alt="MediaTop" style="width:36px;height:36px;border-radius:9px"><h1>MediaTop — Cẩm nang vận hành & Mẫu câu lệnh AI</h1></header>
    <div class="wrap"><pre>{_html.escape(txt)}</pre></div></body></html>"""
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
  @font-face{font-family:'MTDisplay';src:url('/font/montserrat.ttf') format('truetype');font-weight:600 800}
  :root{
    --canvas:#F4F5FB;
    --surface:#FFFFFF;
    --sheet:#FAFBFD;
    --line:#E1E4F2;
    --line-strong:#C8CEE8;
    --ink:#191534;
    --muted:#5E5A7D;
    --violet:#4F1CE8;
    --violet-hover:#3F13C7;
    --violet-soft:#EFEBFD;
    --flame:#F24416;
    --flame-hover:#D9380E;
    --gold:#FFB800;
    --ok:#0E8A4A;
    --ok-bg:#E8F8EF;
  }
  *{box-sizing:border-box}
  body{margin:0;font-family:'Segoe UI',system-ui,-apple-system,sans-serif;background:var(--canvas);color:var(--ink);line-height:1.5}
  .brand-ribbon{height:4px;background:linear-gradient(90deg,var(--gold) 0%,var(--flame) 46%,var(--violet) 100%)}
  header{padding:14px 28px;background:var(--surface);border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px}
  .brand{display:flex;align-items:center;gap:13px}
  .brand img{width:42px;height:42px;border-radius:11px;box-shadow:0 4px 12px rgba(79,28,232,.14)}
  .brand-title{font-family:'MTDisplay','Segoe UI',sans-serif;font-size:20px;font-weight:800;letter-spacing:-.01em;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
  .brand-word-m{color:var(--violet)}
  .brand-word-t{color:var(--flame)}
  .brand-sub{font-size:12.5px;color:var(--muted);font-weight:500;margin-top:1px}
  .gpu-pill{font-family:'Segoe UI',sans-serif;font-size:12px;font-weight:700;background:var(--violet-soft);color:var(--violet);padding:4px 11px;border-radius:99px;border:1px solid rgba(79,28,232,.16)}
  .top-actions{display:flex;gap:9px;flex-wrap:wrap}

  main{max-width:1360px;margin:16px auto 28px;padding:0 22px;display:grid;grid-template-columns:1.22fr 0.88fr;gap:20px;align-items:start}
  @media(max-width:980px){main{grid-template-columns:1fr}}

  .panel{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:18px 20px;box-shadow:0 10px 30px rgba(25,21,52,.04)}
  .tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:12px}
  @media(max-width:640px){.tabs{grid-template-columns:repeat(2,1fr)}}
  button.tab{padding:10px 11px;border:1.5px solid var(--line);background:var(--sheet);color:var(--ink);border-radius:13px;cursor:pointer;text-align:left;transition:border-color .15s,background .15s,box-shadow .15s}
  button.tab:hover:not(.active){border-color:var(--violet);color:var(--ink);background:#FFFFFF}
  button.tab strong{display:block;font-family:'MTDisplay','Segoe UI',sans-serif;font-size:14.5px;font-weight:700}
  button.tab small{display:block;font-size:12px;color:var(--muted);margin-top:2px;font-weight:500}
  button.tab.active,button.tab.active:hover{background:linear-gradient(135deg,var(--violet) 0%,#6628F5 100%);border-color:var(--violet);color:#FFFFFF;box-shadow:0 6px 16px rgba(79,28,232,.24)}
  button.tab.active small,button.tab.active:hover small{color:rgba(255,255,255,.88)}

  .submodes{display:flex;gap:7px;flex-wrap:wrap;align-items:center;padding:8px 12px;background:var(--sheet);border:1px solid var(--line);border-radius:12px;margin-bottom:10px}
  .submodes-label{font-size:12.5px;font-weight:700;color:var(--muted);margin-right:4px}
  button.chip{padding:5px 13px;border-radius:99px;border:1px solid var(--line-strong);background:var(--surface);color:var(--ink);font-size:13px;font-weight:600;cursor:pointer}
  button.chip:hover:not(.on){border-color:var(--violet);color:var(--violet);background:#FFFFFF}
  button.chip.on,button.chip.on:hover{background:var(--violet-soft);border-color:var(--violet);color:var(--violet);font-weight:700}

  .toolbar{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:9px}
  .toolbar-left{display:flex;gap:8px;flex-wrap:wrap}
  .toast{font-size:13px;font-weight:700;color:var(--ok);background:var(--ok-bg);padding:4px 10px;border-radius:8px;display:none}
  .toast.show{display:inline-block}

  textarea{width:100%;height:265px;background:var(--sheet);color:var(--ink);border:1.5px solid var(--line);border-radius:13px;padding:12px 14px;font-family:'Cascadia Code',Consolas,monospace;font-size:13.8px;line-height:1.58;resize:vertical}
  textarea:focus,select:focus,input[type=text]:focus{outline:none;border-color:var(--violet);box-shadow:0 0 0 3px rgba(79,28,232,.12);background:var(--surface)}

  .controls-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:12px;padding:12px 13px;background:var(--sheet);border:1px solid var(--line);border-radius:13px}
  @media(max-width:680px){.controls-grid{grid-template-columns:1fr}}
  .field label{display:block;font-size:12.5px;font-weight:700;color:var(--muted);margin-bottom:5px}
  select,input[type=text]{width:100%;background:var(--surface);color:var(--ink);border:1px solid var(--line-strong);padding:8px 10px;border-radius:9px;font-size:13.5px;font-family:inherit;font-weight:500}
  .vol-wrap{display:flex;align-items:center;gap:8px}
  .vol-wrap input[type=range]{flex:1;accent-color:var(--violet)}
  .vol-val{font-size:12.5px;font-weight:700;color:var(--violet);min-width:36px;text-align:right}

  .submit-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:14px}
  .hint-line{font-size:12.5px;color:var(--muted)}

  button{padding:9px 15px;border-radius:10px;border:1px solid var(--line-strong);background:var(--surface);color:var(--ink);cursor:pointer;font-weight:600;font-size:13.5px;font-family:inherit;transition:background .15s,border-color .15s}
  button:hover:not(:disabled){border-color:var(--violet);color:var(--violet);background:#FDFDFF}
  button.btn-violet{background:var(--violet-soft);border-color:rgba(79,28,232,.25);color:var(--violet);font-weight:700}
  button.btn-violet:hover:not(:disabled){background:var(--violet);color:#FFFFFF}
  button.cta-render{background:linear-gradient(135deg,var(--flame) 0%,#E02424 100%);border:0;color:#FFFFFF;font-family:'MTDisplay','Segoe UI',sans-serif;font-size:15px;font-weight:700;padding:13px 26px;border-radius:12px;box-shadow:0 8px 20px rgba(242,68,22,.28)}
  button.cta-render:hover:not(:disabled){background:linear-gradient(135deg,var(--flame-hover) 0%,#C81E1E 100%);color:#FFFFFF}
  button:disabled{opacity:.55;cursor:not-allowed;box-shadow:none}

  .panel-head{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap}
  .panel-head h3{margin:0;font-family:'MTDisplay','Segoe UI',sans-serif;font-size:16px;font-weight:700;color:var(--ink)}
  pre#logs{background:var(--sheet);border:1px solid var(--line);border-radius:12px;padding:13px 14px;height:215px;overflow:auto;font-family:'Cascadia Code',Consolas,monospace;font-size:12.5px;line-height:1.55;margin:0 0 12px;color:#262147;white-space:pre-wrap}

  .player-box{background:var(--sheet);border:1px solid var(--line);border-radius:14px;padding:12px;margin-bottom:14px}
  video{width:100%;max-height:450px;background:#121024;border-radius:10px;display:block}
  .dl-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
  .dl-row a{text-decoration:none}

  .hist-title{margin:14px 0 8px;font-size:13px;font-weight:700;color:var(--muted)}
  .hist{max-height:195px;overflow:auto;border:1px solid var(--line);border-radius:12px;background:var(--sheet)}
  .hist a{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:9px 13px;color:var(--ink);text-decoration:none;font-size:13.5px;font-weight:600;border-bottom:1px solid var(--line)}
  .hist a:last-child{border-bottom:0}
  .hist a:hover{background:var(--violet-soft);color:var(--violet)}
  .hist a span.meta{font-size:12px;font-weight:500;color:var(--muted)}
</style>
</head>
<body>
<div class="brand-ribbon"></div>
<header>
  <div class="brand">
    <img src="/logo.png" alt="MediaTop">
    <div>
      <div class="brand-title">
        <span><span class="brand-word-m">Media</span><span class="brand-word-t">Top</span> Studio</span>
        <span class="gpu-pill">Máy cá nhân · GTX 1660 SUPER</span>
      </div>
      <div class="brand-sub">Marketing For A Bigger Tomorrow · Hệ thống dựng video tự động trên máy</div>
    </div>
  </div>
  <div class="top-actions">
    <a href="/huong-dan" target="_blank" style="text-decoration:none"><button class="btn-violet">📖 Cẩm nang & Mẫu ChatGPT</button></a>
    <button onclick="openFolder()">📂 Mở thư mục chứa video</button>
  </div>
</header>

<main>
  <section class="panel">
    <div class="tabs">
      <button type="button" class="tab active" onclick="pickType('anime',this)">
        <strong>1. Anime 3D</strong>
        <small>Hoạt hình 3D & kể chuyện</small>
      </button>
      <button type="button" class="tab" onclick="pickType('kich_tinh',this)">
        <strong>2. Kịch tính</strong>
        <small>Tình huống & tổng tài</small>
      </button>
      <button type="button" class="tab" onclick="pickType('ke_chuyen',this)">
        <strong>3. Kể chuyện</strong>
        <small>Người que kinh doanh</small>
      </button>
      <button type="button" class="tab" onclick="pickType('ve_tay',this)">
        <strong>4. Vẽ tay</strong>
        <small>Bảng trắng Marketing</small>
      </button>
    </div>

    <div class="submodes" id="submodesWrap">
      <span class="submodes-label">Chế độ kịch bản:</span>
      <div id="submodes" style="display:flex;gap:6px;flex-wrap:wrap"></div>
    </div>

    <div class="toolbar">
      <div class="toolbar-left">
        <button type="button" onclick="loadSample(curChe)">📄 Nạp kịch bản mẫu</button>
        <button type="button" class="btn-violet" onclick="copyPrompt()">📋 Chép câu lệnh cho ChatGPT / Claude</button>
      </div>
      <span id="toast" class="toast"></span>
    </div>

    <textarea id="script" spellcheck="false" placeholder="Dán kịch bản tiếng Việt vào đây..."></textarea>

    <div class="controls-grid">
      <div class="field">
        <label for="tts">Chế độ lồng tiếng</label>
        <select id="tts">
          <option value="0">Giọng tiếng Việt thật (VieNeu)</option>
          <option value="1">Tiếng bíp (Dựng thử nhanh vài giây)</option>
        </select>
      </div>
      <div class="field">
        <label for="voice">Giọng đọc chính / Người kể</label>
        <select id="voice">
          <option value="auto:nam">Tự động · Giọng Nam miền Bắc</option>
          <option value="auto:nu">Tự động · Giọng Nữ miền Bắc</option>
          <option value="Hải Đăng">Hải Đăng (Nam)</option>
          <option value="Quốc Tuấn">Quốc Tuấn (Nam)</option>
          <option value="Minh Đức">Minh Đức (Nam)</option>
          <option value="Thiện Minh">Thiện Minh (Nam)</option>
          <option value="Thanh Bình">Thanh Bình (Nam)</option>
          <option value="Phạm Tuyên">Phạm Tuyên (Nam)</option>
          <option value="Thiền Tâm Đức">Thiền Tâm Đức (Nam ấm)</option>
          <option value="Trúc Ly">Trúc Ly (Nữ)</option>
          <option value="Ngọc Huyền">Ngọc Huyền (Nữ)</option>
          <option value="Ngọc Linh">Ngọc Linh (Nữ)</option>
          <option value="Mai Anh">Mai Anh (Nữ)</option>
          <option value="Quỳnh Anh">Quỳnh Anh (Nữ)</option>
          <option value="Đoan Trang">Đoan Trang (Nữ)</option>
        </select>
      </div>
      <div class="field">
        <label for="khung">Khung hình xuất bản</label>
        <select id="khung">
          <option value="doc">Dọc 9:16 (TikTok / Reels / Shorts)</option>
          <option value="ngang">Ngang 16:9 (YouTube)</option>
          <option value="ca_hai">Xuất cả Dọc + Ngang</option>
        </select>
      </div>
      <div class="field">
        <label for="nhac">Nhạc nền</label>
        <select id="nhac">
          <option value="">Theo kịch bản (Mặc định)</option>
          <option value="nhe_nhang">Nhẹ nhàng, sâu lắng</option>
          <option value="tuoi_sang">Tươi sáng, năng lượng</option>
          <option value="tram_lang">Trầm lắng, kịch tính</option>
          <option value="tat">Không dùng nhạc nền</option>
        </select>
      </div>
      <div class="field">
        <label for="nhacVol">Âm lượng nhạc nền</label>
        <div class="vol-wrap">
          <input type="range" id="nhacVol" min="0" max="100" step="5" value="50" oninput="document.getElementById('volVal').textContent=this.value+'%'">
          <span id="volVal" class="vol-val">50%</span>
        </div>
      </div>
      <div class="field">
        <label for="kenh" id="kenhLabel">Tên kênh / Hotline cuối video</label>
        <input type="text" id="kenh" value="MediaTop" placeholder="VD: MediaTop hoặc Zalo 09xx...">
      </div>
    </div>

    <div class="submit-bar">
      <span class="hint-line">Video và ảnh bìa lưu trực tiếp vào thư mục <b>video_xuat</b> trên máy tính của bạn.</span>
      <button type="button" id="btnRender" class="cta-render" onclick="startRender()">🎬 Bắt đầu dựng phim</button>
    </div>
  </section>

  <section class="panel">
    <div class="panel-head">
      <h3>Tiến trình & Kết quả</h3>
      <div style="display:flex;align-items:center;gap:8px">
        <span id="logToast" class="toast"></span>
        <button type="button" onclick="copyLogs()" style="padding:7px 12px;font-size:13px">📋 Copy toàn bộ</button>
      </div>
    </div>
    <pre id="logs">Sẵn sàng. Chọn thể loại phim, kiểm tra kịch bản rồi bấm "Bắt đầu dựng phim".</pre>

    <div id="playerWrap" class="player-box" style="display:none">
      <video id="player" controls playsinline></video>
      <div class="dl-row">
        <a id="dlLink" download><button type="button" class="btn-violet">⬇️ Tải video MP4</button></a>
        <a id="coverLink" download style="display:none"><button type="button">🖼️ Tải ảnh bìa JPG</button></a>
        <button type="button" onclick="openFolder()">📂 Mở thư mục file</button>
      </div>
    </div>

    <div class="hist-title">Video đã dựng gần đây trên máy</div>
    <div id="hist" class="hist"></div>
  </section>
</main>

<script>
let curType = 'anime', curChe = '', curPrompt = '', lastShownVideo = '';

function showToast(id, msg, ms){
  const el = document.getElementById(id);
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(()=>el.classList.remove('show'), ms || 3000);
}

async function pickType(t, el){
  curType = t;
  curChe = '';
  document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
  el.classList.add('active');
  document.getElementById('kenhLabel').textContent = t === 've_tay' ? 'Hotline / Zalo cuối video (tùy chọn)' : 'Tên kênh hiển thị trên phim';
  const kInp = document.getElementById('kenh');
  if(t === 've_tay' && kInp.value === 'MediaTop') kInp.value = '';
  else if(t !== 've_tay' && !kInp.value.trim()) kInp.value = 'MediaTop';
  await loadSample('');
}

function renderSubmodes(modes, activeId){
  const box = document.getElementById('submodes');
  box.innerHTML = (modes || []).map(m =>
    `<button type="button" class="chip ${m.id === activeId ? 'on' : ''}" onclick="loadSample('${m.id}')">${m.label}</button>`
  ).join('');
}

async function loadSample(che){
  const q = che ? ('?che=' + encodeURIComponent(che)) : '';
  const r = await fetch('/api/sample/' + curType + q);
  const d = await r.json();
  curChe = d.che || '';
  document.getElementById('script').value = d.script || '';
  curPrompt = d.prompt || '';
  renderSubmodes(d.modes || [], curChe);
}

async function copyPrompt(){
  if(!curPrompt) await loadSample(curChe);
  const full = curPrompt + '\\n\\nKỊCH BẢN MẪU ĐỂ HỌC ĐÚNG ĐỊNH DẠNG (chỉ học cấu trúc từ khóa, không chép lại nội dung mẫu):\\n```\\n' + document.getElementById('script').value.trim() + '\\n```';
  await navigator.clipboard.writeText(full);
  showToast('toast', '✓ Đã chép câu lệnh kèm mẫu định dạng!', 3500);
}

async function startRender(){
  const script = document.getElementById('script').value;
  const fake_tts = document.getElementById('tts').value === '1';
  const khung = document.getElementById('khung').value;
  const voice = document.getElementById('voice').value;
  const nhac = document.getElementById('nhac').value;
  const nhac_vol = parseInt(document.getElementById('nhacVol').value || '50', 10);
  const kv = document.getElementById('kenh').value.trim();
  const payload = {
    loai: curType,
    che: curChe,
    script,
    fake_tts,
    khung,
    voice,
    nhac,
    nhac_vol,
    kenh: curType === 've_tay' ? 'MediaTop' : (kv || 'MediaTop'),
    phone: curType === 've_tay' ? kv : '',
  };
  const r = await fetch('/api/render', {method:'POST', headers:{'content-type':'application/json'}, body:JSON.stringify(payload)});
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
  showToast('logToast', '✓ Đã copy tiến trình!', 2500);
}

function playMedia(path, cover){
  const wrap = document.getElementById('playerWrap'), v = document.getElementById('player'), dl = document.getElementById('dlLink'), cl = document.getElementById('coverLink');
  wrap.style.display = 'block';
  if(cover){
    v.poster = '/media/' + cover;
    cl.href = '/media/' + cover;
    cl.style.display = 'inline-block';
  } else {
    v.removeAttribute('poster');
    cl.style.display = 'none';
  }
  v.src = '/media/' + path;
  dl.href = '/media/' + path;
}

async function poll(){
  try{
    const r = await fetch('/api/status');
    const d = await r.json();
    const btn = document.getElementById('btnRender');
    btn.disabled = d.running;
    btn.textContent = d.running ? '⏳ Đang dựng phim...' : '🎬 Bắt đầu dựng phim';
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
    h.innerHTML = (d.history||[]).map(x =>
      `<a href="#" onclick="playMedia('${x.path}','${x.cover||''}');return false"><span>🎞️ ${x.name}</span><span class="meta">${x.folder}</span></a>`
    ).join('') || '<div style="padding:14px;color:var(--muted);font-size:13px">Chưa có video nào trong thư mục video_xuat.</div>';
  }catch(e){}
}
loadSample('');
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
    print(f'  MEDIATOP STUDIO DANG CHAY TAI: http://127.0.0.1:{port}')
    print(f'  (Giu cua so nay mo khi dang dung, tat cua so de dung)')
    print(f'==========================================================')
    uvicorn.run(app, host='127.0.0.1', port=port, log_level='warning')
