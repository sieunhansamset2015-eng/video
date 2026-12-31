# -*- coding: utf-8 -*-
"""Máy chủ Local MediaTop đầy đủ 5 phân hệ như bản Web Online (chạy trực tiếp trên máy tính + GPU GTX 1660 SUPER).
Địa chỉ: http://127.0.0.1:8765
- /               : Vẽ tay bảng trắng (đầy đủ kho ảnh, sửa từng ô, bài đăng, từ điển phát âm, giọng đọc)
- /anime          : Phim Anime 3D (xem thử cảnh 3D, kho nhân vật/bối cảnh, dựng phim)
- /kich-tinh      : Phim Kịch tính / Tổng tài (xem trước trực tiếp trên Canvas, sửa từng cảnh)
- /ke-chuyen      : Phim Kể chuyện người que (5 chế độ, xem trước Canvas, thiết kế bìa, gói bài đăng .zip)
- /ke-chuyen/mot-nguoi : Kể chuyện một người
- /phim-hay       : Phim Hay hoạt hình 2D (25 bối cảnh, chọn nhân vật, thêm nhân vật mới, dựng trực tiếp từ ph/phim3)
- /ban-dung-nhanh : Bàn dựng nhanh gộp 5 thể loại trong 1 màn hình
"""
import base64, datetime, html as _html, json, os, queue, random, re, shutil, subprocess, sys, threading, time, unicodedata, webbrowser
from pathlib import Path
from typing import Optional
import cv2
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
import uvicorn

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

ROOT = Path(__file__).resolve().parent
WEB_SRC = ROOT / 'web' / 'src'
OUT_ROOT = ROOT / 'video_xuat'
OUT_ROOT.mkdir(exist_ok=True)
PH_ROOT = ROOT / 'ph' / 'phim3'
PH_DATA = ROOT / 'ph_data'
PH_USER_DIR = ROOT / 'phim_hay' / 'nhan_vat'
PH_USER_DIR.mkdir(parents=True, exist_ok=True)
NGHE_THU_DIR = OUT_ROOT / '_giong_mau'
PY = sys.executable

sys.path.insert(0, str(ROOT))
from local_ui import MEDIATOP_LOCAL_INJECT, QUICK_STUDIO_PAGE

app = FastAPI(title='MediaTop Studio — Full Local Suite')

# ==============================================================================
# Hằng số & dữ liệu mẫu cho 5 phân hệ
# ==============================================================================
GIONG_BAC = [
    'Hải Đăng', 'Quốc Tuấn', 'Phạm Tuyên', 'Xuân Vĩnh', 'Thiện Minh',
    'Thanh Bình', 'Minh Đức', 'Thiền Tâm Đức', 'Adam bựa',
    'Đoan Trang', 'Ngọc Huyền', 'Trúc Ly', 'Ngọc Linh', 'Quỳnh Anh', 'Mai Anh',
]

PH_POSES = ['bình thường', 'vẫy tay', 'chỉ tay', 'tức giận', 'lo lắng', 'ngạc nhiên', 'cười', 'điện thoại', 'suy nghĩ']
PH_MOTIONS = ['nhẹ nhàng', 'gật đầu', 'lắc đầu', 'nghiêng đầu', 'giật mình', 'nhún vai', 'cúi đầu', 'nhấn mạnh']
PH_SCENES = [
    'Sân bay B7', 'Sân nhà', 'Phòng khách', 'Bếp nhà', 'Phòng ngủ', 'Băng chuyền hành lý', 'Máy bay', 'Đại học', 'Lớp học',
    'Thư viện', 'Ký túc xá', 'Văn phòng du học', 'Căng tin', 'Chợ đêm', 'Nhà hàng', 'Bếp nhà hàng', 'Cửa hàng tiện lợi', 'Tàu điện',
    'Đường phố', 'Bệnh viện', 'Ngân hàng', 'Công viên', 'Đón taxi', 'Lễ tốt nghiệp', 'Chợ Tết',
]
PH_BRAND = 'MEDIATOP'
PH_SAMPLE = """TÊN: Đơn hàng lớn đầu tiên
CẢNH: Cửa hàng tiện lợi
Nam (lo lắng): Cả tuần khai trương vắng khách, chắc con phải xem lại cách làm truyền thông thôi.
Nam (điện thoại, cười): Alo mẹ ạ! Video giới thiệu sản phẩm mới lên xu hướng, sáng giờ khách đặt kín đơn rồi!
CẢNH: Bếp nhà
Mẹ (ngạc nhiên): Thật hả con? Thế đã kịp ăn uống gì chưa đấy?
Bố (chỉ tay): Cứ làm ăn uy tín, giữ đúng chất lượng với khách là bền nhất con ạ.
CẢNH: Cửa hàng tiện lợi
Nam (cười): Vâng ạ! Đóng xong đợt hàng này cuối tuần con về ăn cơm với bố mẹ nhé!"""

LOCAL_CFG = {'fake_tts': False}
NGHE_THU_STATE = {'running': False}
KHO_RUNNING = {'count': 0}

# ==============================================================================
# Hàng đợi máy dựng Local (hỗ trợ cả dựng lẻ lẫn dựng hàng loạt 7 video)
# ==============================================================================
JOB_QUEUE: "queue.Queue[dict]" = queue.Queue()
JOBS: dict[str, dict] = {}
STATE = {
    'running': False,
    'logs': [],
    'last_dir': '',
    'last_video': '',
    'last_cover': '',
    'error': '',
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _new_id(prefix: str = '') -> str:
     alphabet = '0123456789abcdefghijklmnopqrstuvwxyz'
     t = int(time.time() * 1000)
     s = ''
     while t:
         t, r = divmod(t, 36)
         s = alphabet[r] + s
     tail = ''.join(random.choice(alphabet) for _ in range(4))
     return f'{prefix}{s}{tail}'


def _slug_ascii(text: str, fallback: str = 'nhan_vat') -> str:
    s = unicodedata.normalize('NFD', str(text).replace('đ', 'd').replace('Đ', 'D'))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '_', s).strip('_')[:40] or fallback


def _extract_cover_from_mp4(mp4_path: Path, dst_jpg: Path):
    try:
        cap = cv2.VideoCapture(str(mp4_path))
        fps = cap.get(cv2.CAP_PROP_FPS) or 24
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        target = min(max(0, total - 1), int(fps * 1.2))
        cap.set(cv2.CAP_PROP_POS_FRAMES, target)
        ok, frame = cap.read()
        cap.release()
        if ok and frame is not None:
            cv2.imwrite(str(dst_jpg), frame, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
    except Exception:
        pass


def _engine_command(loai: str, job_file: Path, out_dir: Path) -> tuple[list[str], Path, dict]:
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    if loai == 'job':
        return [PY, '-u', str(ROOT / 'engine' / 'lam_video.py'), str(job_file), str(out_dir)], ROOT, env
    if loai == 'kc':
        return [PY, '-u', str(ROOT / 'ke_chuyen' / 'dung_phim.py'), str(job_file), str(out_dir)], ROOT, env
    if loai == 'kt':
        return [PY, '-u', str(ROOT / 'tong_tai' / 'lam_phim.py'), str(job_file), str(out_dir)], ROOT, env
    if loai == 'am':
        return [PY, '-u', str(ROOT / 'anime' / 'lam_phim.py'), str(job_file), str(out_dir)], ROOT, env
    if loai == 'axt':
        return [PY, '-u', str(ROOT / 'anime' / 'lam_phim.py'), '--xem', str(job_file), str(out_dir)], ROOT, env
    if loai == 'ph':
        if not (PH_ROOT / 'chay_web.py').exists():
            raise RuntimeError('Chưa thấy thư mục máy dựng Phim Hay (ph/phim3).')
        ph_nv_dst = PH_DATA / 'nhan_vat'
        ph_nv_dst.mkdir(parents=True, exist_ok=True)
        if PH_USER_DIR.exists():
            for item in PH_USER_DIR.iterdir():
                if item.is_file():
                    shutil.copy2(item, ph_nv_dst / item.name)
        env['PHIM3_HOME'] = str(PH_DATA)
        return [PY, '-u', str(PH_ROOT / 'chay_web.py'), str(job_file), str(out_dir)], PH_ROOT, env
    raise RuntimeError(f'Không rõ máy dựng: {loai}')


def _normalize_outputs(loai: str, out_dir: Path, info: dict):
    if not info.get('ok'):
        return
    f_main = info.get('file')
    if f_main and (out_dir / 'video.mp4').exists() and f_main != 'video.mp4':
        dst = out_dir / f_main
        if dst.exists():
            dst.unlink()
        (out_dir / 'video.mp4').replace(dst)
    f_ngang = info.get('file_ngang')
    if f_ngang and (out_dir / 'video_ngang.mp4').exists() and f_ngang != 'video_ngang.mp4':
        dst = out_dir / f_ngang
        if dst.exists():
            dst.unlink()
        (out_dir / 'video_ngang.mp4').replace(dst)
    jpgs = list(out_dir.glob('*.jpg'))
    mp4s = [p for p in out_dir.glob('*.mp4') if not p.name.endswith('.t.mp4')]
    if not jpgs and mp4s and loai != 'axt':
        _extract_cover_from_mp4(mp4s[0], out_dir / 'bia.jpg')


def _worker_loop():
    while True:
        item = JOB_QUEUE.get()
        key = f"{item['loai']}-{item['id']}"
        rec = JOBS.get(key, item)
        rec['state'] = 'dang'
        rec['since'] = _now_iso()
        out_dir: Path = rec['out_dir']
        STATE['running'] = True
        STATE['error'] = ''
        STATE['logs'] = [f">>> Bắt đầu dựng ({rec['loai']}) -> {out_dir.name}"]
        if rec['loai'] != 'axt':
            STATE['last_dir'] = str(out_dir)
        try:
            job_file = out_dir / 'job.json'
            cmd, cwd, env = _engine_command(rec['loai'], job_file, out_dir)
            use_fake = rec.get('fake_tts')
            if use_fake is None:
                use_fake = LOCAL_CFG['fake_tts']
            if use_fake and rec['loai'] != 'axt':
                env['FAKE_TTS'] = '1'
                STATE['logs'].append('⚡ Đang dùng chế độ Dựng thử nhanh (Tiếng bíp)')
            else:
                env.pop('FAKE_TTS', None)

            proc = subprocess.Popen(
                cmd, cwd=str(cwd), env=env,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding='utf-8', errors='replace',
            )
            for line in proc.stdout:
                s = line.rstrip()
                if not s:
                    continue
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

            info_f = out_dir / 'info.json'
            info = {}
            if info_f.exists():
                try:
                    info = json.loads(info_f.read_text(encoding='utf-8'))
                except Exception:
                    info = {}

            if info.get('ok'):
                _normalize_outputs(rec['loai'], out_dir, info)

            mp4s = sorted([p for p in out_dir.glob('*.mp4') if not p.name.endswith('.t.mp4')], key=lambda p: p.stat().st_mtime, reverse=True)
            jpgs = sorted(list(out_dir.glob('*.jpg')), key=lambda p: p.stat().st_mtime, reverse=True)

            if rec['loai'] == 'axt':
                if rc == 0 and info.get('ok') and (out_dir / 'xem.jpg').exists():
                    rec['state'] = 'xong'
                    rec['info'] = info
                    STATE['logs'].append('✅ Đã vẽ xong bản xem thử các cảnh!')
                else:
                    err_msg = info.get('error') or f'Không vẽ thử được (mã {rc}).'
                    rec['state'] = 'loi'
                    rec['error'] = err_msg
                    STATE['logs'].append('❌ LỖI: ' + err_msg)
            else:
                if rc == 0 and mp4s:
                    if not info:
                        info = {'ok': True, 'title': out_dir.name, 'file': mp4s[0].name, 'seconds': 0}
                        info_f.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf-8')
                    info['at'] = _now_iso()
                    info_f.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf-8')
                    rec['state'] = 'xong'
                    rec['info'] = info
                    rec['name'] = mp4s[0].name
                    STATE['last_video'] = f'{out_dir.name}/{mp4s[0].name}'
                    STATE['last_cover'] = f'{out_dir.name}/{jpgs[0].name}' if jpgs else ''
                    STATE['logs'].append(f'✅ HOÀN TẤT! Đã xuất video: {mp4s[0].name}')
                else:
                    err_msg = info.get('error') or f'Máy dựng dừng với mã lỗi {rc}.'
                    if not info_f.exists():
                        info_f.write_text(json.dumps({'ok': False, 'error': err_msg}, ensure_ascii=False), encoding='utf-8')
                    rec['state'] = 'loi'
                    rec['error'] = err_msg
                    STATE['error'] = err_msg
                    STATE['logs'].append('❌ LỖI: ' + err_msg)
        except Exception as e:
            err_msg = str(e)
            rec['state'] = 'loi'
            rec['error'] = err_msg
            STATE['error'] = err_msg
            STATE['logs'].append(f'❌ LỖI: {err_msg}')
        finally:
            STATE['running'] = False
            JOB_QUEUE.task_done()


threading.Thread(target=_worker_loop, daemon=True).start()


def enqueue_job(loai: str, job_id: str, job_payload: dict, fake_tts: Optional[bool] = None) -> str:
    out_dir = OUT_ROOT / f'{loai}-{job_id}'
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'job.json').write_text(json.dumps(job_payload, ensure_ascii=False, indent=2), encoding='utf-8')
    rec = {
        'loai': loai,
        'id': job_id,
        'out_dir': out_dir,
        'state': 'cho',
        'since': _now_iso(),
        'fake_tts': fake_tts,
    }
    JOBS[f'{loai}-{job_id}'] = rec
    JOB_QUEUE.put(rec)
    return job_id


# ==============================================================================
# Quản lý danh sách, trạng thái & phát video / ảnh bìa từ ổ cứng
# ==============================================================================
LEGACY_PREFIX = {
    'job': 've_tay_',
    'kc': 'ke_chuyen_',
    'kt': 'kich_tinh_',
    'am': 'anime_',
    'ph': 'phim_hay_',
}


def _find_job_dir(loai: str, job_id: str) -> Optional[Path]:
    d1 = OUT_ROOT / f'{loai}-{job_id}'
    if d1.is_dir():
        return d1
    leg = LEGACY_PREFIX.get(loai)
    if leg:
        d2 = OUT_ROOT / f'{leg}{job_id}'
        if d2.is_dir():
            return d2
    return None


def get_job_status(loai: str, job_id: str) -> dict:
    key = f'{loai}-{job_id}'
    if key in JOBS:
        r = JOBS[key]
        if r['state'] in ('cho', 'dang'):
            return {'state': r['state'], 'since': r.get('since')}
        if r['state'] == 'loi':
            return {'state': 'loi', 'error': r.get('error') or 'Máy dựng báo lỗi.'}
        if r['state'] == 'xong':
            return {'state': 'xong', 'info': r.get('info') or {}, 'name': r.get('name', 'video.mp4')}

    d = _find_job_dir(loai, job_id)
    if not d:
        return {'state': 'loi', 'error': 'Không tìm thấy phiên dựng này trên máy.'}
    info_f = d / 'info.json'
    info = {}
    if info_f.exists():
        try:
            info = json.loads(info_f.read_text(encoding='utf-8'))
        except Exception:
            info = {}
    if loai == 'axt':
        if info.get('ok') and (d / 'xem.jpg').exists():
            return {'state': 'xong', 'info': info}
        return {'state': 'loi', 'error': info.get('error') or 'Chưa có ảnh xem thử.'}
    mp4s = [p for p in d.glob('*.mp4') if not p.name.endswith('.t.mp4')]
    if info.get('ok') and mp4s:
        return {'state': 'xong', 'info': info, 'name': mp4s[0].name}
    if info and not info.get('ok'):
        return {'state': 'loi', 'error': info.get('error') or 'Máy dựng báo lỗi.'}
    return {'state': 'cho'}


def list_local_videos(loai: str, het: bool, extra_fn) -> dict:
    prefix = f'{loai}-'
    leg = LEGACY_PREFIX.get(loai, '')
    cutoff = time.time() - 2 * 86400
    items = []
    an = 0
    for d in OUT_ROOT.iterdir():
        if not d.is_dir():
            continue
        jid = None
        if d.name.startswith(prefix):
            jid = d.name[len(prefix):]
        elif leg and d.name.startswith(leg):
            jid = d.name[len(leg):]
        if not jid:
            continue
        mp4s = [p for p in d.glob('*.mp4') if not p.name.endswith('.t.mp4')]
        if not mp4s:
            continue
        info_f = d / 'info.json'
        info = {}
        if info_f.exists():
            try:
                info = json.loads(info_f.read_text(encoding='utf-8'))
            except Exception:
                info = {}
        if info and info.get('ok') is False:
            continue
        mtime = mp4s[0].stat().st_mtime
        if not het and mtime < cutoff:
            an += 1
            continue
        at_iso = info.get('at') or datetime.datetime.fromtimestamp(mtime, tz=datetime.timezone.utc).isoformat()
        script_txt = info.get('script', '')
        if not script_txt and (d / 'job.json').exists():
            try:
                script_txt = json.loads((d / 'job.json').read_text(encoding='utf-8')).get('script', '')
            except Exception:
                pass
        entry = {
            'id': jid,
            'title': info.get('title') or mp4s[0].stem,
            'seconds': info.get('seconds') or 0,
            'at': at_iso,
            'script': script_txt,
            '_mtime': mtime,
            **extra_fn(info, d),
        }
        items.append(entry)
    items.sort(key=lambda x: x['_mtime'], reverse=True)
    for it in items:
        it.pop('_mtime', None)
    return {'items': items, 'an': an}


def delete_local_video(loai: str, job_id: str):
    clean = re.sub(r'[^a-zA-Z0-9_-]', '', str(job_id or ''))
    if not clean:
        return
    JOBS.pop(f'{loai}-{clean}', None)
    d = _find_job_dir(loai, clean)
    if d and d.is_dir() and d.parent == OUT_ROOT:
        shutil.rmtree(d, ignore_errors=True)


def serve_job_asset(loai: str, job_id: str, dl: str = ''):
    d = _find_job_dir(loai, job_id)
    if not d:
        raise HTTPException(404, 'Chưa có video')
    if loai == 'axt':
        p = d / 'xem.jpg'
        if not p.exists():
            raise HTTPException(404, 'Chưa có hình xem thử')
        return FileResponse(str(p), media_type='image/jpeg')

    if dl == 'bia_ngang':
        p = d / 'bia_ngang.jpg'
        if not p.exists():
            jpgs = sorted(d.glob('*.jpg'))
            p = jpgs[0] if jpgs else p
        if not p.exists():
            raise HTTPException(404, 'Chưa có ảnh bìa ngang')
        return FileResponse(str(p), media_type='image/jpeg')

    if dl == 'bia':
        for cand in ('bia.jpg', 'bia_doc.jpg'):
            if (d / cand).exists():
                return FileResponse(str(d / cand), media_type='image/jpeg')
        jpgs = [p for p in sorted(d.glob('*.jpg')) if p.name != 'bia_ngang.jpg'] or sorted(d.glob('*.jpg'))
        if not jpgs:
            mp4s = [p for p in d.glob('*.mp4') if not p.name.endswith('.t.mp4')]
            if mp4s:
                _extract_cover_from_mp4(mp4s[0], d / 'bia.jpg')
                if (d / 'bia.jpg').exists():
                    return FileResponse(str(d / 'bia.jpg'), media_type='image/jpeg')
            raise HTTPException(404, 'Chưa có ảnh bìa')
        return FileResponse(str(jpgs[0]), media_type='image/jpeg')

    mp4s = [p for p in sorted(d.glob('*.mp4')) if not p.name.endswith('.t.mp4')]
    if not mp4s:
        raise HTTPException(404, 'Chưa có video')

    want_ngang = dl.startswith('ngang')
    is_169 = lambda p: p.name.endswith('_ngang_16x9.mp4') or p.name == 'video_ngang.mp4'
    chosen = next((p for p in mp4s if is_169(p) == want_ngang), mp4s[0])
    is_download = dl in ('1', 'tai', 'ngang_tai')
    if is_download:
        return FileResponse(str(chosen), media_type='video/mp4', filename=chosen.name)
    return FileResponse(str(chosen), media_type='video/mp4')


# ==============================================================================
# Dựng HTML cho 5 trang bản Online + tiêm giao diện sáng MediaTop
# ==============================================================================
def render_online_page(filename: str, dh: bool = False) -> HTMLResponse:
    raw = (WEB_SRC / filename).read_text(encoding='utf-8')
    if dh:
        raw = raw.replace('<style>', '<script>window.DH=1</script><style>', 1)
    chung = (WEB_SRC / 'chung.html').read_text(encoding='utf-8')
    sua_canh = (WEB_SRC / 'sua_canh.html').read_text(encoding='utf-8')
    addon = chung + sua_canh + MEDIATOP_LOCAL_INJECT + '</body></html>'
    if re.search(r'(</body>\s*)?</html>\s*$', raw, flags=re.I):
        full = re.sub(r'(</body>\s*)?</html>\s*$', lambda _: addon, raw, count=1, flags=re.I)
    else:
        full = raw + addon
    return HTMLResponse(full, headers={'cache-control': 'no-store'})


@app.get('/', response_class=HTMLResponse)
@app.get('/index.html', response_class=HTMLResponse)
def page_ve_tay():
    return render_online_page('page.html')


@app.get('/anime', response_class=HTMLResponse)
@app.get('/anime/', response_class=HTMLResponse)
def page_anime():
    return render_online_page('anime.html')


@app.get('/kich-tinh', response_class=HTMLResponse)
@app.get('/kich-tinh/', response_class=HTMLResponse)
def page_kich_tinh():
    return render_online_page('kich_tinh.html')


@app.get('/ke-chuyen/mot-nguoi', response_class=HTMLResponse)
@app.get('/ke-chuyen/mot-nguoi/', response_class=HTMLResponse)
def page_mot_nguoi():
    return render_online_page('kich_tinh.html', dh=True)


@app.get('/ke-chuyen', response_class=HTMLResponse)
@app.get('/ke-chuyen/', response_class=HTMLResponse)
def page_ke_chuyen():
    return render_online_page('ke_chuyen.html')


@app.get('/phim-hay', response_class=HTMLResponse)
@app.get('/phim-hay/', response_class=HTMLResponse)
def page_phim_hay():
    return render_online_page('phim_hay.html')


@app.get('/ban-dung-nhanh', response_class=HTMLResponse)
def page_quick_studio():
    chung = (WEB_SRC / 'chung.html').read_text(encoding='utf-8')
    addon = chung + MEDIATOP_LOCAL_INJECT + '</body></html>'
    full = re.sub(r'</body>\s*</html>\s*$', lambda _: addon, QUICK_STUDIO_PAGE, count=1, flags=re.I)
    return HTMLResponse(full, headers={'cache-control': 'no-store'})


# ==============================================================================
# Tài nguyên chung: Logo, Font, Cẩm nang, Cấu hình Local
# ==============================================================================
@app.get('/logo.png')
@app.get('/apple-touch-icon.png')
@app.get('/apple-touch-icon-precomposed.png')
@app.get('/icon-180.png')
@app.get('/favicon.ico')
def serve_icon_180():
    return FileResponse(str(ROOT / 'engine' / 'assets' / 'app_icon_180.png'), media_type='image/png')


@app.get('/icon-512.png')
def serve_icon_512():
    return FileResponse(str(ROOT / 'engine' / 'assets' / 'app_icon_512.png'), media_type='image/png')


@app.get('/font/montserrat.ttf')
def serve_montserrat():
    return FileResponse(str(ROOT / 'engine' / 'assets' / 'fonts' / 'Montserrat.ttf'), media_type='font/ttf')


@app.get('/manifest.webmanifest')
def serve_manifest():
    return JSONResponse({
        'name': 'MediaTop Studio – Xưởng Video',
        'short_name': 'MediaTop',
        'start_url': '/',
        'scope': '/',
        'display': 'standalone',
        'background_color': '#F4F5FB',
        'theme_color': '#4F1CE8',
        'lang': 'vi',
        'icons': [
            {'src': '/icon-180.png', 'sizes': '180x180', 'type': 'image/png'},
            {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'},
        ],
    })


@app.post('/api/login')
def api_login():
    return {'ok': True}


@app.get('/api/local/config')
def get_local_cfg():
    return LOCAL_CFG


@app.post('/api/local/config')
async def set_local_cfg(req: Request):
    d = await req.json()
    if 'fake_tts' in d:
        LOCAL_CFG['fake_tts'] = bool(d['fake_tts'])
    return {'ok': True, **LOCAL_CFG}


@app.get('/huong-dan', response_class=HTMLResponse)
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
    header h1{{margin:0;font-family:'MTDisplay','Segoe UI',sans-serif;font-size:19px;color:#4F1CE8}}
    .wrap{{max-width:940px;margin:24px auto 40px;background:#FFFFFF;border:1px solid #E1E4F2;border-radius:16px;padding:30px 34px;box-shadow:0 8px 28px rgba(32,20,90,.05)}}
    pre{{white-space:pre-wrap;word-break:break-word;font-family:'Segoe UI',Consolas,sans-serif;font-size:15px;line-height:1.7;margin:0;color:#242042}}
    </style>
    </head><body><div class="ribbon"></div>
    <header><img src="/logo.png" alt="MediaTop" style="width:36px;height:36px;border-radius:9px"><h1>MediaTop — Cẩm nang vận hành & Mẫu câu lệnh AI</h1></header>
    <div class="wrap"><pre>{_html.escape(txt)}</pre></div></body></html>"""
    return HTMLResponse(body)


@app.post('/api/open-folder')
def open_folder():
    target = STATE['last_dir'] if STATE['last_dir'] and os.path.exists(STATE['last_dir']) else str(OUT_ROOT)
    if sys.platform == 'win32':
        os.startfile(target)
    return {'ok': True}


@app.get('/media/{folder}/{filename}')
def serve_media(folder: str, filename: str):
    p = (OUT_ROOT / folder / filename).resolve()
    if not str(p).startswith(str(OUT_ROOT.resolve())) or not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p))


@app.get('/api/status')
def get_status():
    vids = []
    for d in sorted(OUT_ROOT.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not d.is_dir() or d.name.startswith('_') or d.name.startswith('axt-'):
            continue
        mp4s = [p for p in sorted(d.glob('*.mp4')) if not p.name.endswith('.t.mp4')]
        if not mp4s:
            continue
        jpgs = sorted(list(d.glob('*.jpg')), key=lambda p: p.stat().st_mtime, reverse=True)
        cover = f'{d.name}/{jpgs[0].name}' if jpgs else ''
        vids.append({'name': mp4s[0].name, 'folder': d.name, 'path': f'{d.name}/{mp4s[0].name}', 'cover': cover})
        if len(vids) >= 15:
            break
    return {**STATE, 'queued_count': JOB_QUEUE.qsize(), 'history': vids}


# ==============================================================================
# 1. PHÂN HỆ PHIM HAY 2D (/phim-hay)
# ==============================================================================
def _ph_user_list() -> list:
    p = PH_USER_DIR / 'nhan_vat.json'
    if not p.exists():
        return []
    try:
        arr = json.loads(p.read_text(encoding='utf-8'))
        return arr if isinstance(arr, list) else []
    except Exception:
        return []


def _ph_catalog_data() -> dict:
    nv_json = PH_ROOT / 'nhan_vat.json'
    if not nv_json.exists():
        raise HTTPException(500, 'Chưa có dữ liệu ph/phim3/nhan_vat.json trên máy.')
    base = json.loads(nv_json.read_text(encoding='utf-8'))
    voices = [g['vieneu'] for g in base['giong']]
    user_list = _ph_user_list()

    def v_idx(g):
        if isinstance(g, str):
            for idx, v in enumerate(voices):
                if v.lower() == g.lower():
                    return idx
            return 0
        return min(max(int(g or 0), 0), len(voices) - 1)

    raw_items = [{**nv, 'tu_them': False} for nv in base['nhan_vat']]
    for nv in user_list:
        if nv and nv.get('ten') and nv.get('anh') and isinstance(nv.get('mieng'), list) and len(nv['mieng']) == 9:
            raw_items.append({**nv, 'tu_them': True})
    seen = set()
    final_list = []
    for nv in raw_items:
        if nv['ten'] not in seen:
            seen.add(nv['ten'])
            final_list.append({**nv, 'giong': v_idx(nv.get('giong'))})
    return {'base': base, 'user': user_list, 'list': final_list, 'voices': voices}


@app.get('/api/ph/catalog')
def api_ph_catalog():
    c = _ph_catalog_data()
    lst = c['list']
    teller = next((i for i, nv in enumerate(lst) if nv.get('nguoi_ke')), 0)
    return {
        'actor': [nv['ten'] for nv in lst],
        'voices': c['voices'],
        'piper': [g['piper'] for g in c['base']['giong']],
        'default_cast': [nv['giong'] for nv in lst],
        'added': [nv['ten'] for nv in lst if nv.get('tu_them')],
        'teller': teller,
        'walker': [bool(nv.get('di_bo')) for nv in lst],
        'pose': PH_POSES,
        'motion': PH_MOTIONS,
        'scene': PH_SCENES,
        'brand': PH_BRAND,
    }


@app.get('/ph/nv/{idx}.png')
def ph_actor_img(idx: int):
    lst = _ph_catalog_data()['list']
    if idx < 0 or idx >= len(lst):
        raise HTTPException(404)
    nv = lst[idx]
    p = (PH_USER_DIR / nv['anh']) if nv.get('tu_them') else (PH_ROOT / 'assets' / nv['anh'])
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='image/png')


@app.get('/ph/canh/{idx}.jpg')
def ph_scene_img(idx: int):
    if idx < 0 or idx >= len(PH_SCENES):
        raise HTTPException(404)
    p = PH_ROOT / 'assets' / 'canh' / f'{idx}.jpg'
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='image/jpeg')


@app.get('/ph/mau.txt')
def ph_sample_txt():
    return PlainTextResponse(PH_SAMPLE)


@app.post('/api/ph/tao')
async def api_ph_tao(req: Request):
    d = await req.json()
    script = str(d.get('script') or '')
    if len(script.strip()) < 10:
        return JSONResponse({'error': 'Kịch bản quá ngắn.'}, status_code=400)
    giong = {str(k)[:30]: str(v)[:40] for k, v in list((d.get('giong') or {}).items())[:60]}
    jid = _new_id()
    job = {
        'id': jid,
        'script': script,
        'voice': 'piper' if d.get('voice') == 'piper' else 'vieneu',
        'khung': d.get('khung') if d.get('khung') in ('doc', 'ngang', 'ca_hai') else 'doc',
        'hd': d.get('hd') is not False,
        'music': d.get('music') if d.get('music') in ('tắt', 'ấm áp', 'căng thẳng', 'bí ẩn', 'buồn') else 'ấm áp',
        'intro': bool(d.get('intro')),
        'subs': d.get('subs') is not False,
        'kenh': str(d.get('kenh') or PH_BRAND)[:60],
        'giong': giong,
    }
    enqueue_job('ph', jid, job)
    return {'ok': True, 'id': jid}


@app.get('/api/ph/trangthai/{jid}')
def api_ph_status(jid: str):
    return get_job_status('ph', jid)


@app.get('/ph/v/{jid}')
@app.get('/ph/v/{jid}/{dl}')
def ph_video(jid: str, dl: str = ''):
    return serve_job_asset('ph', jid, '1' if dl == 'tai' else dl)


@app.get('/api/ph/ds')
def api_ph_ds(het: Optional[str] = None):
    return list_local_videos('ph', het == '1', lambda i, _: {'ngang': bool(i.get('file_ngang')), 'khung': i.get('khung', 'doc')})


@app.post('/api/ph/xoa')
async def api_ph_xoa(req: Request):
    d = await req.json()
    delete_local_video('ph', d.get('id', ''))
    return {'ok': True}


@app.post('/api/ph/them-nv')
async def api_ph_them_nv(req: Request):
    d = await req.json()
    ten = ' '.join(str(d.get('ten') or '').split()).strip()
    if not ten or len(ten) > 20:
        return JSONResponse({'error': 'Tên nhân vật từ 1–20 chữ.'}, status_code=400)
    c = _ph_catalog_data()
    taken = {n.lower() for nv in c['base']['nhan_vat'] for n in [nv['ten'], *(nv.get('goi_khac') or [])]}
    if ten.lower() in taken:
        return JSONResponse({'error': 'Tên này trùng nhân vật có sẵn.'}, status_code=400)
    if d.get('giong') not in c['voices']:
        return JSONResponse({'error': 'Chọn giọng cho nhân vật.'}, status_code=400)

    def _pts(v, n):
        if not isinstance(v, list) or len(v) != n:
            return None
        out = []
        for q in v:
            if not isinstance(q, list) or len(q) != 2:
                return None
            out.append([round(float(q[0]) * 418), round(float(q[1]) * 418)])
        return out

    mieng, mat = _pts(d.get('mieng'), 9), _pts(d.get('mat'), 2)
    if not mieng or not mat:
        return JSONResponse({'error': 'Chưa bấm đủ điểm miệng và mắt.'}, status_code=400)
    b64 = str(d.get('anh') or '').split(',')[-1]
    raw_png = base64.b64decode(b64)
    if not raw_png.startswith(b'\x89PNG'):
        return JSONResponse({'error': 'Ảnh phải ở định dạng PNG.'}, status_code=400)
    fname = _slug_ascii(ten) + '.png'
    (PH_USER_DIR / fname).write_bytes(raw_png)
    gap = abs(mat[1][0] - mat[0][0])
    entry = {
        'ten': ten, 'anh': fname, 'giong': d['giong'], 'mieng': mieng,
        'mat': {'0': {'diem': mat, 'co': [max(6, round(gap * 0.22)), max(4, round(gap * 0.14))]}},
    }
    cur = [nv for nv in _ph_user_list() if nv.get('ten') != ten] + [entry]
    (PH_USER_DIR / 'nhan_vat.json').write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding='utf-8')
    return {'ok': True}


@app.post('/api/ph/xoa-nv')
async def api_ph_xoa_nv(req: Request):
    d = await req.json()
    ten = str(d.get('ten') or '')
    cur = _ph_user_list()
    keep = [nv for nv in cur if nv.get('ten') != ten]
    if len(keep) == len(cur):
        return JSONResponse({'error': 'Chỉ xóa được nhân vật tự thêm.'}, status_code=400)
    (PH_USER_DIR / 'nhan_vat.json').write_text(json.dumps(keep, ensure_ascii=False, indent=1), encoding='utf-8')
    return {'ok': True}


# ==============================================================================
# 2. PHÂN HỆ PHIM ANIME 3D (/anime)
# ==============================================================================
@app.get('/am/{name}.js')
def am_js(name: str):
    p = ROOT / 'anime' / f'{re.sub(r"[^a-z0-9_]", "", name)}.js'
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='text/javascript; charset=utf-8')


@app.get('/am/mau/{name}.txt')
def am_mau(name: str):
    p = ROOT / 'anime' / 'mau' / f'{re.sub(r"[^a-z_]", "", name)}.txt'
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='text/plain; charset=utf-8')


@app.post('/api/am/tao')
async def api_am_tao(req: Request):
    d = await req.json()
    script = str(d.get('script') or '')
    if len(script.strip()) < 20:
        return JSONResponse({'error': 'Kịch bản quá ngắn.'}, status_code=400)
    jid = _new_id()
    job = {
        'id': jid,
        'script': script,
        'che': d.get('che') if d.get('che') in ('ke', 'duhoc', 'cotich') else 'ke',
        'nhac': re.sub(r'[^a-z0-9_]', '', str(d.get('nhac') or ''))[:50],
        'nhac_vol': 50,
        'giong_ke': str(d.get('giong_ke') or '')[:30],
    }
    enqueue_job('am', jid, job)
    return {'ok': True, 'id': jid}


@app.post('/api/am/xemthu')
async def api_am_xemthu(req: Request):
    d = await req.json()
    script = str(d.get('script') or '')
    if len(script.strip()) < 20:
        return JSONResponse({'error': 'Kịch bản quá ngắn.'}, status_code=400)
    jid = _new_id()
    job = {'script': script, 'che': d.get('che') if d.get('che') in ('ke', 'duhoc', 'cotich') else 'ke'}
    enqueue_job('axt', jid, job, fake_tts=False)
    return {'ok': True, 'id': jid}


@app.get('/api/am/xemthu/{jid}')
def api_am_xemthu_status(jid: str):
    return get_job_status('axt', jid)


@app.get('/am/x/{jid}')
def am_xemthu_img(jid: str):
    return serve_job_asset('axt', jid, 'bia')


@app.post('/api/am/ve')
def api_am_ve():
    return JSONResponse({'error': 'Chế độ chạy trên máy dùng mẫu 3D có sẵn (hoặc bấm "Chép lệnh nhờ ChatGPT vẽ").'}, status_code=503)


@app.get('/api/am/trangthai/{jid}')
def api_am_status(jid: str):
    return get_job_status('am', jid)


@app.get('/am/v/{jid}')
@app.get('/am/v/{jid}/{dl}')
def am_video(jid: str, dl: str = ''):
    return serve_job_asset('am', jid, '1' if dl == 'tai' else dl)


@app.get('/api/am/ds')
def api_am_ds(het: Optional[str] = None):
    return list_local_videos('am', het == '1', lambda i, _: {
        'che': i.get('che', ''),
        'bai': i.get('bai', ''),
        'doc_chua_ro': i.get('doc_chua_ro') or [],
        'cau_mat_tieng': i.get('cau_mat_tieng') or [],
        'chua_kiem_giong': bool(i.get('chua_kiem_giong')),
    })


@app.post('/api/am/xoa')
async def api_am_xoa(req: Request):
    d = await req.json()
    delete_local_video('am', d.get('id', ''))
    return {'ok': True}


# ==============================================================================
# 3. PHÂN HỆ PHIM KỊCH TÍNH (/kich-tinh & /ke-chuyen/mot-nguoi)
# ==============================================================================
@app.get('/kt/{name}.js')
def kt_js(name: str):
    if name not in ('nhan_vat', 'kho', 'do_vat', 'ghep', 'may'):
        raise HTTPException(404)
    return FileResponse(str(ROOT / 'tong_tai' / f'{name}.js'), media_type='text/javascript; charset=utf-8')


@app.get('/kt/mau.txt')
def kt_mau():
    return FileResponse(str(ROOT / 'tong_tai' / 'phim' / 'trong_sinh_thu.txt'), media_type='text/plain; charset=utf-8')


@app.get('/kt/mau_ke.txt')
def kt_mau_ke():
    return FileResponse(str(ROOT / 'tong_tai' / 'phim' / 'hon_le_mot_nguoi_ke.txt'), media_type='text/plain; charset=utf-8')


@app.get('/kt/mau_du_hoc.txt')
def kt_mau_dh():
    return FileResponse(str(ROOT / 'tong_tai' / 'phim' / 'du_hoc_mot_nguoi_ke.txt'), media_type='text/plain; charset=utf-8')


@app.get('/kt/nen/cu/{fname}')
def kt_nen_cu(fname: str):
    p = ROOT / 'ke_chuyen' / 'nen' / re.sub(r'[^a-z0-9_.]', '', fname)
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='image/jpeg')


@app.get('/kt/nen/{fname}')
def kt_nen(fname: str):
    p = ROOT / 'tong_tai' / 'nen' / re.sub(r'[^a-z0-9_.]', '', fname)
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='image/jpeg')


@app.post('/api/kt/tao')
async def api_kt_tao(req: Request):
    d = await req.json()
    script = str(d.get('script') or '')
    if len(script.strip()) < 20:
        return JSONResponse({'error': 'Kịch bản quá ngắn.'}, status_code=400)
    jid = _new_id('dh' if d.get('che') == 'duhoc' else '')
    job = {
        'id': jid,
        'script': script,
        'khung': d.get('khung') if d.get('khung') in ('doc', 'ngang') else 'ca',
        'nhac': re.sub(r'[^a-z0-9_]', '', str(d.get('nhac') or 'tram_lang'))[:50],
        'nhac_vol': 50,
    }
    enqueue_job('kt', jid, job)
    return {'ok': True, 'id': jid}


@app.get('/api/kt/trangthai/{jid}')
def api_kt_status(jid: str):
    return get_job_status('kt', jid)


@app.get('/kt/v/{jid}')
@app.get('/kt/v/{jid}/{dl}')
def kt_video(jid: str, dl: str = ''):
    return serve_job_asset('kt', jid, '1' if dl == 'tai' else dl)


@app.get('/api/kt/ds')
def api_kt_ds(het: Optional[str] = None):
    return list_local_videos('kt', het == '1', lambda i, d: {
        'file_ngang': i.get('file_ngang') or ('1' if any(p.name.endswith('_ngang_16x9.mp4') for p in d.glob('*.mp4')) else ''),
        'co_doc': i.get('co_doc', True),
        'bai': i.get('bai', ''),
        'doc_chua_ro': i.get('doc_chua_ro') or [],
        'cau_mat_tieng': i.get('cau_mat_tieng') or [],
        'chua_kiem_giong': bool(i.get('chua_kiem_giong')),
    })


@app.post('/api/kt/xoa')
async def api_kt_xoa(req: Request):
    d = await req.json()
    delete_local_video('kt', d.get('id', ''))
    return {'ok': True}


# ==============================================================================
# 4. PHÂN HỆ PHIM KỂ CHUYỆN NGƯỜI QUE (/ke-chuyen)
# ==============================================================================
KC_STATIC_MAP = {
    'may_dien.js': ('ke_chuyen/may_dien.js', 'text/javascript; charset=utf-8'),
    'mau.txt': ('ke_chuyen/MAU_HU_RUOC.txt', 'text/plain; charset=utf-8'),
    'mau_yt.txt': ('ke_chuyen/LANG_TAP_1.txt', 'text/plain; charset=utf-8'),
    'mau_chuyen.txt': ('ke_chuyen/PHO_TAP_1.txt', 'text/plain; charset=utf-8'),
    'mau_phim.txt': ('ke_chuyen/MAU_PHIM.txt', 'text/plain; charset=utf-8'),
    'mau_phim_han.txt': ('ke_chuyen/MAU_PHIM_HAN.txt', 'text/plain; charset=utf-8'),
    'cau_lenh_nen.txt': ('ke_chuyen/CAU_LENH_NEN.txt', 'text/plain; charset=utf-8'),
    'tay.ttf': ('engine/assets/PatrickHand-Regular.ttf', 'font/ttf'),
    'chu.ttf': ('engine/assets/fonts/Montserrat.ttf', 'font/ttf'),
    'than-500.otf': ('ke_chuyen/chu/than-500.otf', 'font/otf'),
    'than-700.otf': ('ke_chuyen/chu/than-700.otf', 'font/otf'),
    'than-800.otf': ('ke_chuyen/chu/than-800.otf', 'font/otf'),
}


@app.get('/kc/nen/{fname}')
def kc_nen_img(fname: str):
    p = ROOT / 'ke_chuyen' / 'nen' / re.sub(r'[^a-z0-9_.]', '', fname)
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='image/jpeg')


@app.get('/kc/v/{jid}')
@app.get('/kc/v/{jid}/{dl}')
def kc_video(jid: str, dl: str = ''):
    return serve_job_asset('kc', jid, '1' if dl == 'tai' else dl)


@app.get('/kc/{fname}')
def kc_static(fname: str):
    if fname not in KC_STATIC_MAP:
        raise HTTPException(404)
    rel, ct = KC_STATIC_MAP[fname]
    p = ROOT / rel
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type=ct)


@app.get('/api/kc/nen')
def api_kc_nen_list():
    nen_dir = ROOT / 'ke_chuyen' / 'nen'
    nen_dir.mkdir(parents=True, exist_ok=True)
    co = [p.stem for p in nen_dir.glob('*.jpg')]
    them_p = nen_dir / '_them.json'
    them = []
    if them_p.exists():
        try:
            them = json.loads(them_p.read_text(encoding='utf-8'))
        except Exception:
            them = []
    return {'co': co, 'them': them}


@app.post('/api/kc/nen')
async def api_kc_nen_add(req: Request):
    b = await req.json()
    nid = str(b.get('id') or '')
    if not re.match(r'^[a-z0-9_]{2,40}$', nid):
        return JSONResponse({'error': 'Mã nơi không hợp lệ.'}, status_code=400)
    b64 = re.sub(r'^data:image/jpeg;base64,', '', str(b.get('b64') or ''))
    raw = base64.b64decode(b64)
    nen_dir = ROOT / 'ke_chuyen' / 'nen'
    nen_dir.mkdir(parents=True, exist_ok=True)
    if b.get('moi'):
        ten = str(b['moi'].get('ten') or '').strip()[:40]
        tu = str(b['moi'].get('k') or '').strip()[:200]
        amb = re.sub(r'[^a-z]', '', str(b['moi'].get('amb') or 'phong'))
        them_p = nen_dir / '_them.json'
        ds = json.loads(them_p.read_text(encoding='utf-8')) if them_p.exists() else []
        ds = [x for x in ds if x.get('id') != nid] + [{'id': nid, 'ten': ten, 'k': tu, 'amb': amb}]
        them_p.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding='utf-8')
    (nen_dir / f'{nid}.jpg').write_bytes(raw)
    return {'ok': True}


@app.post('/api/kc/tao')
async def api_kc_tao(req: Request):
    d = await req.json()
    script = str(d.get('script') or '')
    if len(script.strip()) < 20:
        return JSONResponse({'error': 'Kịch bản quá ngắn.'}, status_code=400)
    jid = _new_id()
    bia = d.get('bia')
    job = {
        'id': jid,
        'script': script,
        'nhac': re.sub(r'[^a-z0-9_]', '', str(d.get('nhac') or ''))[:50],
        'nhac_vol': max(0, min(100, int(d.get('nhac_vol') if d.get('nhac_vol') is not None else 50))),
        'kenh': str(d.get('kenh') or 'MediaTop')[:60],
        'ghichu': str(d.get('ghichu') or '')[:80],
        'che': d.get('che') if d.get('che') in ('yt', 'doi', 'sankhau', 'phim') else 'duhoc',
        'khung': d.get('khung') if d.get('khung') in ('doc', 'ngang', 'ca_hai') else 'doc',
    }
    if isinstance(bia, dict):
        job['bia'] = {'k': int(bia.get('k') or 0), 'd1': str(bia.get('d1') or '')[:60], 'd2': str(bia.get('d2') or '')[:60]}
    enqueue_job('kc', jid, job)
    return {'ok': True, 'id': jid}


@app.get('/api/kc/trangthai/{jid}')
def api_kc_status(jid: str):
    return get_job_status('kc', jid)


@app.get('/api/kc/ds')
def api_kc_ds(het: Optional[str] = None):
    return list_local_videos('kc', het == '1', lambda i, d: {
        'ngang': bool(i.get('file_ngang')) or any(p.name.endswith('_ngang_16x9.mp4') for p in d.glob('*.mp4')),
        'khung': i.get('khung') or ('ca_hai' if i.get('file_ngang') else 'doc'),
        'che': i.get('che') or 'duhoc',
        'chuong': i.get('chuong') or [],
    })


@app.post('/api/kc/xoa')
async def api_kc_xoa(req: Request):
    d = await req.json()
    delete_local_video('kc', d.get('id', ''))
    return {'ok': True}


# ==============================================================================
# 5. PHÂN HỆ VẼ TAY BẢNG TRẮNG (/) — KHO HÌNH, TỪ ĐIỂN, NHẠC, GIỌNG, DỰNG VIDEO
# ==============================================================================
@app.get('/api/kho')
def api_kho():
    kho_dir = ROOT / 'engine' / 'assets' / 'kho'
    names = sorted([p.stem for p in kho_dir.glob('*.png')]) if kho_dir.exists() else []
    kw_p = kho_dir / '_tu_khoa.json'
    meta = json.loads(kw_p.read_text(encoding='utf-8')) if kw_p.exists() else {}
    tr_root = ROOT / 'engine' / 'assets' / 'truong'
    truong = {}
    if tr_root.exists():
        for td in tr_root.iterdir():
            if td.is_dir():
                truong[td.name] = sorted([f.name for f in td.iterdir() if re.search(r'\.(jpe?g|png|webp)$', f.name, re.I)])
    return {'names': names, 'meta': meta, 'truong': truong, 'ai': False, 'link': False}


@app.get('/img/kho/{name}.png')
def img_kho(name: str):
    p = ROOT / 'engine' / 'assets' / 'kho' / f'{re.sub(r"[^a-z0-9_]", "", name)}.png'
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='image/png')


@app.get('/img/a/truong/{sid}/{fname}')
def img_truong(sid: str, fname: str):
    p = ROOT / 'engine' / 'assets' / 'truong' / re.sub(r'[^a-z0-9_]', '', sid) / re.sub(r'[^a-zA-Z0-9_.-]', '', fname)
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p))


@app.get('/api/truong/{sid}')
def api_truong_info(sid: str):
    p = ROOT / 'truong_data' / f'{re.sub(r"[^a-z0-9_]", "", sid)}.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


@app.post('/api/truong-anh')
async def api_truong_anh(req: Request):
    d = await req.json()
    sid = re.sub(r'[^a-z0-9_]', '_', str(d.get('school') or '').lower())[:40]
    nm = re.sub(r'[^a-z0-9_]', '_', str(d.get('name') or '').lower())[:40]
    b64 = str(d.get('b64') or '')
    if not sid or not nm or not b64:
        return JSONResponse({'error': 'Thiếu thông tin ảnh.'}, status_code=400)
    dst_dir = ROOT / 'engine' / 'assets' / 'truong' / sid
    dst_dir.mkdir(parents=True, exist_ok=True)
    (dst_dir / f'{nm}.jpg').write_bytes(base64.b64decode(b64))
    return {'ok': True, 'file': f'{nm}.jpg'}


def _run_xu_ly_kho():
    KHO_RUNNING['count'] += 1
    try:
        subprocess.run([PY, str(ROOT / 'engine' / 'xu_ly_kho.py')], cwd=str(ROOT), check=False)
    finally:
        KHO_RUNNING['count'] = max(0, KHO_RUNNING['count'] - 1)


@app.post('/api/kho-them')
async def api_kho_them(req: Request):
    b = await req.json()
    ext = re.sub(r'[^a-z]', '', str(b.get('ext') or 'png').lower())
    if ext not in ('png', 'jpg', 'jpeg', 'webp'):
        return JSONResponse({'error': 'Chỉ nhận ảnh png, jpg, webp.'}, status_code=400)
    names = [str(x or '').strip()[:60] for x in (b.get('names') or [])]
    if not b.get('b64') or not any(x and x != '-' for x in names):
        return JSONResponse({'error': 'Hãy chọn ảnh và đặt tên cho hình.'}, status_code=400)
    tu_khoa = []
    for a in (b.get('tu_khoa') or []):
        arr = a if isinstance(a, list) else str(a or '').split(',')
        tu_khoa.append([str(x).strip() for x in arr if str(x).strip()][:8])
    jid = _new_id()
    moi_dir = ROOT / 'engine' / 'assets' / 'kho_moi'
    moi_dir.mkdir(parents=True, exist_ok=True)
    (moi_dir / f'{jid}.json').write_text(json.dumps({'names': names, 'grid': bool(b.get('grid')), 'tu_khoa': tu_khoa}, ensure_ascii=False), encoding='utf-8')
    (moi_dir / f'{jid}.{ext}').write_bytes(base64.b64decode(b['b64']))
    threading.Thread(target=_run_xu_ly_kho, daemon=True).start()
    return {'ok': True, 'id': jid}


@app.get('/api/kho-cho')
def api_kho_cho():
    moi_dir = ROOT / 'engine' / 'assets' / 'kho_moi'
    n = len([f for f in moi_dir.iterdir() if re.search(r'\.(png|jpe?g|webp)$', f.name, re.I)]) if moi_dir.exists() else 0
    return {'n': n + KHO_RUNNING['count']}


@app.post('/api/kho-chon')
def api_kho_chon():
    return JSONResponse({'error': 'Chạy Local: máy tự khớp hình theo từ khóa có sẵn trên ổ cứng.'}, status_code=503)


@app.post('/api/kho-ve')
async def api_kho_ve(req: Request):
    b = await req.json()
    nm = re.sub(r'[^a-z0-9_]', '', str(b.get('name') or '').lower())[:60]
    im = str(b.get('b64') or '')
    if not nm.startswith('ve_') or not im.startswith('iVBOR'):
        return JSONResponse({'error': 'Hình không hợp lệ.'}, status_code=400)
    kho_dir = ROOT / 'engine' / 'assets' / 'kho'
    dst = kho_dir / f'{nm}.png'
    if not dst.exists():
        dst.write_bytes(base64.b64decode(im))
        kw_p = kho_dir / '_tu_khoa.json'
        meta = json.loads(kw_p.read_text(encoding='utf-8')) if kw_p.exists() else {}
        meta[nm] = {
            'ten': str(b.get('ten') or nm)[:80],
            'tu_khoa': [str(x).strip()[:40] for x in (b.get('tu_khoa') or []) if str(x).strip()][:8],
            'may_ve': 1,
        }
        kw_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    return {'ok': True, 'name': nm}


@app.post('/api/kho-xoa')
async def api_kho_xoa(req: Request):
    d = await req.json()
    nm = re.sub(r'[^a-z0-9_]', '', str(d.get('name') or ''))
    kho_dir = ROOT / 'engine' / 'assets' / 'kho'
    p = kho_dir / f'{nm}.png'
    if not p.exists():
        return JSONResponse({'error': 'Không thấy hình này.'}, status_code=404)
    p.unlink()
    kw_p = kho_dir / '_tu_khoa.json'
    if kw_p.exists():
        meta = json.loads(kw_p.read_text(encoding='utf-8'))
        if nm in meta:
            del meta[nm]
            kw_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    return {'ok': True}


@app.get('/api/nhac')
def api_nhac_list():
    nhac_dir = ROOT / 'engine' / 'assets' / 'nhac'
    nhac_dir.mkdir(parents=True, exist_ok=True)
    ds_p = nhac_dir / '_danh_sach.json'
    meta = json.loads(ds_p.read_text(encoding='utf-8')) if ds_p.exists() else {}
    files = [f.name for f in nhac_dir.iterdir() if re.search(r'\.(m4a|mp3|aac|wav|ogg)$', f.name, re.I)]
    lst = []
    for fn in files:
        k = os.path.splitext(fn)[0]
        m = meta.get(k) or {}
        lst.append({'key': k, 'file': fn, 'ten': m.get('ten') or k.replace('_', ' '), 'mo_ta': m.get('mo_ta') or 'Nhạc trên máy', 'tu_soan': bool(m.get('tu_soan'))})
    lst.sort(key=lambda a: (0 if a['key'] == 'nhe_nhang' else 1, not a['tu_soan']))
    return {'list': lst}


@app.get('/a/nhac/{fname}')
def serve_nhac(fname: str):
    p = ROOT / 'engine' / 'assets' / 'nhac' / re.sub(r'[^a-zA-Z0-9_.-]', '', fname)
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p))


@app.post('/api/nhac')
async def api_nhac_upload(req: Request):
    b = await req.json()
    ext = re.sub(r'[^a-z0-9]', '', str(b.get('ext') or '').lower())
    if ext not in ('m4a', 'mp3', 'aac', 'wav', 'ogg'):
        return JSONResponse({'error': 'Chỉ nhận mp3, m4a, aac, wav, ogg.'}, status_code=400)
    ten = str(b.get('ten') or '').strip()[:50]
    key = 'tl_' + _slug_ascii(ten, '')
    if key == 'tl_' or not b.get('b64'):
        return JSONResponse({'error': 'Thiếu tên hoặc file nhạc.'}, status_code=400)
    nhac_dir = ROOT / 'engine' / 'assets' / 'nhac'
    (nhac_dir / f'{key}.{ext}').write_bytes(base64.b64decode(b['b64']))
    ds_p = nhac_dir / '_danh_sach.json'
    meta = json.loads(ds_p.read_text(encoding='utf-8')) if ds_p.exists() else {}
    meta[key] = {'ten': ten, 'mo_ta': str(b.get('nguon') or 'Nhạc tải lên trên máy')[:120]}
    ds_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    return {'ok': True, 'key': key}


@app.get('/api/giong')
def api_giong_list():
    gdir = ROOT / 'engine' / 'assets' / 'giong'
    gdir.mkdir(parents=True, exist_ok=True)
    clones = sorted([f.name for f in gdir.iterdir() if re.search(r'\.(wav|mp3|m4a|aac|ogg|webm|mp4)$', f.name, re.I)])
    return {'voices': GIONG_BAC, 'clones': clones}


@app.post('/api/giong')
async def api_giong_upload(req: Request):
    d = await req.json()
    safe = _slug_ascii(d.get('name') or '', '')
    ext = re.sub(r'[^a-z0-9]', '', str(d.get('ext') or 'm4a').lower())
    b64 = str(d.get('b64') or '')
    if not safe or not b64:
        return JSONResponse({'error': 'Thiếu tên hoặc file ghi âm.'}, status_code=400)
    gdir = ROOT / 'engine' / 'assets' / 'giong'
    gdir.mkdir(parents=True, exist_ok=True)
    (gdir / f'{safe}.{ext}').write_bytes(base64.b64decode(b64))
    return {'ok': True, 'file': f'{safe}.{ext}'}


def _run_nghe_thu():
    NGHE_THU_STATE['running'] = True
    try:
        NGHE_THU_DIR.mkdir(parents=True, exist_ok=True)
        subprocess.run([PY, '-u', str(ROOT / 'engine' / 'nghe_thu.py'), str(NGHE_THU_DIR)], cwd=str(ROOT), check=False)
    finally:
        NGHE_THU_STATE['running'] = False


@app.get('/api/nghethu')
def api_nghethu_get():
    meta_p = NGHE_THU_DIR / 'giong.json'
    items = []
    at = None
    if meta_p.exists():
        try:
            lst = json.loads(meta_p.read_text(encoding='utf-8'))
            for idx, x in enumerate(lst):
                if (NGHE_THU_DIR / x['file']).exists():
                    items.append({'label': x['label'], 'id': idx})
            at = datetime.datetime.fromtimestamp(meta_p.stat().st_mtime, tz=datetime.timezone.utc).isoformat()
        except Exception:
            items = []
    return {'items': items, 'running': NGHE_THU_STATE['running'], 'at': at}


@app.post('/api/nghethu')
def api_nghethu_post():
    if not NGHE_THU_STATE['running']:
        threading.Thread(target=_run_nghe_thu, daemon=True).start()
    return {'ok': True}


@app.get('/a/giong/{idx}')
def serve_giong_sample(idx: int):
    meta_p = NGHE_THU_DIR / 'giong.json'
    if not meta_p.exists():
        raise HTTPException(404)
    lst = json.loads(meta_p.read_text(encoding='utf-8'))
    if idx < 0 or idx >= len(lst):
        raise HTTPException(404)
    p = NGHE_THU_DIR / lst[idx]['file']
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p), media_type='audio/mp4')


@app.get('/api/mau-truong')
def api_mau_truong():
    p = ROOT / 'KICH_BAN_TRUONG_MAU.txt'
    return PlainTextResponse(p.read_text(encoding='utf-8') if p.exists() else '')


@app.get('/api/phatam')
def api_phatam_get():
    p = ROOT / 'engine' / 'phat_am.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


@app.post('/api/phatam')
async def api_phatam_post(req: Request):
    body = await req.json()
    p = ROOT / 'engine' / 'phat_am.json'
    mp = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
    for k, v in (body.get('add') or {}).items():
        kk, vv = str(k).strip(), str(v).strip()
        if kk and vv:
            mp[kk] = vv
    for k in (body.get('remove') or []):
        mp.pop(k, None)
    p.write_text(json.dumps(mp, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return {'ok': True, 'map': mp}


@app.post('/api/tao')
async def api_tao_vetay(req: Request):
    d = await req.json()
    script = str(d.get('script') or '')
    if len(script.strip()) < 20:
        return JSONResponse({'error': 'Kịch bản quá ngắn.'}, status_code=400)
    jid = _new_id()
    job = {
        'id': jid,
        'script': script,
        'voice': d.get('voice') or 'auto:nam',
        'phone': str(d.get('phone') or '')[:60],
        'cta': d.get('cta') is not False,
        'nhac': re.sub(r'[^a-z0-9_]', '', str(d.get('nhac') if d.get('nhac') is not None else 'nhe_nhang'))[:50] or 'tat',
        'nhac_vol': max(0, min(100, int(d.get('nhac_vol') if d.get('nhac_vol') is not None else 50))),
        'mau': 'het' if d.get('mau') == 'het' else 'it',
    }
    enqueue_job('job', jid, job)
    return {'ok': True, 'id': jid}


@app.get('/api/trangthai/{jid}')
def api_vetay_status(jid: str):
    return get_job_status('job', jid)


@app.get('/v/{jid}')
@app.get('/v/{jid}/{dl}')
def vetay_video(jid: str, dl: str = ''):
    return serve_job_asset('job', jid, '1' if dl == 'tai' else dl)


@app.get('/api/ds')
def api_vetay_ds(het: Optional[str] = None):
    return list_local_videos('job', het == '1', lambda i, _: {})


@app.post('/api/xoa')
async def api_vetay_xoa(req: Request):
    d = await req.json()
    delete_local_video('job', d.get('id', ''))
    return {'ok': True}


# ==============================================================================
# 6. API DÀNH CHO TRANG /ban-dung-nhanh (Gộp 5 thể loại trong 1 màn hình)
# ==============================================================================
QUICK_SUBMODES = {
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
    ],
    've_tay': [
        {'id': 'kienthuc', 'label': 'Kiến thức Marketing', 'file': 'KICH_BAN_MAU.txt'},
        {'id': 'dichvu', 'label': 'Giới thiệu Dịch vụ', 'file': 'KICH_BAN_TRUONG_MAU.txt'},
    ],
    'phim_hay': [
        {'id': 'macdinh', 'label': 'Hoạt hình 2D MediaTop', 'inline': PH_SAMPLE},
    ],
}

QUICK_PROMPTS = {
    'anime': 'Hãy viết kịch bản phim hoạt hình Anime 3D ngắn tiếng Việt cho kênh MediaTop theo đúng định dạng từ khóa mẫu dưới đây. Chủ đề: [ĐIỀN CHỦ ĐỀ]',
    'kich_tinh': 'Hãy viết kịch bản phim ngắn kịch tính nhịp nhanh cho kênh MediaTop theo đúng định dạng từ khóa mẫu dưới đây. Chủ đề: [ĐIỀN CHỦ ĐỀ]',
    'ke_chuyen': 'Hãy viết kịch bản phim người que Marketing & Kinh doanh cho kênh MediaTop theo đúng định dạng mẫu dưới đây. Chủ đề: [ĐIỀN CHỦ ĐỀ]',
    've_tay': 'Hãy viết kịch bản video vẽ tay bảng trắng chia theo từng Ô kiến thức cho MediaTop (Ô cuối có @logo) theo đúng mẫu dưới đây. Chủ đề: [ĐIỀN CHỦ ĐỀ]',
    'phim_hay': 'Hãy viết kịch bản phim hoạt hình 2D ngắn cho kênh MediaTop dùng các vai Nam, Mẹ, Bố, Cô Tám theo đúng mẫu dưới đây. Chủ đề: [ĐIỀN CHỦ ĐỀ]',
}


@app.get('/api/sample/{loai}')
def api_quick_sample(loai: str, che: str = ''):
    if loai not in QUICK_SUBMODES:
        raise HTTPException(404)
    modes = QUICK_SUBMODES[loai]
    chosen = next((m for m in modes if m['id'] == che), modes[0])
    txt = chosen['inline'] if 'inline' in chosen else ((ROOT / chosen['file']).read_text(encoding='utf-8') if (ROOT / chosen['file']).exists() else '')
    return {
        'script': txt,
        'prompt': QUICK_PROMPTS.get(loai, ''),
        'che': chosen['id'],
        'modes': [{'id': m['id'], 'label': m['label']} for m in modes],
    }


@app.post('/api/render')
async def api_quick_render(req: Request):
    d = await req.json()
    loai_map = {'anime': 'am', 'kich_tinh': 'kt', 'ke_chuyen': 'kc', 've_tay': 'job', 'phim_hay': 'ph'}
    loai = loai_map.get(d.get('loai', 'anime'))
    if not loai:
        raise HTTPException(400, 'Loại video không hợp lệ.')
    script = str(d.get('script') or '')
    if len(script.strip()) < 15:
        raise HTTPException(400, 'Kịch bản quá ngắn.')
    jid = _new_id()
    voice = d.get('voice') or 'auto:nam'
    job = {
        'id': jid,
        'script': script,
        'che': d.get('che') or '',
        'voice': 'vieneu' if loai == 'ph' else voice,
        'giong_ke': '' if voice.startswith('auto:') else voice,
        'khung': d.get('khung') or 'doc',
        'nhac_vol': 50,
        'kenh': 'MediaTop',
    }
    enqueue_job(loai, jid, job, fake_tts=bool(d.get('fake_tts')))
    return {'ok': True, 'id': jid}


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8765'))
    if os.environ.get('NO_BROWSER') != '1':
        threading.Timer(1.2, lambda: webbrowser.open(f'http://127.0.0.1:{port}')).start()
    print('=================================================================')
    print(f'  MEDIATOP STUDIO (DAY DU 5 PHAN HE) DANG CHAY TAI: http://127.0.0.1:{port}')
    print('  - Ve tay:      /             - Anime 3D:   /anime')
    print('  - Kich tinh:   /kich-tinh    - Ke chuyen:  /ke-chuyen')
    print('  - Phim hay 2D: /phim-hay     - Dung nhanh: /ban-dung-nhanh')
    print('  (Giu cua so nay mo khi dang dung, tat cua so de dung)')
    print('=================================================================')
    uvicorn.run(app, host='127.0.0.1', port=port, log_level='warning')
