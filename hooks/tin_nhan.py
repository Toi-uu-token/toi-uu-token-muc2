#!/usr/bin/env python3
"""Mức 2 — móc UserPromptSubmit. Chỉ NHẮC Claude (thêm ngữ cảnh), không bao giờ chặn tin của người dùng.

  ④ Tin kiểu "1B 2A" + có tổng kết ≤3 ngày còn câu hỏi → chỉ Claude làm từng câu.
  ① Tin có "nhắc tôi / hẹn ngày / remind me" → 1 dòng: tính ngày rồi ghi sổ.
  ② Tin dài ≥150 ký tự (TOI_UU_TOKEN_RESTATE_CHARS) → khối "hỏi gom" 4 dòng (đầu việc CHỈ hỏi câu không quay lại
     được; câu làm lại được → tự chọn + ghi cho tổng kết; mở đầu bằng 3 dòng ⚡ ✂️ ⚖️; ghi việc xong/dở).
  ⑤ Tin có "từ nay / từ giờ / lần sau / luôn luôn / from now on / always" → 1 dòng: ghi luật vào CLAUDE.md
     CHUNG (~/.claude) để mọi dự án cùng theo, không chỉ dự án đang mở.
Tin ngắn ("ok", "tiếp"), lệnh "/…", "!…", "<…" → 0 byte.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _chung import (bat, canh_bao_hong, claude_dir, doc_cai_dat, doc_su_kien, hom_nay, in_ngu_canh, khong_dau, lenh,  # noqa: E402
                    tat_het, THU)

RE_NHAC = re.compile(r'nhac (toi|minh|em|anh|chi|giup)|hen ngay|den ngay .* nhac|remind me', re.I)
RE_LUAT = re.compile(r'\b(tu nay( ve sau)?|tu gio(?! den)( tro di)?|tu bay gio|tu lan sau|lan sau (hay|nho|dung|dung co|phai)|'
                     r'luon luon|ve sau (hay|nho|dung)|from now on|always|next time|going forward)\b', re.I)


def ngan_toi_thieu():
    try:
        return int(os.environ.get('TOI_UU_TOKEN_RESTATE_CHARS', 150))
    except ValueError:
        return 150


def khoi_gom():
    L = lenh()
    return '\n'.join([
        '[Mức 2 · hỏi gom] Việc nhiều bước: mở đầu bằng 3 dòng ⚡ Vật lý (số đo trên 1 việc) · ✂️ Tối giản (bỏ gì) · '
        '⚖️ 80/20 (nút thắt + 20% việc gỡ nó), rồi chạy tới đích. Câu hỏi thường → bỏ qua khối này.',
        'CHỈ hỏi (gom 1 lần, câu nào cũng kèm mặc định) câu KHÔNG quay lại được: xoá file · tiền · gửi ra ngoài · '
        'không làm lại được. Không có câu nào như vậy → không hỏi, làm luôn.',
        f'Câu còn lại (sai thì sửa lại được) → KHÔNG hỏi, kể cả đầu việc: tự chọn mặc định nên dùng, chạy tiếp, ghi: '
        f'{L} hoi "<câu>" "<A mặc định đã chọn>" "<B>" (tổng kết ngày đưa người dùng xem, muốn đổi thì trả lời "1B").',
        f'Xong 1 việc → {L} ghi xong|do "<tên việc ≤ 12 chữ>" (dùng cho tổng kết ngày).',
    ])


def dong_luat():
    f = os.path.join(claude_dir(), 'CLAUDE.md')
    nha = os.path.expanduser('~')
    if f.startswith(nha + os.sep):
        f = '~' + f[len(nha):]
    return (f'[Mức 2 · luật nói 1 lần] Nếu tin này dặn một thói quen dùng LÂU DÀI (vd "từ nay trả lời ngắn"): ghi 1 dòng '
            f'có ngày vào {f}, mục "## Luật bạn dặn (Mức 2)" (tạo mục nếu chưa có; trùng ý thì sửa dòng cũ) — file này '
            'áp cho MỌI dự án. Luật chỉ đúng cho dự án đang mở → ghi CLAUDE.md của dự án. Báo lại 1 dòng "Đã ghi luật: …". '
            'Không phải dặn luật → bỏ qua dòng này.')


def dong_nhac():
    h = hom_nay()
    return (f'[Mức 2 · sổ việc] Người dùng muốn được nhắc theo ngày. Hôm nay {THU[h.weekday()]} {h.isoformat()}. '
            f'Tự tính ngày ra YYYY-MM-DD rồi ghi: {lenh()} viec them "<tên ngắn>" YYYY-MM-DD [--lap tuan|thang|<N>ngay]; '
            'báo lại 1 dòng "Đã ghi sổ: …". Tới hạn, máy tự nhắc khi mở Claude.')


def main():
    if tat_het():
        return
    ev = doc_su_kien()
    tin = (ev.get('prompt') or '').strip()
    if not tin or tin.startswith(('/', '<', '!')) or '<task-notification' in tin[:200]:
        return
    c, loi_cd = doc_cai_dat()
    out = []
    if bat(c, 'tong-ket'):
        import _tong_ket as tk
        muc = tk.tach_tra_loi(tin)
        if muc:
            h = tk.huong_dan_tra_loi(muc)
            if h:
                out.append(h)
    if not out:
        rieng = re.sub(r'<pasted_content.*?</pasted_content>', '', tin, flags=re.S).strip()
        kd = khong_dau(rieng)
        if bat(c, 'so-viec') and RE_NHAC.search(kd):
            out.append(dong_nhac())
        if bat(c, 'luat') and RE_LUAT.search(kd):
            out.append(dong_luat())
        if bat(c, 'gom') and len(rieng) >= ngan_toi_thieu():
            out.append(khoi_gom())
    if out and loi_cd:
        w = canh_bao_hong(loi_cd)
        if w:
            out.append(w)
    if out:
        in_ngu_canh('UserPromptSubmit', '\n'.join(out))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
