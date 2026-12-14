"""Mức 2 ① Sổ nhắc việc: thêm / xong / hẹn / bỏ / xem + danh sách đến hạn. Dùng chung cho móc và tools/muc2.py."""
import calendar
import difflib
from datetime import date, timedelta

from _chung import (dmy, doc_so_viec, ghi_json, hom_nay, khoa, khong_dau, p, tao_id, THU)

TOI_DA_NGAY = 366


class LoiSo(Exception):
    """Lỗi người dùng/Claude gõ sai — in ra 1 dòng, mã thoát 1."""


def _ngay(s):
    try:
        return date.fromisoformat(s)
    except (TypeError, ValueError):
        raise LoiSo(f'Ngày "{s}" sai dạng — cần YYYY-MM-DD, vd {hom_nay().isoformat()}')


def _kiem_ngay(d):
    h = hom_nay()
    if d < h:
        raise LoiSo(f'Ngày {d.isoformat()} đã qua (hôm nay {h.isoformat()}).')
    if d > h + timedelta(days=TOI_DA_NGAY):
        raise LoiSo(f'Ngày {d.isoformat()} xa quá {TOI_DA_NGAY} ngày — chọn ngày gần hơn.')


def _lap(s, han):
    if not s:
        return None
    s = s.strip().lower()
    if s in ('tuan', 'tuần', 'week', 'weekly'):
        return {'thu': han.weekday()}
    if s in ('thang', 'tháng', 'month', 'monthly'):
        return {'ngay_thang': min(han.day, 28)}
    so = s.replace('ngay', '').replace('ngày', '').replace('days', '').replace('day', '').strip()
    if so.isdigit() and 1 <= int(so) <= 366:
        return {'ngay': int(so)}
    raise LoiSo(f'--lap "{s}" không hiểu — dùng: tuan · thang · <N>ngay (vd 3ngay)')


def _cong_thang(d, ngay_thang):
    y, m = (d.year + 1, 1) if d.month == 12 else (d.year, d.month + 1)
    return date(y, m, min(int(ngay_thang), calendar.monthrange(y, m)[1], 28))


def ky_sau(v, sau_ngay):
    """Hạn kế tiếp của việc lặp, luôn > sau_ngay (bỏ qua các kỳ đã lỡ)."""
    lap = v.get('lap') or {}
    d = date.fromisoformat(v['han'])
    for _ in range(2000):
        if 'ngay' in lap:
            d = d + timedelta(days=max(1, int(lap['ngay'])))
        elif 'thu' in lap:
            d = d + timedelta(days=7)
        elif 'ngay_thang' in lap:
            d = _cong_thang(d, lap['ngay_thang'])
        else:
            return None
        if d > sau_ngay:
            return d
    return None


def mo_ta_lap(lap):
    if not lap:
        return ''
    if 'ngay' in lap:
        return f'lặp mỗi {lap["ngay"]} ngày'
    if 'thu' in lap:
        return f'lặp mỗi {THU[int(lap["thu"]) % 7]}'
    if 'ngay_thang' in lap:
        return f'lặp ngày {lap["ngay_thang"]} hằng tháng'
    return ''


def _luu(ds):
    ghi_json(p('so_viec.json'), ds)


def _doc_hoac_loi():
    ds, loi = doc_so_viec()
    if loi:
        raise LoiSo(f'{loi} bị lỗi — chạy "sua" trước.')
    return ds


def tim(ds, khoa_tim):
    """Tìm theo id đúng, rồi theo chữ (không dấu) nằm trong tên/id, rồi gần đúng. Nhiều kết quả → LoiSo."""
    for v in ds:
        if v.get('id') == khoa_tim:
            return v
    k = khong_dau(khoa_tim).strip()
    hits = [v for v in ds if k and (k in khong_dau(v['ten']) or k in v.get('id', ''))]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        raise LoiSo('Khớp nhiều việc: ' + ' · '.join(f'{v["id"]} ({v["ten"]})' for v in hits) + ' — chọn 1 id.')
    ten = {khong_dau(v['ten']): v for v in ds}
    gan = difflib.get_close_matches(k, list(ten), n=1, cutoff=0.6)
    if gan:
        return ten[gan[0]]
    raise LoiSo(f'Không thấy việc "{khoa_tim}" trong sổ. Xem sổ: viec xem')


def them(ten, han_s, lap_s=None):
    ten = ' '.join(str(ten).split())
    if not ten:
        raise LoiSo('Tên việc trống.')
    han = _ngay(han_s)
    _kiem_ngay(han)
    lap = _lap(lap_s, han)
    with khoa('so_viec'):
        ds = _doc_hoac_loi()
        v = {'id': tao_id(ten, {x.get('id') for x in ds}), 'ten': ten, 'han': han.isoformat(), 'lap': lap,
             'tao': hom_nay().isoformat(), 'lan_cuoi': None}
        ds.append(v)
        _luu(ds)
    them_lap = (', ' + mo_ta_lap(lap)) if lap else ''
    return f'Đã ghi sổ: "{ten}" — {THU[han.weekday()]} {dmy(han)}{them_lap} (mã: {v["id"]})'


def xong(khoa_tim):
    with khoa('so_viec'):
        ds = _doc_hoac_loi()
        v = tim(ds, khoa_tim)
        h = hom_nay()
        if v.get('lap'):
            moi = ky_sau(v, max(h, date.fromisoformat(v['han']) - timedelta(days=1)))
            if moi is None:
                raise LoiSo('Không tính được kỳ sau — sửa bằng: viec hen <id> YYYY-MM-DD')
            v['han'], v['lan_cuoi'] = moi.isoformat(), h.isoformat()
            _luu(ds)
            return f'Xong "{v["ten"]}". Lần tới: {THU[moi.weekday()]} {dmy(moi)}.'
        ds.remove(v)
        _luu(ds)
        return f'Xong "{v["ten"]}" — đã gạch khỏi sổ.'


def hen(khoa_tim, han_s):
    han = _ngay(han_s)
    _kiem_ngay(han)
    with khoa('so_viec'):
        ds = _doc_hoac_loi()
        v = tim(ds, khoa_tim)
        v['han'] = han.isoformat()
        _luu(ds)
    return f'Đã dời "{v["ten"]}" sang {THU[han.weekday()]} {dmy(han)}.'


def bo(khoa_tim):
    with khoa('so_viec'):
        ds = _doc_hoac_loi()
        v = tim(ds, khoa_tim)
        ds.remove(v)
        _luu(ds)
    return f'Đã bỏ "{v["ten"]}" khỏi sổ.'


def xem():
    ds = _doc_hoac_loi()
    if not ds:
        return 'Sổ việc trống.'
    h = hom_nay()
    dong = []
    for v in sorted(ds, key=lambda x: x['han']):
        d = date.fromisoformat(v['han'])
        tre = ' ⚠️ trễ %d ngày' % (h - d).days if d < h else (' 🔔 hôm nay' if d == h else '')
        lap = (' · ' + mo_ta_lap(v.get('lap'))) if v.get('lap') else ''
        dong.append(f'- {dmy(d)} {v["ten"]}{lap}{tre}  (mã: {v["id"]})')
    return '\n'.join(dong)


def den_han(ds, ngay=None):
    """Việc có hạn ≤ ngay, cũ nhất trước."""
    h = ngay or hom_nay()
    return sorted((v for v in ds if date.fromisoformat(v['han']) <= h), key=lambda x: x['han'])


def nhan_han(v, h=None):
    h = h or hom_nay()
    d = date.fromisoformat(v['han'])
    if d < h:
        return f'{v["ten"]} (trễ {(h - d).days} ngày)'
    return f'{v["ten"]} (hạn {dmy(d)})'


def vao_mai(ds, ngay):
    mai = ngay + timedelta(days=1)
    return [v for v in ds if v['han'] == mai.isoformat()]


__all__ = ['LoiSo', 'them', 'xong', 'hen', 'bo', 'xem', 'den_han', 'nhan_han', 'vao_mai', 'ky_sau']
