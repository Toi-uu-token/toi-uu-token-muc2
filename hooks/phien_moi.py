#!/usr/bin/env python3
"""Mức 2 — móc SessionStart (startup|resume|clear). 0 token model; không có gì để báo → 0 byte.

Gom 4 phần vào 1 khối ≤15 dòng (không tính bàn giao riêng của bếp):
  ⑥ nhiều làn (nếu bật) · ③ chế độ điện thoại (nếu bật) · ① việc đến hạn trong sổ · ④ tổng kết ngày (1 lần/ngày).
  Kèm (ngoài trần 15 dòng): tin cảm ơn ngày thứ 7 — 1 lần duy nhất (_ngay7.py).
Không bao giờ chặn, lỗi gì cũng thoát 0. Tắt: TOI_UU_TOKEN_OFF=1 · TOI_UU_TOKEN_NO_MUC2=1 · từng phần xem README.
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _chung import (bat, bay_gio, canh_bao_hong, doc_cai_dat, doc_so_viec, doc_su_kien, in_ngu_canh, lenh,  # noqa: E402
                    tat_het, vi)

TOI_DA_DONG = 15
TOI_DA_VIEC = 5
BAN_GIAO_GIO = 24


def khoi_nhieu_lan(sid, cwd, nguon):
    import _nhieu_lan as nl
    lan, dang_mo, khac, qua_tai = nl.vao_phien(sid, cwd, nguon)
    dong = [vi(f'[Mức 2 · nhiều làn] Cửa sổ này = {nl.ten_bep(lan)} (đang mở: {", ".join(nl.ten_bep(x) for x in dang_mo)}). '
               f'Bàn giao của cửa sổ này ghi vào {nl.file_ban_giao(lan)}, KHÔNG ghi HANDOFF.md (file chung mọi cửa sổ). '
               f'Máy tự chặn sửa file bếp khác đang giữ.',
               f'[Level 2 · lanes] This window = {nl.ten_bep(lan)} (open: {", ".join(nl.ten_bep(x) for x in dang_mo)}). '
               f'Write this window\'s handoff to {nl.file_ban_giao(lan)}, NOT HANDOFF.md (shared by all windows).')]
    if khac:
        ds = [f'{os.path.basename(f)} ({nl.ten_bep(l)})' for f, l in list(khac.items())[:5]]
        dong.append(vi('File bếp khác đang giữ — đừng sửa: ', 'Files held by other windows — do not edit: ')
                    + ', '.join(ds) + (f' (+{len(khac) - 5})' if len(khac) > 5 else ''))
    if qua_tai:
        dong.append(vi(f'⚠️ Đang mở {len(dang_mo)} cửa sổ: quá {nl.TOI_DA} dễ rối, token tăng theo số cửa sổ — '
                       'nhắc người dùng đóng bớt.',
                       f'⚠️ {len(dang_mo)} windows open: more than {nl.TOI_DA} gets confusing and multiplies token use.'))
    ban_giao = None
    if nguon in ('startup', 'clear'):
        f = os.path.join(cwd, nl.file_ban_giao(lan))
        try:
            tuoi = (bay_gio() - datetime.fromtimestamp(os.path.getmtime(f))).total_seconds()
            if 0 <= tuoi < BAN_GIAO_GIO * 3600:
                with open(f, encoding='utf-8', errors='replace') as fh:
                    noi_dung = '\n'.join(fh.read().splitlines()[:20])
                ban_giao = (f'[Mức 2 · nhiều làn] Bàn giao riêng của {nl.ten_bep(lan)} ({f}, viết {int(tuoi // 60)} '
                            f'phút trước):\n{noi_dung}\n=> Người dùng gõ "tiếp" → làm ngay bước tiếp ở trên, không hỏi lại.')
        except OSError:
            pass
    return dong, lan, ban_giao


def khoi_dien_thoai():
    return [vi('[Mức 2 · điện thoại] Người dùng điều khiển từ điện thoại (Remote Control). Tự chạy lệnh, đừng bảo họ gõ '
               'hay bấm phím trên máy tính. File họ cần xem → gửi lên điện thoại bằng công cụ gửi file (SendUserFile) '
               'nếu phiên có; không có → lưu vào thư mục đang làm và nói tên file.',
               '[Level 2 · phone] The user drives this session from their phone (Remote Control). Run commands '
               'yourself; never ask them to type or press keys on the computer. Send files with SendUserFile if '
               'available, else save in the working folder and give the file name.'),
            vi('Việc bắt buộc ngồi máy → ghi "CẦN MÁY TÍNH" và nói rõ vì sao.',
               'If a step truly needs the computer → write "CẦN MÁY TÍNH" (needs computer) and say why.')]


def khoi_so_viec(ds):
    from _so_viec import den_han, nhan_han
    toi = den_han(ds)
    if not toi:
        return [], 0
    hien = toi[:TOI_DA_VIEC]
    dong1 = vi('[Mức 2 · sổ việc] 🔔 Đến hạn: ', '[Level 2 · reminders] 🔔 Due: ') + ' · '.join(nhan_han(v) for v in hien)
    if len(toi) > TOI_DA_VIEC:
        dong1 += vi(f' (+{len(toi) - TOI_DA_VIEC} việc nữa — nói "xem sổ")', f' (+{len(toi) - TOI_DA_VIEC} more)')
    ma = ', '.join(v['id'] for v in hien)
    dong2 = vi(f'Chép dòng trên cho người dùng ở câu trả lời đầu. Xong việc nào → {lenh()} viec xong <mã> '
               f'(mã: {ma}) · dời ngày → viec hen <mã> YYYY-MM-DD.',
               f'Copy the line above to the user in your first reply. Done → {lenh()} viec xong <id> (ids: {ma}).')
    return [dong1, dong2], len(toi)


def main():
    if tat_het():
        return
    ev = doc_su_kien()
    nguon = ev.get('source') or 'startup'
    sid = ev.get('session_id') or ''
    cwd = ev.get('cwd') or os.getcwd()
    c, loi_cd = doc_cai_dat()
    dong, bao, sau = [], [], []
    if loi_cd:
        w = canh_bao_hong(loi_cd)
        if w:
            dong.append(w)
            bao.append(w)

    if bat(c, 'nhieu-lan') and sid:
        try:
            d, lan, ban_giao = khoi_nhieu_lan(sid, cwd, nguon)
            dong += d
            bao.append(vi(f'cửa sổ này là Bếp {lan.split("-")[-1]}', f'this window is lane {lan.split("-")[-1]}'))
            if ban_giao:
                sau.append(ban_giao)
        except Exception:
            pass

    if bat(c, 'dien-thoai'):
        dong += khoi_dien_thoai()

    if bat(c, 'so-viec'):
        ds, loi = doc_so_viec()
        if loi:
            w = canh_bao_hong(loi, moi_phien=True)
            dong.append(w)
            bao.append(w)
        d, n = khoi_so_viec(ds)
        if d:
            dong += d
            bao.append(vi(f'{n} việc đến hạn', f'{n} reminder(s) due'))

    if bat(c, 'tong-ket'):
        import _tong_ket as tk
        ngay, nhan = tk.can_in(c.get('gio_tong_ket'))
        con = TOI_DA_DONG - len(dong) - 1
        if ngay is not None and con >= 4:
            khoi, data = tk.dung(ngay, nhan, toi_da_dong=con)
            if khoi:
                tk.luu(data)
                tk.danh_dau_da_in(ngay)
                dong += [tk.dau_khoi()] + khoi
                bao.append(vi('tổng kết ' + (nhan or 'hôm nay').strip(), 'daily summary'))
            elif nhan:  # hôm qua không có phiên nào → khỏi soát lại lần sau
                tk.danh_dau_da_in(ngay)

    try:
        import _ngay7
        n7 = _ngay7.can_hien(nguon)
        if n7:
            sau.append(n7)
    except Exception:
        pass

    dong = dong[:TOI_DA_DONG]
    if not dong and not sau:
        return
    thong_bao = None
    if bao:
        thong_bao = vi('Mức 2: ' + ' · '.join(bao) + ' — Claude sẽ báo ở câu trả lời đầu.',
                       'Level 2: ' + ' · '.join(bao) + ' — Claude will report in its first reply.')
    in_ngu_canh('SessionStart', '\n'.join(dong + sau), thong_bao)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
