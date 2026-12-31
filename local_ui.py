# -*- coding: utf-8 -*-
"""Giao diện đồng bộ tông sáng thương hiệu MediaTop & Bảng điều khiển tiến trình GPU Local cho cả 5 phân hệ."""

MEDIATOP_LOCAL_INJECT = r"""
<style id="mt-brand-theme">
  @font-face{font-family:'MTDisplay';src:url('/font/montserrat.ttf') format('truetype');font-weight:600 800;font-display:swap}
  :root{
    --mt-canvas:#F4F5FB;
    --mt-surface:#FFFFFF;
    --mt-sheet:#FAFBFD;
    --mt-line:#E1E4F2;
    --mt-line-strong:#C8CEE8;
    --mt-ink:#191534;
    --mt-muted:#5E5A7D;
    --mt-violet:#4F1CE8;
    --mt-violet-dark:#3D12C2;
    --mt-violet-soft:#EFEBFD;
    --mt-flame:#F24416;
    --mt-flame-dark:#D6360C;
    --mt-gold:#FFB800;
    --mt-ok:#0E8A4A;
    /* Ghi đè biến màu cũ của cả 5 trang sang hệ màu sáng MediaTop */
    --blue:#4F1CE8 !important;
    --red:#F24416 !important;
    --do:#F24416 !important;
    --or:#F24416 !important;
    --yel:#FFB800 !important;
    --vang:#FFB800 !important;
    --paper:#F4F5FB !important;
    --giay:#F4F5FB !important;
    --the:#FFFFFF !important;
    --ink:#191534 !important;
    --den:#191534 !important;
    --line:#E1E4F2 !important;
    --vien:#E1E4F2 !important;
    --phu:#5E5A7D !important;
    --dem:#4F1CE8 !important;
  }

  /* Dải băng 3 màu đặc trưng từ logo MediaTop */
  body::before{
    content:"";
    position:fixed;
    top:0;left:0;right:0;
    height:4px;
    background:linear-gradient(90deg,var(--mt-gold) 0%,var(--mt-flame) 48%,var(--mt-violet) 100%);
    z-index:9990;
    pointer-events:none;
  }

  body{
    background:var(--mt-canvas) !important;
    color:var(--mt-ink) !important;
  }

  /* Các khung thẻ trên cả 5 phân hệ sáng sạch, sắc nét */
  .card, main > section, article, details#gptBox, details#addBox{
    background:var(--mt-surface) !important;
    border-color:var(--mt-line) !important;
    box-shadow:0 8px 24px rgba(25,21,52,.035);
  }

  /* Thanh tiêu đề trên cùng của trang Vẽ tay, Phim Hay, Kể chuyện, Anime, Kịch tính */
  header, #dau{
    background:var(--mt-surface) !important;
    color:var(--mt-ink) !important;
    border-bottom:1px solid var(--mt-line) !important;
  }
  header b, #dau span{
    color:var(--mt-violet) !important;
    font-family:'MTDisplay','Segoe UI',system-ui,sans-serif;
  }
  header small{
    color:var(--mt-muted) !important;
    font-weight:600;
  }
  header em{
    color:var(--mt-flame) !important;
  }

  /* Nút bấm chính đồng bộ màu Đỏ Cam & Tím MediaTop */
  .btn, button.chinh, a.chinh, #go{
    background:linear-gradient(135deg,var(--mt-flame) 0%,#E02424 100%) !important;
    border-color:var(--mt-flame) !important;
    color:#FFFFFF !important;
  }
  .btn.or, button.vang, .green{
    background:var(--mt-violet) !important;
    border-color:var(--mt-violet) !important;
    color:#FFFFFF !important;
  }
  .btn.ghost{
    background:var(--mt-surface) !important;
    color:var(--mt-violet) !important;
    border:1.5px solid var(--mt-violet) !important;
  }
  .chip.on, nav button.on, .che button[aria-pressed=true], .loai button[aria-pressed=true], .the button[aria-selected=true]{
    background:var(--mt-violet) !important;
    border-color:var(--mt-violet) !important;
    color:#FFFFFF !important;
  }
  .loai button[aria-pressed=true] small, .che button[aria-pressed=true] small{
    color:rgba(255,255,255,.86) !important;
  }

  /* Thanh chân trang của Phim Hay 2D sang tông sáng */
  footer{
    background:rgba(255,255,255,.95) !important;
    backdrop-filter:blur(8px);
    color:var(--mt-ink) !important;
    border-top:1px solid var(--mt-line) !important;
    box-shadow:0 -6px 20px rgba(25,21,52,.05);
  }

  /* Cột điều hướng bên trái (#dayApp) chuẩn nhận diện sáng MediaTop */
  @media(min-width:761px){
    body{padding-left:232px !important}
    footer{left:232px !important}
    #dayApp{
      width:232px !important;
      top:4px !important;
      background:var(--mt-surface) !important;
      border-right:1px solid var(--mt-line) !important;
      padding:14px 12px 16px !important;
      box-shadow:4px 0 20px rgba(25,21,52,.03);
    }
    #dayApp::before{display:none !important}
    #dayApp a{
      color:var(--mt-ink) !important;
      padding:10px 11px !important;
      border-radius:12px !important;
      transition:background .15s,color .15s;
    }
    #dayApp a:hover:not([aria-current]){
      background:var(--mt-violet-soft) !important;
      color:var(--mt-violet) !important;
    }
    #dayApp a small{
      color:var(--mt-muted) !important;
      font-size:12px !important;
    }
    #dayApp a[aria-current]{
      background:linear-gradient(135deg,var(--mt-violet) 0%,#6628F5 100%) !important;
      color:#FFFFFF !important;
      box-shadow:0 6px 16px rgba(79,28,232,.22);
    }
    #dayApp a[aria-current] small{
      color:rgba(255,255,255,.86) !important;
    }
  }
  @media(min-width:761px) and (max-width:1100px){
    body{padding-left:82px !important}
    footer{left:82px !important}
    #dayApp{width:82px !important;padding:12px 6px !important}
    .mt-side-brand .mt-btxt, .mt-side-tools .mt-lbl{display:none !important}
  }

  .mt-side-brand{
    display:flex;align-items:center;gap:10px;
    padding:4px 8px 13px;margin-bottom:6px;
    border-bottom:1px solid var(--mt-line);
  }
  .mt-side-brand img{width:36px;height:36px;border-radius:9px;flex:none;box-shadow:0 3px 10px rgba(79,28,232,.16)}
  .mt-side-brand .mt-bname{font-family:'MTDisplay','Segoe UI',sans-serif;font-size:16px;font-weight:800;line-height:1.15;color:var(--mt-ink)}
  .mt-side-brand .mt-bname b{color:var(--mt-violet)}
  .mt-side-brand .mt-bname span{color:var(--mt-flame)}
  .mt-side-brand .mt-bgpu{display:inline-block;margin-top:3px;font-size:10.5px;font-weight:700;color:var(--mt-violet);background:var(--mt-violet-soft);padding:2px 7px;border-radius:99px}

  .mt-side-tools{
    margin-top:auto;
    padding-top:10px;
    border-top:1px solid var(--mt-line);
    display:flex;flex-direction:column;gap:7px;
  }
  @media(max-width:760px){
    .mt-side-brand, .mt-side-tools{display:none !important}
  }
  .mt-beep-box{
    display:flex;align-items:center;gap:8px;
    padding:8px 10px;border-radius:10px;
    background:var(--mt-sheet);border:1px solid var(--mt-line);
    font-size:12.5px;font-weight:600;color:var(--mt-ink);cursor:pointer;
    margin:0 !important;
  }
  .mt-beep-box input{width:16px !important;height:16px !important;min-width:16px !important;margin:0 !important;accent-color:var(--mt-violet)}
  .mt-side-btn{
    width:100%;min-height:38px !important;padding:7px 10px !important;
    border-radius:10px !important;border:1px solid var(--mt-line-strong) !important;
    background:var(--mt-surface) !important;color:var(--mt-ink) !important;
    font-size:12.5px !important;font-weight:700 !important;cursor:pointer;
    display:flex;align-items:center;justify-content:center;gap:6px;text-decoration:none;
  }
  .mt-side-btn:hover{border-color:var(--mt-violet) !important;color:var(--mt-violet) !important;background:var(--mt-violet-soft) !important}

  /* Bảng theo dõi tiến trình GPU Local góc phải dưới */
  #mtConsole{
    position:fixed;right:18px;bottom:18px;z-index:9980;
    font-family:'Segoe UI',system-ui,sans-serif;
  }
  body:has(footer) #mtConsole{bottom:82px}
  @media(max-width:760px){#mtConsole{right:10px;bottom:76px}body:has(footer) #mtConsole{bottom:138px}}
  #mtConsolePill{
    display:flex;align-items:center;gap:8px;
    padding:9px 15px;border-radius:99px;
    background:var(--mt-surface);color:var(--mt-ink);
    border:1.5px solid var(--mt-violet);
    box-shadow:0 8px 24px rgba(79,28,232,.18);
    font-size:13px;font-weight:700;cursor:pointer;
  }
  #mtConsolePill .dot{width:9px;height:9px;border-radius:50%;background:var(--mt-ok);flex:none}
  #mtConsolePill.busy{background:var(--mt-violet);color:#FFFFFF}
  #mtConsolePill.busy .dot{background:var(--mt-gold);animation:mtPulse 1s infinite alternate}
  @keyframes mtPulse{to{transform:scale(1.35);opacity:.65}}

  #mtConsoleDrawer{
    width:min(460px,92vw);
    background:var(--mt-surface);color:var(--mt-ink);
    border:1.5px solid var(--mt-line-strong);
    border-radius:16px;
    box-shadow:0 16px 42px rgba(25,21,52,.18);
    overflow:hidden;margin-bottom:8px;
  }
  #mtConsoleDrawer[hidden]{display:none !important}
  .mt-cd-head{
    padding:10px 14px;background:var(--mt-violet-soft);
    border-bottom:1px solid var(--mt-line);
    display:flex;justify-content:space-between;align-items:center;gap:8px;
  }
  .mt-cd-head strong{font-size:13.5px;color:var(--mt-violet)}
  .mt-cd-actions{display:flex;gap:6px;align-items:center}
  .mt-cd-actions button{
    min-height:30px !important;padding:4px 10px !important;
    font-size:12px !important;font-weight:700 !important;
    border-radius:8px !important;border:1px solid var(--mt-line-strong) !important;
    background:var(--mt-surface) !important;color:var(--mt-ink) !important;cursor:pointer;
  }
  .mt-cd-actions button:hover{border-color:var(--mt-violet) !important;color:var(--mt-violet) !important}
  #mtConsolePre{
    margin:0;padding:12px 14px;height:210px;overflow:auto;
    background:var(--mt-sheet);color:#242042;
    font-family:'Cascadia Code',Consolas,monospace;font-size:12px;line-height:1.55;
    white-space:pre-wrap;word-break:break-word;
  }
</style>

<div id="mtConsole">
  <div id="mtConsoleDrawer" hidden>
    <div class="mt-cd-head">
      <strong id="mtCdTitle">Tiến trình dựng trên máy (GTX 1660 SUPER)</strong>
      <div class="mt-cd-actions">
        <button type="button" id="mtCopyLog">📋 Copy toàn bộ</button>
        <button type="button" id="mtOpenDir">📂 Thư mục</button>
        <button type="button" id="mtCloseCd">Thu gọn</button>
      </div>
    </div>
    <pre id="mtConsolePre">Sẵn sàng. Mọi video bấm dựng trên cả 5 trang đều chạy trực tiếp trên máy tính của bạn và lưu tại thư mục video_xuat.</pre>
  </div>
  <button type="button" id="mtConsolePill">
    <span class="dot"></span>
    <span id="mtPillTxt">Máy dựng Local · Sẵn sàng</span>
  </button>
</div>

<script>
(()=>{
  // 1. Nâng cấp thanh điều hướng bên trái (#dayApp) với logo MediaTop & công cụ Local
  const nav = document.getElementById('dayApp');
  if(nav){
    const brand = document.createElement('div');
    brand.className = 'mt-side-brand';
    brand.innerHTML = '<img src="/logo.png" alt="MediaTop"><div class="mt-btxt"><div class="mt-bname"><b>Media</b><span>Top</span> Studio</div><span class="mt-bgpu">Local · GTX 1660 SUPER</span></div>';
    nav.prepend(brand);

    // Đưa mục Vẽ tay lên rõ ràng hoặc thêm Bàn dựng nhanh + Cẩm nang
    const quick = document.createElement('a');
    quick.href = '/ban-dung-nhanh';
    if(location.pathname === '/ban-dung-nhanh') quick.setAttribute('aria-current','page');
    quick.innerHTML = '<svg viewBox="0 0 24 24"><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></svg><span>Dựng nhanh</span><small>1 màn hình gộp</small>';
    nav.append(quick);

    const tools = document.createElement('div');
    tools.className = 'mt-side-tools';
    tools.innerHTML = `
      <label class="mt-beep-box" title="Bật để dựng nháp siêu tốc bằng tiếng bíp (vài giây) thay vì đọc giọng VieNeu">
        <input type="checkbox" id="mtFakeTts">
        <span class="mt-lbl">⚡ Dựng thử nhanh (Bíp)</span>
      </label>
      <button type="button" class="mt-side-btn" id="mtSideDir">📂 <span class="mt-lbl">Mở thư mục video</span></button>
      <a class="mt-side-btn" href="/huong-dan" target="_blank">📖 <span class="mt-lbl">Cẩm nang & Mẫu AI</span></a>
    `;
    nav.append(tools);
  }

  // Cập nhật các câu thông báo đám mây sang thông báo chạy trên máy cá nhân
  document.querySelectorAll('header small, .maytinh, #tab-ds .muted, #hint').forEach(el => {
    if(/GitHub|máy chủ/i.test(el.textContent)){
      el.textContent = 'Chạy trực tiếp trên máy tính · GPU GTX 1660 SUPER · Lưu tại video_xuat';
    }
  });

  // 2. Đồng bộ cấu hình Tiếng bíp thử nhanh và Bảng theo dõi tiến trình Local
  const pill = document.getElementById('mtConsolePill');
  const drawer = document.getElementById('mtConsoleDrawer');
  const pre = document.getElementById('mtConsolePre');
  const pillTxt = document.getElementById('mtPillTxt');
  const fakeChk = document.getElementById('mtFakeTts');
  let userClosed = false, wasBusy = false;

  pill.onclick = () => {
    drawer.hidden = !drawer.hidden;
    if(drawer.hidden) userClosed = true;
  };
  document.getElementById('mtCloseCd').onclick = () => { drawer.hidden = true; userClosed = true; };
  document.getElementById('mtOpenDir').onclick = () => fetch('/api/open-folder', {method:'POST'});
  const sideDir = document.getElementById('mtSideDir');
  if(sideDir) sideDir.onclick = () => fetch('/api/open-folder', {method:'POST'});

  document.getElementById('mtCopyLog').onclick = async (e) => {
    const btn = e.currentTarget;
    const txt = pre.innerText || pre.textContent || '';
    try { await navigator.clipboard.writeText(txt); }
    catch {
      const ta = document.createElement('textarea');
      ta.value = txt; document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove();
    }
    const old = btn.textContent; btn.textContent = '✓ Đã copy';
    setTimeout(() => btn.textContent = old, 2000);
  };

  if(fakeChk){
    fetch('/api/local/config').then(r=>r.json()).then(d=>{ fakeChk.checked = !!d.fake_tts; }).catch(()=>{});
    fakeChk.onchange = () => {
      fetch('/api/local/config', {method:'POST', headers:{'content-type':'application/json'}, body:JSON.stringify({fake_tts: fakeChk.checked})});
    };
  }

  async function pollLocal(){
    try{
      const r = await fetch('/api/status');
      if(!r.ok) return;
      const d = await r.json();
      const busy = !!d.running || (d.queued_count > 0);
      pill.classList.toggle('busy', busy);
      pillTxt.textContent = busy
        ? `⏳ Đang dựng trên máy${d.queued_count ? ' (+' + d.queued_count + ' chờ)' : ''}...`
        : 'Máy dựng Local · Sẵn sàng';
      if(busy && !wasBusy && !userClosed){
        drawer.hidden = false;
      }
      if(!busy && wasBusy) userClosed = false;
      wasBusy = busy;
      if(d.logs && d.logs.length){
        pre.textContent = d.logs.join('\n');
        pre.scrollTop = pre.scrollHeight;
      }
    }catch{}
  }
  pollLocal();
  setInterval(pollLocal, 1600);
})();
</script>
"""


QUICK_STUDIO_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MediaTop — Bàn dựng nhanh 1 màn hình</title>
<link rel="icon" href="/logo.png">
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:'Segoe UI',system-ui,-apple-system,sans-serif;background:#F4F5FB;color:#191534;line-height:1.5}
  header.qs-head{padding:14px 24px;background:#FFFFFF;border-bottom:1px solid #E1E4F2;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}
  .qs-title{font-family:'MTDisplay','Segoe UI',sans-serif;font-size:19px;font-weight:800;color:#4F1CE8}
  .qs-title span{color:#F24416}
  main.qs-main{max-width:1320px;margin:18px auto 32px;padding:0 20px;display:grid;grid-template-columns:1.2fr 0.88fr;gap:20px;align-items:start}
  @media(max-width:980px){main.qs-main{grid-template-columns:1fr}}
  .qs-panel{background:#FFFFFF;border:1px solid #E1E4F2;border-radius:18px;padding:18px 20px;box-shadow:0 8px 24px rgba(25,21,52,.04)}
  .qs-tabs{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-bottom:12px}
  @media(max-width:720px){.qs-tabs{grid-template-columns:repeat(2,1fr)}}
  button.qs-tab{padding:10px;border:1.5px solid #E1E4F2;background:#FAFBFD;color:#191534;border-radius:12px;cursor:pointer;text-align:left}
  button.qs-tab strong{display:block;font-size:13.5px;font-weight:700}
  button.qs-tab small{display:block;font-size:11.5px;color:#5E5A7D;margin-top:2px}
  button.qs-tab.active{background:linear-gradient(135deg,#4F1CE8 0%,#6628F5 100%);border-color:#4F1CE8;color:#FFFFFF}
  button.qs-tab.active small{color:rgba(255,255,255,.86)}
  .qs-sub{display:flex;gap:6px;flex-wrap:wrap;align-items:center;padding:8px 11px;background:#FAFBFD;border:1px solid #E1E4F2;border-radius:11px;margin-bottom:10px}
  button.qs-chip{padding:5px 12px;border-radius:99px;border:1px solid #C8CEE8;background:#FFFFFF;color:#191534;font-size:12.5px;font-weight:600;cursor:pointer}
  button.qs-chip.on{background:#EFEBFD;border-color:#4F1CE8;color:#4F1CE8;font-weight:700}
  textarea#qsScript{width:100%;height:265px;background:#FAFBFD;color:#191534;border:1.5px solid #E1E4F2;border-radius:12px;padding:12px 14px;font-family:'Cascadia Code',Consolas,monospace;font-size:13.5px;line-height:1.58;resize:vertical}
  .qs-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:12px;padding:12px;background:#FAFBFD;border:1px solid #E1E4F2;border-radius:12px}
  @media(max-width:680px){.qs-grid{grid-template-columns:1fr}}
  .qs-grid label{display:block;font-size:12px;font-weight:700;color:#5E5A7D;margin-bottom:4px}
  .qs-grid select,.qs-grid input[type=text]{width:100%;padding:8px 10px;border-radius:9px;border:1px solid #C8CEE8;background:#FFFFFF;color:#191534;font-size:13.5px}
  .qs-btn{padding:9px 14px;border-radius:10px;border:1px solid #C8CEE8;background:#FFFFFF;color:#191534;font-weight:600;font-size:13px;cursor:pointer}
  .qs-btn.v{background:#EFEBFD;border-color:#4F1CE8;color:#4F1CE8;font-weight:700}
  .qs-cta{padding:12px 24px;border-radius:12px;border:0;background:linear-gradient(135deg,#F24416 0%,#E02424 100%);color:#FFFFFF;font-size:15px;font-weight:700;cursor:pointer;box-shadow:0 8px 20px rgba(242,68,22,.26)}
  pre#qsLogs{background:#FAFBFD;border:1px solid #E1E4F2;border-radius:12px;padding:12px;height:215px;overflow:auto;font-family:'Cascadia Code',Consolas,monospace;font-size:12px;line-height:1.55;margin:8px 0 12px;white-space:pre-wrap}
  .qs-hist{max-height:200px;overflow:auto;border:1px solid #E1E4F2;border-radius:12px;background:#FAFBFD}
  .qs-hist a{display:flex;justify-content:space-between;padding:9px 12px;color:#191534;text-decoration:none;font-size:13px;font-weight:600;border-bottom:1px solid #E1E4F2}
  .qs-hist a:hover{background:#EFEBFD;color:#4F1CE8}
</style>
</head>
<body>
<header class="qs-head">
  <div class="qs-title">Media<span>Top</span> · Bàn dựng nhanh 1 màn hình</div>
  <small>Dành cho lúc đã có sẵn kịch bản, muốn dán vào và xuất nhanh cả 5 thể loại trên một trang</small>
</header>
<main class="qs-main">
  <section class="qs-panel">
    <div class="qs-tabs">
      <button type="button" class="qs-tab active" onclick="pickT('anime',this)"><strong>1. Anime 3D</strong><small>Hoạt hình 3D</small></button>
      <button type="button" class="qs-tab" onclick="pickT('kich_tinh',this)"><strong>2. Kịch tính</strong><small>Tổng tài / Drama</small></button>
      <button type="button" class="qs-tab" onclick="pickT('ke_chuyen',this)"><strong>3. Kể chuyện</strong><small>Người que</small></button>
      <button type="button" class="qs-tab" onclick="pickT('ve_tay',this)"><strong>4. Vẽ tay</strong><small>Bảng trắng</small></button>
      <button type="button" class="qs-tab" onclick="pickT('phim_hay',this)"><strong>5. Phim hay</strong><small>Hoạt hình 2D</small></button>
    </div>
    <div class="qs-sub"><span style="font-size:12px;font-weight:700;color:#5E5A7D">Chế độ mẫu:</span><div id="qsModes" style="display:flex;gap:6px;flex-wrap:wrap"></div></div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px">
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button type="button" class="qs-btn" onclick="loadS(curChe)">📄 Nạp kịch bản mẫu</button>
        <button type="button" class="qs-btn v" onclick="copyP()">📋 Chép câu lệnh cho ChatGPT / Claude</button>
      </div>
      <span id="qsToast" style="font-size:12.5px;font-weight:700;color:#0E8A4A"></span>
    </div>
    <textarea id="qsScript" spellcheck="false" placeholder="Dán kịch bản vào đây..."></textarea>
    <div class="qs-grid">
      <div>
        <label>Chế độ giọng</label>
        <select id="qsTts"><option value="0">Giọng tiếng Việt thật (VieNeu)</option><option value="1">Tiếng bíp (Thử nhanh vài giây)</option></select>
      </div>
      <div>
        <label>Giọng đọc chính</label>
        <select id="qsVoice">
          <option value="auto:nam">Tự động · Nam miền Bắc</option>
          <option value="auto:nu">Tự động · Nữ miền Bắc</option>
          <option value="Hải Đăng">Hải Đăng</option><option value="Quốc Tuấn">Quốc Tuấn</option>
          <option value="Minh Đức">Minh Đức</option><option value="Thiện Minh">Thiện Minh</option>
          <option value="Trúc Ly">Trúc Ly</option><option value="Ngọc Huyền">Ngọc Huyền</option>
        </select>
      </div>
      <div>
        <label>Khung hình</label>
        <select id="qsKhung"><option value="doc">Dọc 9:16 (TikTok / Reels)</option><option value="ngang">Ngang 16:9 (YouTube)</option><option value="ca_hai">Cả Dọc + Ngang</option></select>
      </div>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:14px;flex-wrap:wrap;gap:10px">
      <span style="font-size:12.5px;color:#5E5A7D">Muốn xem trước từng cảnh & gói bài đăng `.zip`, hãy chọn từng phân hệ ở cột menu bên trái.</span>
      <button type="button" id="qsGo" class="qs-cta" onclick="runQ()">🎬 Bắt đầu dựng phim</button>
    </div>
  </section>
  <section class="qs-panel">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <strong style="font-size:15.5px">Tiến trình & Kết quả</strong>
      <button type="button" class="qs-btn" onclick="navigator.clipboard.writeText(document.getElementById('qsLogs').textContent)">📋 Copy toàn bộ</button>
    </div>
    <pre id="qsLogs">Sẵn sàng.</pre>
    <div id="qsPlayerBox" style="display:none;margin-bottom:12px">
      <video id="qsVideo" controls playsinline style="width:100%;max-height:420px;background:#121024;border-radius:10px"></video>
      <div style="display:flex;gap:8px;margin-top:8px;flex-wrap:wrap">
        <a id="qsDl" download><button type="button" class="qs-btn v">⬇️ Tải video MP4</button></a>
        <a id="qsCover" download style="display:none"><button type="button" class="qs-btn">🖼️ Tải ảnh bìa JPG</button></a>
      </div>
    </div>
    <div style="font-size:12.5px;font-weight:700;color:#5E5A7D;margin-bottom:6px">Video đã dựng gần đây trên máy</div>
    <div id="qsHist" class="qs-hist"></div>
  </section>
</main>
<script>
let curT='anime', curChe='', curP='', lastV='';
async function pickT(t, el){
  curT=t; curChe='';
  document.querySelectorAll('.qs-tab').forEach(x=>x.classList.remove('active'));
  el.classList.add('active');
  await loadS('');
}
async function loadS(che){
  const r = await fetch('/api/sample/' + curT + (che ? '?che=' + encodeURIComponent(che) : ''));
  const d = await r.json();
  curChe = d.che || ''; curP = d.prompt || '';
  document.getElementById('qsScript').value = d.script || '';
  document.getElementById('qsModes').innerHTML = (d.modes||[]).map(m=>`<button type="button" class="qs-chip ${m.id===curChe?'on':''}" onclick="loadS('${m.id}')">${m.label}</button>`).join('');
}
async function copyP(){
  await navigator.clipboard.writeText(curP + '\n\nMẪU ĐỊNH DẠNG:\n```\n' + document.getElementById('qsScript').value.trim() + '\n```');
  const t = document.getElementById('qsToast'); t.textContent = '✓ Đã chép câu lệnh!'; setTimeout(()=>t.textContent='', 3000);
}
async function runQ(){
  const r = await fetch('/api/render', {method:'POST', headers:{'content-type':'application/json'}, body:JSON.stringify({
    loai: curT, che: curChe, script: document.getElementById('qsScript').value,
    fake_tts: document.getElementById('qsTts').value === '1',
    voice: document.getElementById('qsVoice').value, khung: document.getElementById('qsKhung').value
  })});
  if(!r.ok){ const e = await r.json(); alert(e.detail || e.error || 'Lỗi'); return; }
  lastV = ''; pollQ();
}
function showV(path, cover){
  document.getElementById('qsPlayerBox').style.display='block';
  const v = document.getElementById('qsVideo'), dl = document.getElementById('qsDl'), c = document.getElementById('qsCover');
  v.src = '/media/' + path; dl.href = '/media/' + path;
  if(cover){ v.poster = '/media/' + cover; c.href = '/media/' + cover; c.style.display='inline-block'; }
  else { v.removeAttribute('poster'); c.style.display='none'; }
}
async function pollQ(){
  try{
    const d = await (await fetch('/api/status')).json();
    const b = document.getElementById('qsGo');
    b.disabled = d.running; b.textContent = d.running ? '⏳ Đang dựng phim...' : '🎬 Bắt đầu dựng phim';
    if(d.logs && d.logs.length){ const p = document.getElementById('qsLogs'); p.textContent = d.logs.join('\n'); p.scrollTop = p.scrollHeight; }
    if(d.last_video && d.last_video !== lastV){ lastV = d.last_video; showV(d.last_video, d.last_cover || ''); }
    document.getElementById('qsHist').innerHTML = (d.history||[]).map(x=>`<a href="#" onclick="showV('${x.path}','${x.cover||''}');return false"><span>🎞️ ${x.name}</span><span style="color:#5E5A7D;font-size:11.5px">${x.folder}</span></a>`).join('') || '<div style="padding:12px;font-size:12.5px;color:#5E5A7D">Chưa có video nào.</div>';
  }catch{}
}
loadS(''); pollQ(); setInterval(pollQ, 1600);
</script>
</body>
</html>"""
