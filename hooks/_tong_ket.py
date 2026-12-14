"""Mức 2 ④ Tổng kết 1 tin/ngày (+ ② câu chờ quyết, nhật ký xong/dở). Máy tự gom, 0 token model."""
import glob
import json
import os
import re
from datetime import datetime, timedelta

from _chung import (COT_CHO, COT_NK, claude_dir, dem_claude, dmy, doc_so_viec, doc_trang_thai, doc_tsv, ghi_json, ghi_tsv,
                    hom_nay, khoa, lenh, p, bay_gio, vi)
from _so_viec import vao_mai

TOI_DA_CAU = 4
DAU_DOC = 262_144  # chỉ đọc phần đầu transcript để lấy câu đầu người dùng gõ


def _ngay_cua(luc):
    try:
        return datetime.fromisoformat(luc).date()
    except ValueError:
        return None


def _gon(ds, toi_da=5, rong=70):
    """'a · b · c (+2)' gói trong ~rong*2 ký tự."""
    if not ds:
        return ''
    hien = ds[:toi_da]
    s = ' · '.join(x if len(x) <= rong else x[:rong - 1] + '…' for x in hien)
    if len(ds) > toi_da:
        s += f' (+{len(ds) - toi_da})'
    return s


def phien_trong_ngay(ngay, toi_da=5):
    """Dự phòng khi nhật ký trống: câu đầu người dùng gõ ở các phiên có sửa trong `ngay` (tối đa 5)."""
    out = []
    files = []
    for f in glob.glob(os.path.join(claude_dir(), 'projects', '*', '*.jsonl')):
        try:
            mt = datetime.fromtimestamp(os.path.getmtime(f))
        except OSError:
            continue
        if mt.date() == ngay:
            files.append((mt, f))
    for _, f in sorted(files):
        cau = _cau_dau(f)
        if cau and cau not in out:
            out.append(cau)
        if len(out) >= toi_da:
            break
    return out, len(files)


def _cau_dau(path):
    try:
        with open(path, 'rb') as fh:
            lines = fh.read(DAU_DOC).decode('utf-8', 'ignore').splitlines()
    except OSError:
        return None
    for line in lines:
        if '"user"' not in line:
            continue
        try:
            o = json.loads(line)
        except ValueError:
            continue
        if o.get('type') != 'user' or o.get('isMeta'):
            continue
        c = (o.get('message') or {}).get('content')
        if isinstance(c, list):
            c = ' '.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text')
        if not isinstance(c, str):
            continue
        c = ' '.join(c.split())
        if not c or c.startswith(('<', '/', '!', 'Caveat:')):
            continue
        return c[:60] + ('…' if len(c) > 60 else '')
    return None


def dong_may():
    """'🖥 Đang mở X việc Claude · máy bạn hợp N' (N từ may.json do lệnh `may` ghi). Thiếu số → None. 0 token."""
    try:
        n = int(json.load(open(p('may.json'), encoding='utf-8'))['n'])
    except Exception:
        return None
    x = dem_claude()
    if not isinstance(x, int):
        return None
    s = vi(f'🖥 Đang mở {x} việc Claude · máy bạn hợp {n}', f'🖥 {x} Claude jobs open · your machine fits {n}')
    if x > n:
        s += vi(f' → đóng bớt {x - n} cho đỡ treo máy, đỡ hết lượt sớm', f' → close {x - n} to avoid lag and early limits')
    return s


def cau_cho():
    """Câu đang chờ người dùng quyết, cũ trước."""
    rows, _ = doc_tsv('cho_quyet.tsv', COT_CHO)
    return [r for r in rows if r.get('trang_thai') == 'cho']


def dung(ngay, nhan='', toi_da_dong=15):
    """-> (khối chữ cho người dùng: list dòng, dữ liệu json) hoặc (None, None) nếu ngày đó không có phiên nào."""
    nk, loi = doc_tsv('nhat_ky.tsv', COT_NK)
    nk_ngay = [r for r in nk if _ngay_cua(r['luc']) == ngay]
    cho = cau_cho()
    cho_moi = [r for r in cho if _ngay_cua(r['luc']) == ngay]
    phien, so_file = ([], 0) if nk_ngay else phien_trong_ngay(ngay)
    if not nk_ngay and not cho_moi and not so_file:
        return None, None
    # mỗi việc lấy trạng thái MỚI NHẤT trong ngày (dở sáng, xong chiều → chỉ hiện ở Xong)
    cuoi = {}
    for r in sorted(nk_ngay, key=lambda x: x['luc']):
        cuoi[r['viec'].strip().lower()] = r
    xong = [r['viec'] for r in cuoi.values() if r['trang_thai'] == 'xong']
    do = [r['viec'] for r in cuoi.values() if r['trang_thai'] != 'xong']
    ds_viec, _ = doc_so_viec()
    mai = [v['ten'] for v in vao_mai(ds_viec, ngay)]

    dong = [vi(f'📋 Tổng kết {nhan}{dmy(ngay)}'.replace('  ', ' '), f'📋 Summary {nhan}{dmy(ngay)}')]
    if xong:
        dong.append('✅ ' + vi('Xong: ', 'Done: ') + _gon(xong))
    if do:
        dong.append('⏳ ' + vi('Đang dở: ', 'In progress: ') + _gon(do))
    if phien:
        dong.append('🗂 ' + vi('Các phiên (chưa ghi nhật ký, máy tự gom): ',
                               'Sessions (no log yet, auto-collected): ') + _gon(phien, 5, 45))
    dm = dong_may()
    if dm:
        dong.append(dm)
    cau_json = []
    du_cho = max(1, toi_da_dong - len(dong) - 3 - (1 if mai else 0))
    hien = cho[:min(TOI_DA_CAU, du_cho)]
    if hien:
        dong.append('❓ ' + vi('Cần bạn quyết (trả lời 1 lượt, vd "1B 2A"):', 'Your call (one reply, e.g. "1B 2A"):'))
        for i, r in enumerate(hien, 1):
            dong.append(f'  {i}. {r["cau"][:70]} — A {r["A"][:40]} ({vi("đang dùng", "in use")}) · B {r["B"][:40]}')
            cau_json.append({'so': i, 'luc': r['luc'], 'thu_muc': r['thu_muc'], 'cau': r['cau'], 'A': r['A'],
                             'B': r['B']})
        if len(cho) > len(hien):
            dong.append(vi(f'  (+{len(cho) - len(hien)} câu nữa — nói "xem câu chờ")',
                           f'  (+{len(cho) - len(hien)} more — say "show pending questions")'))
    if mai:
        dong.append('📅 ' + vi('Mai: ', 'Tomorrow: ') + _gon(mai) + vi(' (sổ hẹn)', ' (reminders)'))
    if len(dong) == 1:
        dong.append(vi('Chưa ghi việc xong/dở nào.', 'Nothing logged as done/in progress.'))
    duoi = vi('(Tắt: nói "tắt tổng kết" · đổi giờ: "tổng kết lúc 20:00")',
              '(Turn off: "turn off daily summary" · change time: "summary at 20:00")')
    if loi:
        duoi += vi(f' (bỏ {loi} dòng lỗi)', f' (skipped {loi} bad line(s))')
    dong.append(duoi)
    data = {'luc': bay_gio().isoformat(timespec='seconds'), 'ngay': ngay.isoformat(), 'cau': cau_json}
    return dong[:toi_da_dong], data


def luu(data):
    ghi_json(p(f'tong_ket_{data["ngay"]}.json'), data)


def dau_khoi():
    return vi('[Mức 2 · tổng kết] Chép nguyên khối dưới cho người dùng ở câu trả lời đầu.',
              '[Level 2 · summary] Copy the block below verbatim to the user in your first reply.')


def can_in(gio_tong_ket):
    """SessionStart: -> (ngày cần in, nhãn) hoặc (None, None). Sau giờ hẹn: hôm nay; trước giờ: hôm qua nếu chưa in."""
    now = bay_gio()
    try:
        hh, mm = (int(x) for x in str(gio_tong_ket).split(':'))
    except ValueError:
        hh, mm = 21, 0
    da_in = set(doc_trang_thai().get('tong_ket_da_in') or [])
    if (now.hour, now.minute) >= (hh, mm):
        ngay, nhan = now.date(), ''
    else:
        ngay, nhan = now.date() - timedelta(days=1), vi('hôm qua ', 'yesterday ')
    if ngay.isoformat() in da_in:
        return None, None
    return ngay, nhan


def danh_dau_da_in(ngay):
    with khoa('trang_thai'):
        t = doc_trang_thai()
        ds = sorted(set(t.get('tong_ket_da_in') or []) | {ngay.isoformat()})[-14:]
        t['tong_ket_da_in'] = ds
        ghi_json(p('trang_thai.json'), t)


def tong_ket_moi_nhat():
    fs = sorted(glob.glob(p('tong_ket_*.json')))
    for f in reversed(fs):
        try:
            with open(f, encoding='utf-8') as fh:
                d = json.load(fh)
            if isinstance(d, dict) and isinstance(d.get('cau'), list):
                return f, d
        except Exception:
            continue
    return None, None


RE_TRA_LOI = re.compile(r'^\s*(\d{1,2}\s*[A-Za-z]\s*[,;.]?\s*)+$')


def tach_tra_loi(s):
    """'1B, 2a' -> [(1,'B'), (2,'A')]; không phải dạng trả lời → []."""
    if not RE_TRA_LOI.match(s or ''):
        return []
    return [(int(a), b.upper()) for a, b in re.findall(r'(\d{1,2})\s*([A-Za-z])', s)]


def da_tra(muc):
    """muc: list (so, chon|None). Đánh dấu câu trong tổng kết mới nhất là đã trả lời. -> list dòng báo."""
    f, d = tong_ket_moi_nhat()
    if not d:
        return ['Chưa có tổng kết nào có câu hỏi.']
    theo_so = {c.get('so'): c for c in d['cau']}
    bao = []
    with khoa('cho_quyet.tsv'):
        rows, _ = doc_tsv('cho_quyet.tsv', COT_CHO)
        for so, chon in muc:
            c = theo_so.get(so)
            if not c:
                bao.append(f'Câu {so}: không có trong tổng kết {d.get("ngay")}.')
                continue
            hit = [r for r in rows if r['luc'] == c['luc'] and r['cau'] == c['cau']]
            for r in hit:
                r['trang_thai'] = 'da_tra'
                if chon in ('A', 'B'):
                    r['da_chon'] = chon
            bao.append(f'Câu {so} ({c["cau"][:40]}): đã ghi {"chọn " + chon if chon else "đã trả lời"}.' if hit
                       else f'Câu {so}: đã trả lời từ trước.')
        ghi_tsv('cho_quyet.tsv', COT_CHO, rows)
    return bao


def huong_dan_tra_loi(muc):
    """UserPromptSubmit với tin kiểu '1B 2A': hướng dẫn Claude từng câu. None nếu không có tổng kết nào để trả lời."""
    f, d = tong_ket_moi_nhat()
    if not d or not d.get('cau'):
        return None
    try:
        tuoi = bay_gio() - datetime.fromisoformat(d['luc'])
    except (KeyError, ValueError):
        return None
    if tuoi > timedelta(days=3):
        return None
    theo_so = {c.get('so'): c for c in d['cau']}
    L = lenh()
    dong = [f'[Mức 2 · trả lời tổng kết] Nếu tin này trả lời câu hỏi trong TỔNG KẾT NGÀY {d.get("ngay")} '
            f'(không phải câu bạn vừa hỏi trong phiên này), làm theo từng câu:']
    for so, chon in muc:
        c = theo_so.get(so)
        if not c:
            dong.append(f'  {so}{chon}: tổng kết không có câu {so} → hỏi lại người dùng 1 câu.')
        elif chon == 'A':
            dong.append(f'  {so}A: "{c["cau"][:50]}" → giữ mặc định, không sửa gì; chạy: {L} da-tra {so}A')
        elif chon == 'B':
            dong.append(f'  {so}B: "{c["cau"][:50]}" → đổi sang B "{c["B"][:50]}" trong thư mục {c["thu_muc"]}; '
                        f'xong chạy: {L} da-tra {so}B')
        else:
            dong.append(f'  {so}{chon}: chỉ có A/B → hỏi lại người dùng 1 câu.')
    dong.append(f'(Chi tiết: {f})')
    return '\n'.join(dong)
