"""Mức 2 ⑤ (tuỳ chọn, mặc định TẮT) Nhiều làn: 2–5 cửa sổ Claude cùng lúc, mỗi cửa sổ 1 "bếp".

Sổ `nhieu_lan.json`:
  phien     {session_id: {lan, cwd, luc}}        cửa sổ nào là bếp nào, lần cuối hoạt động
  khoa      {đường dẫn file: {phien, lan, luc}}  file đang do bếp nào giữ
  cho_clear {cwd: {lan, luc}}                    bếp vừa /clear → phiên mới cùng thư mục nhận lại đúng bếp đó
Bếp "còn sống" nếu hoạt động trong SONG_GIO giờ; giữ file hết hạn sau GIU_PHUT phút không sửa gì
(TOI_UU_TOKEN_LAN_PHUT, mặc định 30).
"""
import json
import os
from datetime import datetime, timedelta

from _chung import bay_gio, ghi_json, khoa, p

SONG_GIO = 12
TOI_DA = 5
CHO_CLEAR_PHUT = 10


def giu_phut():
    try:
        return max(1, int(os.environ.get('TOI_UU_TOKEN_LAN_PHUT', '30')))
    except ValueError:
        return 30


def ten_bep(lan):
    return 'Bếp ' + lan.split('-')[-1]


def file_ban_giao(lan):
    return f'HANDOFF-{lan}.md'


def _doc():
    try:
        with open(p('nhieu_lan.json'), encoding='utf-8') as f:
            d = json.load(f)
        if not isinstance(d, dict):
            raise ValueError
    except Exception:
        d = {}
    for k in ('phien', 'khoa', 'cho_clear'):
        if not isinstance(d.get(k), dict):
            d[k] = {}
    return d


def _tuoi(luc):
    try:
        return bay_gio() - datetime.fromisoformat(luc)
    except (TypeError, ValueError):
        return timedelta(days=999)


def _don(d):
    """Bỏ phiên chết, khoá của phiên chết/hết hạn, cho_clear quá cũ."""
    song = {s: v for s, v in d['phien'].items() if _tuoi(v.get('luc')) < timedelta(hours=SONG_GIO)}
    d['phien'] = song
    han = timedelta(minutes=giu_phut())
    d['khoa'] = {f: k for f, k in d['khoa'].items()
                 if k.get('phien') in song and _tuoi(song[k['phien']].get('luc')) < han}
    d['cho_clear'] = {c: v for c, v in d['cho_clear'].items() if _tuoi(v.get('luc')) < timedelta(minutes=CHO_CLEAR_PHUT)}
    return d


def vao_phien(sid, cwd, nguon):
    """SessionStart: nhận bếp cho cửa sổ này. -> (lan, danh sách bếp đang mở, khoá của bếp khác, quá tải?)"""
    now = bay_gio().isoformat(timespec='seconds')
    with khoa('nhieu_lan'):
        d = _don(_doc())
        if sid in d['phien']:
            lan = d['phien'][sid]['lan']
        elif nguon == 'clear' and cwd in d['cho_clear']:
            lan = d['cho_clear'].pop(cwd)['lan']
        else:
            dang = {v['lan'] for v in d['phien'].values()}
            i = 1
            while f'bep-{i}' in dang:
                i += 1
            lan = f'bep-{i}'
        d['phien'][sid] = {'lan': lan, 'cwd': cwd, 'luc': now}
        ghi_json(p('nhieu_lan.json'), d)
    dang_mo = sorted({v['lan'] for v in d['phien'].values()}, key=lambda x: int(x.split('-')[-1]))
    khac = {f: k['lan'] for f, k in d['khoa'].items() if k.get('phien') != sid}
    return lan, dang_mo, khac, len(dang_mo) > TOI_DA


def giu_file(sid, path):
    """PreToolUse sửa file: -> None (được sửa, đã ghi giữ) hoặc dict khoá của bếp khác đang giữ."""
    now = bay_gio().isoformat(timespec='seconds')
    path = os.path.realpath(path)
    with khoa('nhieu_lan'):
        d = _don(_doc())
        k = d['khoa'].get(path)
        if k and k.get('phien') != sid:
            return dict(k)
        lan = (d['phien'].get(sid) or {}).get('lan')
        if not lan:  # phiên mở trước khi bật nhiều làn → nhận bếp luôn
            dang = {v['lan'] for v in d['phien'].values()}
            i = 1
            while f'bep-{i}' in dang:
                i += 1
            lan = f'bep-{i}'
            d['phien'][sid] = {'lan': lan, 'cwd': os.path.dirname(path), 'luc': now}
        d['phien'][sid]['luc'] = now
        d['khoa'][path] = {'phien': sid, 'lan': lan, 'luc': now}
        ghi_json(p('nhieu_lan.json'), d)
    return None


def het_phien(sid, ly_do):
    """SessionEnd: nhả mọi file của cửa sổ này; /clear → giữ chỗ bếp cho phiên mới cùng thư mục."""
    with khoa('nhieu_lan'):
        d = _doc()
        v = d['phien'].pop(sid, None)
        d['khoa'] = {f: k for f, k in d['khoa'].items() if k.get('phien') != sid}
        if v and ly_do == 'clear':
            d['cho_clear'][v.get('cwd') or ''] = {'lan': v['lan'], 'luc': bay_gio().isoformat(timespec='seconds')}
        ghi_json(p('nhieu_lan.json'), _don(d))
    return v


def tha(path=None, sid=None, het=False):
    """Lệnh tay: nhả 1 file (của bất kỳ bếp nào) hoặc mọi file của 1 phiên/toàn bộ. -> số file đã nhả."""
    with khoa('nhieu_lan'):
        d = _doc()
        truoc = len(d['khoa'])
        if het and not sid:
            d['khoa'] = {}
        elif sid:
            d['khoa'] = {f: k for f, k in d['khoa'].items() if k.get('phien') != sid}
        elif path:
            d['khoa'].pop(os.path.realpath(path), None)
        ghi_json(p('nhieu_lan.json'), d)
        return truoc - len(d['khoa'])


def xem():
    d = _don(_doc())
    if not d['phien'] and not d['khoa']:
        return 'Chưa có cửa sổ nào đang mở ở chế độ nhiều làn.'
    dong = []
    for s, v in sorted(d['phien'].items(), key=lambda x: int(x[1]['lan'].split('-')[-1])):
        files = [f for f, k in d['khoa'].items() if k.get('phien') == s]
        dong.append(f'- {ten_bep(v["lan"])} · thư mục {v.get("cwd")} · giữ {len(files)} file'
                    + (': ' + ', '.join(os.path.basename(f) for f in files[:5]) if files else ''))
    return '\n'.join(dong)
