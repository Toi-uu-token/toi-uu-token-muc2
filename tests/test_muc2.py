import re
#!/usr/bin/env python3
"""Tự kiểm Mức 2 — chạy: python3 -m pytest tests -q  hoặc  python3 tests/test_muc2.py
Mọi ca dùng HOME giả + thư mục dữ liệu tạm; không đụng ~/.claude thật, không gọi mạng."""
import json
import time
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, 'hooks')
M2 = os.path.join(ROOT, 'tools', 'muc2.py')


class Nen(unittest.TestCase):
    """Môi trường sạch: HOME giả, CLAUDE_CONFIG_DIR giả, dữ liệu Mức 2 trong thư mục tạm, đồng hồ giả."""
    NOW = '2026-12-15T10:00'

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='muc2-test-')
        self.home = os.path.join(self.tmp, 'home')
        self.cfg = os.path.join(self.home, '.claude')
        self.data = os.path.join(self.cfg, 'toi-uu-token-muc2')
        self.cwd = os.path.join(self.tmp, 'du-an')
        for d in (self.cfg, self.cwd):
            os.makedirs(d)
        self.now = self.NOW
        self.them_env = {}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def env(self, **kw):
        e = {k: v for k, v in os.environ.items()
             if not k.startswith(('TOI_UU_TOKEN', 'CLAUDE')) and k not in ('HOME',)}
        e.update({'HOME': self.home, 'CLAUDE_CONFIG_DIR': self.cfg, 'TOI_UU_TOKEN_MUC2_NOW': self.now,
                  'TOI_UU_TOKEN_MUC2_DEST': os.path.join(self.home, '.toi-uu-token-muc2'),
                  'TMPDIR': self.tmp, 'PYTHONDONTWRITEBYTECODE': '1'})
        e.update(self.them_env)
        e.update(kw)
        return e

    def hook(self, ten, ev, **kw):
        r = subprocess.run([sys.executable, os.path.join(HOOKS, ten)], input=json.dumps(ev), capture_output=True,
                           text=True, env=self.env(**kw), cwd=self.cwd, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, '', r.stderr)
        return r.stdout

    def ctx(self, out):
        return json.loads(out)['hookSpecificOutput']['additionalContext'] if out else ''

    def m2(self, *args, ok=True, **kw):
        r = subprocess.run([sys.executable, M2, *args], capture_output=True, text=True, env=self.env(**kw),
                           cwd=self.cwd, timeout=20)
        if ok:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def start(self, sid='s1', source='startup', **kw):
        return self.hook('phien_moi.py', {'session_id': sid, 'source': source, 'cwd': self.cwd,
                                          'hook_event_name': 'SessionStart'}, **kw)

    def prompt(self, text, **kw):
        return self.hook('tin_nhan.py', {'session_id': 's1', 'prompt': text, 'cwd': self.cwd,
                                         'hook_event_name': 'UserPromptSubmit'}, **kw)

    def cai(self, **kv):
        os.makedirs(self.data, exist_ok=True)
        c = {'so_viec': True, 'gom_cau_hoi': True, 'dien_thoai': False, 'tong_ket': True, 'gio_tong_ket': '21:00',
             'nhieu_lan': False}
        c.update(kv)
        with open(os.path.join(self.data, 'cai_dat.json'), 'w', encoding='utf-8') as f:
            json.dump(c, f)


# ---------------------------------------------------------------- ① sổ nhắc việc
class SoViec(Nen):
    def test_them_toi_han_moi_nhac(self):
        self.cai(tong_ket=False)
        out = self.m2('viec', 'them', 'Gia hạn tên miền', '2026-12-18').stdout
        self.assertIn('Đã ghi sổ', out)
        self.assertIn('thứ Sáu 18/12', out)
        self.assertEqual(self.start(), '', 'chưa tới hạn → 0 byte')
        self.now = '2026-12-18T08:00'
        o = self.start()
        c = self.ctx(o)
        self.assertIn('🔔 Đến hạn: Gia hạn tên miền (hạn 18/12)', c)
        self.assertIn('gia-han-ten-mien', c)
        self.assertNotIn('systemMessage', json.loads(o))   # 14/12: không hiện dòng tiền tố tiếng Anh
        self.now = '2026-12-20T08:00'
        self.assertIn('(trễ 2 ngày)', self.ctx(self.start()))

    def test_xong_viec_le_gach_khoi_so(self):
        self.m2('viec', 'them', 'Gọi thợ sửa máy lạnh', '2026-12-15')
        self.assertIn('đã gạch', self.m2('viec', 'xong', 'goi tho').stdout)  # tìm không dấu
        self.assertIn('trống', self.m2('viec', 'xem').stdout)

    def test_lap_tuan_xong_sang_tuan_sau(self):
        self.m2('viec', 'them', 'Sao lưu ảnh', '2026-12-15', '--lap', 'tuan')
        self.assertIn('Lần tới: thứ Ba 22/12', self.m2('viec', 'xong', 'sao-luu-anh').stdout)
        self.assertIn('lặp mỗi thứ Ba', self.m2('viec', 'xem').stdout)

    def test_lap_thang_ngay_31(self):
        self.m2('viec', 'them', 'Đóng tiền nhà', '2026-12-31', '--lap', 'thang')
        self.now = '2026-12-31T09:00'
        self.assertIn('28/01', self.m2('viec', 'xong', 'dong-tien-nha').stdout)
        self.now = '2027-01-28T09:00'
        self.assertIn('28/02', self.m2('viec', 'xong', 'dong-tien-nha').stdout)

    def test_lap_n_ngay_bo_ky_lo(self):
        self.m2('viec', 'them', 'Tưới cây', '2026-12-15', '--lap', '3ngay')
        self.now = '2026-12-25T09:00'  # lỡ 3 kỳ → kỳ sau > hôm nay
        self.assertIn('27/12', self.m2('viec', 'xong', 'tuoi-cay').stdout)

    def test_ngay_sai_bi_tu_choi(self):
        for han in ('2026-12-01', '2028-06-01', '18/12'):
            r = self.m2('viec', 'them', 'X', han, ok=False)
            self.assertEqual(r.returncode, 1, han)
            self.assertIn('❌', r.stdout)
        self.assertEqual(self.m2('viec', 'them', 'X', '2026-12-20', '--lap', 'hoaicoi', ok=False).returncode, 1)

    def test_hen_va_bo(self):
        self.m2('viec', 'them', 'Nộp thuế', '2026-12-16')
        self.assertIn('thứ Hai 21/12', self.m2('viec', 'hen', 'nop-thue', '2026-12-21').stdout)
        self.assertIn('Đã bỏ', self.m2('viec', 'bo', 'nop-thue').stdout)

    def test_trung_ten_nhieu_ket_qua(self):
        self.m2('viec', 'them', 'Gọi mẹ', '2026-12-16')
        self.m2('viec', 'them', 'Gọi mẹ', '2026-12-17')
        r = self.m2('viec', 'xong', 'goi', ok=False)
        self.assertIn('Khớp nhiều việc', r.stdout)
        self.assertIn('goi-me-2', r.stdout)

    def test_so_hong_canh_bao_moi_phien_va_sua(self):
        os.makedirs(self.data)
        open(os.path.join(self.data, 'so_viec.json'), 'w').write(
            '[{"ten":"Tốt","han":"2026-12-15","id":"tot"}, {"ten":"Hỏng","han":"15/12"}]')
        self.cai(tong_ket=False)
        for _ in range(2):
            self.assertIn('⚠️ Mức 2: so_viec.json bị lỗi', self.ctx(self.start()))
        out = self.m2('sua').stdout
        self.assertIn('cứu được 1 việc', out)
        self.assertIn('🔔 Đến hạn: Tốt', self.ctx(self.start()))
        self.assertTrue(any(f.startswith('so_viec.json.hong-') for f in os.listdir(self.data)))

    def test_tat_so_viec(self):
        self.cai(tong_ket=False)
        self.m2('viec', 'them', 'Việc A', '2026-12-15')
        self.assertEqual(self.start(TOI_UU_TOKEN_NO_SOVIEC='1'), '')
        self.assertEqual(self.start(TOI_UU_TOKEN_OFF='1'), '')
        self.assertEqual(self.start(TOI_UU_TOKEN_NO_MUC2='1'), '')
        self.m2('cai', 'tat', 'so-viec')
        self.assertEqual(self.start(), '')

    def test_nhac_toi_trong_tin(self):
        c = self.ctx(self.prompt('Nhắc tôi gọi điện cho mẹ vào thứ Sáu nhé'))
        self.assertIn('[Mức 2 · sổ việc]', c)
        self.assertIn('thứ Ba 2026-12-15', c)
        self.assertIn('viec them', c)


# ---------------------------------------------------------------- ② hỏi gom 1 lần
class HoiGom(Nen):
    DAI = ('Tôi muốn làm lại trang bán hàng: đổi màu nút mua, thêm ô tìm kiếm, sửa phần giỏ hàng cho gọn, '
           'rồi viết thêm trang giới thiệu cửa hàng và một trang câu hỏi thường gặp cho khách mới. ') * 2

    def test_tin_dai_ra_4_dong_co_3_tu_duy(self):
        self.assertGreaterEqual(len(self.DAI), 300)
        c = self.ctx(self.prompt(self.DAI))
        self.assertEqual(len(c.splitlines()), 4)
        for k in ('⚡ Vật lý', '✂️ Tối giản', '⚖️ 80/20', 'mặc định', 'hoi "', 'ghi xong|do',
                  'KHÔNG quay lại được', 'KHÔNG hỏi, kể cả đầu việc'):
            self.assertIn(k, c)

    def test_tin_ngan_lenh_0_byte(self):
        for t in ('ok', 'tiếp', '1A 2B', '/clear', '!ls -la', '<task-notification>x</task-notification>', ''):
            self.assertEqual(self.prompt(t), '', t)

    def test_dan_noi_dung_dai_khong_tinh(self):
        t = 'sửa giúp <pasted_content>' + 'x' * 2000 + '</pasted_content>'
        self.assertEqual(self.prompt(t), '')

    def test_tat_gom(self):
        self.assertEqual(self.prompt(self.DAI, TOI_UU_TOKEN_NO_HOIGOM='1'), '')
        self.m2('cai', 'tat', 'gom')
        self.assertEqual(self.prompt(self.DAI), '')

    def test_cai_dat_hong_canh_bao_1_lan_ngay(self):
        os.makedirs(self.data)
        open(os.path.join(self.data, 'cai_dat.json'), 'w').write('{hỏng')
        self.assertIn('⚠️ Mức 2: cai_dat.json bị lỗi', self.ctx(self.prompt(self.DAI)))
        c2 = self.ctx(self.prompt(self.DAI))
        self.assertIn('[Mức 2 · hỏi gom]', c2, 'file hỏng → vẫn chạy bằng mặc định')
        self.assertNotIn('⚠️', c2)
        self.now = '2026-12-16T10:00'
        self.assertIn('⚠️', self.ctx(self.prompt(self.DAI)))
        self.assertEqual(self.m2('cai', 'bat', 'gom', ok=False).returncode, 1)
        self.assertIn('về mặc định', self.m2('sua').stdout)

    def test_ghi_cau_cho_quyet(self):
        self.m2('hoi', 'Màu nút mua?', 'Xanh lá', 'Cam')
        self.assertIn('Màu nút mua? — A Xanh lá (đang dùng) · B Cam', self.m2('cho').stdout)
        self.assertEqual(self.m2('hoi', 'Thiếu', 'A', ok=False).returncode, 1)


# ---------------------------------------------------------------- ③ điện thoại
class DienThoai(Nen):
    def stop(self, text, **ev):
        e = {'session_id': 's1', 'hook_event_name': 'Stop', 'last_assistant_message': text}
        e.update(ev)
        return self.hook('dung_lai.py', e)

    def test_tat_mac_dinh(self):
        self.assertEqual(self.stop('Bạn mở Terminal rồi gõ lệnh npm install.'), '')

    def test_bat_chan_1_lan(self):
        self.m2('cai', 'bat', 'dien-thoai')
        o = json.loads(self.stop('Bạn mở Terminal rồi gõ lệnh npm install.'))
        self.assertEqual(o['decision'], 'block')
        self.assertIn('CẦN MÁY TÍNH', o['reason'])
        self.assertEqual(self.stop('Bạn mở Terminal.', stop_hook_active=True), '', 'không chặn lần 2')
        self.assertEqual(json.loads(self.stop('Press Cmd+Shift+P then ...'))['decision'], 'block')

    def test_bat_khong_chan_khi_hop_le(self):
        self.m2('cai', 'bat', 'dien-thoai')
        for t in ('Xong rồi, tôi đã chạy lệnh và cài xong.',
                  'Không cần mở Terminal, tôi tự chạy hết rồi.',
                  'CẦN MÁY TÍNH: phải cắm USB rồi bấm phím nguồn trên máy.',
                  'Lệnh đã chạy:\n```\nopen -a Terminal\n```\nKết quả ổn.',
                  ''):
            self.assertEqual(self.stop(t), '', t)

    def test_doc_transcript_khi_thieu_tin_cuoi(self):
        self.m2('cai', 'bat', 'dien-thoai')
        tp = os.path.join(self.tmp, 't.jsonl')
        with open(tp, 'w', encoding='utf-8') as f:
            f.write(json.dumps({'type': 'user', 'message': {'content': 'cài giúp'}}) + '\n')
            f.write(json.dumps({'type': 'assistant', 'message': {'content': [
                {'type': 'text', 'text': 'Bạn nhấn phím Ctrl + C để dừng.'}]}}) + '\n')
        o = self.hook('dung_lai.py', {'session_id': 's1', 'transcript_path': tp})
        self.assertEqual(json.loads(o)['decision'], 'block')

    def test_phien_moi_co_2_dong_dien_thoai(self):
        self.cai(dien_thoai=True, tong_ket=False)
        c = self.ctx(self.start())
        self.assertIn('[Mức 2 · điện thoại]', c)
        self.assertIn('SendUserFile', c)
        self.assertEqual(len(c.splitlines()), 2)



# ---------------------------------------------------------------- tin ngày thứ 7 (Mức 3 + ủng hộ)
class Ngay7(Nen):
    def tuoi(self, ngay, ten='cai-luc'):
        f = os.path.join(self.data, ten)
        t = time.time() - ngay * 86400
        os.utime(f, (t, t))

    def test_lan_dau_ghi_moc_im_lang(self):
        self.assertEqual(self.start(), '')
        self.assertTrue(os.path.exists(os.path.join(self.data, 'cai-luc')))

    def test_chua_7_ngay_im(self):
        self.start(); self.tuoi(6)
        self.assertEqual(self.start(), '')

    def test_ngay_7_hien_1_lan(self):
        self.start(); self.tuoi(7.1)
        c = self.ctx(self.start())
        self.assertIn('Mức 3', c); self.assertIn('vietqr.jpg', c); self.assertIn('word for word', c)
        self.assertEqual(self.start(), '')

    def test_resume_clear_khong_hien(self):
        self.start(); self.tuoi(8)
        self.assertEqual(self.start(source='resume'), '')
        self.assertEqual(self.start(source='clear'), '')
        self.assertIn('Mức 3', self.ctx(self.start()))

    def test_tat_ung_ho_va_tat_ca_tin(self):
        self.start(); self.tuoi(8)
        self.assertEqual(self.start(TOI_UU_TOKEN_NO_DAY7='1'), '')
        c = self.ctx(self.start(TOI_UU_TOKEN_NO_DONATE='1'))
        self.assertIn('Mức 3', c); self.assertNotIn('vietqr', c)

    def test_muc1_vua_hien_thi_hoan_sang_hom_sau(self):
        self.start(); self.tuoi(8)
        m1 = os.path.join(self.cfg, 'toi-uu-token')
        os.makedirs(m1, exist_ok=True)
        open(os.path.join(m1, 'day7-shown'), 'w').write('1')
        self.assertEqual(self.start(), '')
        t = time.time() - 2 * 86400
        os.utime(os.path.join(m1, 'day7-shown'), (t, t))
        self.assertIn('Mức 3', self.ctx(self.start()))

    def test_tieng_anh(self):
        self.start(); self.tuoi(8)
        c = self.ctx(self.start(TOI_UU_TOKEN_LANG='en'))
        self.assertIn('Level 3', c); self.assertNotIn('Mức 3 (', c)

# ---------------------------------------------------------------- ④ tổng kết 1 tin/ngày
class LuatMotLan(Nen):
    def test_dan_luat_ra_1_dong_ghi_claude_md_chung(self):
        for t in ('Từ nay trả lời ngắn thôi', 'lần sau nhớ chạy test trước', 'From now on, always use tabs'):
            c = self.ctx(self.prompt(t))
            self.assertEqual(len(c.splitlines()), 1, t)
            self.assertIn('[Mức 2 · luật nói 1 lần]', c)
            self.assertIn('~/.claude/CLAUDE.md', c)
            self.assertIn('MỌI dự án', c)

    def test_khong_phai_luat_0_byte(self):
        for t in ('sửa nút mua cho tôi', 'từ giờ đến tối làm xong trang này', 'tôi luôn bận'):
            self.assertEqual(self.prompt(t), '', t)

    def test_tat_luat(self):
        self.assertEqual(self.prompt('Từ nay trả lời ngắn', TOI_UU_TOKEN_NO_LUAT='1'), '')
        self.m2('cai', 'tat', 'luat')
        self.assertEqual(self.prompt('Từ nay trả lời ngắn'), '')


class TongKet(Nen):
    NOW = '2026-12-15T21:05'

    def ghi_nhat_ky(self):
        self.now = '2026-12-15T15:00'
        self.m2('ghi', 'xong', 'Sửa nút mua hàng')
        self.m2('ghi', 'xong', 'Viết trang giới thiệu')
        self.m2('ghi', 'do', 'Trang câu hỏi thường gặp')
        self.m2('hoi', 'Màu nút mua?', 'Xanh lá', 'Cam')
        self.now = self.NOW

    def test_21h05_dung_mau_luu_json_roi_im(self):
        self.ghi_nhat_ky()
        self.m2('viec', 'them', 'Gửi hoá đơn', '2026-12-16')
        o = self.start()
        c = self.ctx(o)
        self.assertIn('[Mức 2 · tổng kết] Chép nguyên khối', c)
        self.assertIn('📋 Tổng kết 15/12', c)
        self.assertIn('✅ Xong: Sửa nút mua hàng · Viết trang giới thiệu', c)
        self.assertIn('⏳ Đang dở: Trang câu hỏi thường gặp', c)
        self.assertIn('  1. Màu nút mua? — A Xanh lá (đang dùng) · B Cam', c)
        self.assertIn('📅 Mai: Gửi hoá đơn', c)
        self.assertLessEqual(len(c.splitlines()), 15)
        self.assertNotIn('systemMessage', json.loads(o))
        d = json.load(open(os.path.join(self.data, 'tong_ket_2026-12-15.json'), encoding='utf-8'))
        self.assertEqual(d['cau'][0]['B'], 'Cam')
        self.assertEqual(self.start(sid='s2'), '', 'phiên sau cùng ngày → 0 byte')

    def test_dang_do_roi_xong_chi_hien_xong(self):
        self.now = '2026-12-15T09:00'
        self.m2('ghi', 'do', 'Trang giỏ hàng')
        self.now = '2026-12-15T16:00'
        self.m2('ghi', 'xong', 'Trang giỏ hàng')
        self.now = self.NOW
        c = self.ctx(self.start())
        self.assertIn('✅ Xong: Trang giỏ hàng', c)
        self.assertNotIn('⏳', c)

    def test_khong_co_phien_0_byte(self):
        self.assertEqual(self.start(), '')

    def test_dong_may_dang_mo_va_hop_n(self):
        self.ghi_nhat_ky()
        with open(os.path.join(self.data, 'may.json'), 'w', encoding='utf-8') as f:
            json.dump({'n': 2}, f)
        c = self.ctx(self.start(TOI_UU_TOKEN_MUC2_MAY='{"dang_chay": 5}'))
        self.assertIn('🖥 Đang mở 5 việc Claude · máy bạn hợp 2 → đóng bớt 3', c)
        self.assertLessEqual(len(c.splitlines()), 15)

    def test_dong_may_vua_du_khong_bao_dong(self):
        self.ghi_nhat_ky()
        with open(os.path.join(self.data, 'may.json'), 'w', encoding='utf-8') as f:
            json.dump({'n': 2}, f)
        c = self.ctx(self.start(TOI_UU_TOKEN_MUC2_MAY='{"dang_chay": 2}'))
        self.assertIn('🖥 Đang mở 2 việc Claude · máy bạn hợp 2', c)
        self.assertNotIn('đóng bớt', c)

    def test_chua_khao_sat_may_khong_co_dong(self):
        self.ghi_nhat_ky()
        self.assertNotIn('🖥', self.ctx(self.start()))

    def test_dong_loi_bi_bo_va_bao(self):
        self.ghi_nhat_ky()
        with open(os.path.join(self.data, 'nhat_ky.tsv'), 'a', encoding='utf-8') as f:
            f.write('dòng hỏng không đủ cột\n')
        self.assertIn('(bỏ 1 dòng lỗi)', self.ctx(self.start()))

    def test_sang_hom_sau_in_hom_qua(self):
        self.ghi_nhat_ky()
        self.now = '2026-12-16T08:00'
        c = self.ctx(self.start())
        self.assertIn('📋 Tổng kết hôm qua 15/12', c)
        self.assertEqual(self.start(sid='s2'), '')

    def test_truoc_gio_hom_qua_trong_thi_khoi_soat_lai(self):
        self.now = '2026-12-16T08:00'
        self.assertEqual(self.start(), '')
        st = json.load(open(os.path.join(self.data, 'trang_thai.json'), encoding='utf-8'))
        self.assertIn('2026-12-15', st['tong_ket_da_in'])

    def test_du_phong_tu_lich_su_phien(self):
        d = os.path.join(self.cfg, 'projects', '-du-an')
        os.makedirs(d)
        f = os.path.join(d, 'abc.jsonl')
        with open(f, 'w', encoding='utf-8') as fh:
            fh.write(json.dumps({'type': 'user', 'message': {'content': 'Làm giúp tôi trang đăng nhập'}}) + '\n')
        ts = datetime(2026, 12, 15, 14, 0).timestamp()
        os.utime(f, (ts, ts))
        self.assertIn('🗂 Các phiên (chưa ghi nhật ký, máy tự gom): Làm giúp tôi trang đăng nhập', self.ctx(self.start()))

    def test_tra_loi_1B_co_huong_dan_roi_da_tra(self):
        self.ghi_nhat_ky()
        self.start()
        self.now = '2026-12-16T07:30'
        c = self.ctx(self.prompt('1B'))
        self.assertIn('[Mức 2 · trả lời tổng kết]', c)
        self.assertIn('1B: "Màu nút mua?" → đổi sang B "Cam"', c)
        self.assertIn('da-tra 1B', c)
        self.assertIn('Câu 1 (Màu nút mua?): đã ghi chọn B', self.m2('da-tra', '1B').stdout)
        self.assertIn('Không có câu nào', self.m2('cho').stdout)
        self.now = '2026-12-20T07:30'
        self.assertEqual(self.prompt('1A'), '', 'tổng kết >3 ngày → không hướng dẫn')

    def test_tong_ket_tay_va_tat(self):
        self.ghi_nhat_ky()
        self.assertIn('📋 Tổng kết 15/12', self.m2('tong-ket').stdout)
        self.assertIn('chưa có phiên', self.m2('tong-ket', 'hom-qua').stdout)
        self.m2('cai', 'tat', 'tong-ket')
        self.assertEqual(self.start(), '')

    def test_doi_gio(self):
        self.ghi_nhat_ky()
        self.m2('cai', 'gio', '22:00')
        self.assertEqual(self.start(), '', '21:05 < 22:00 và hôm qua trống → im')
        self.assertEqual(self.m2('cai', 'gio', '25:00', ok=False).returncode, 1)


# ---------------------------------------------------------------- ⑥ nhiều làn (tuỳ chọn)
class NhieuLan(Nen):
    def edit(self, sid, path):
        return self.hook('giu_file.py', {'session_id': sid, 'hook_event_name': 'PreToolUse', 'tool_name': 'Edit',
                                         'cwd': self.cwd, 'tool_input': {'file_path': path}})

    def end(self, sid, reason='other'):
        return self.hook('het_phien.py', {'session_id': sid, 'reason': reason})

    def test_mac_dinh_tat(self):
        self.assertEqual(self.edit('a', os.path.join(self.cwd, 'x.py')), '')
        self.assertEqual(self.edit('b', os.path.join(self.cwd, 'x.py')), '')
        self.assertFalse(os.path.exists(os.path.join(self.data, 'nhieu_lan.json')))
        self.assertEqual(self.start(), '')

    def test_hai_cua_so_khong_sua_chung_file(self):
        self.cai(nhieu_lan=True, tong_ket=False)
        self.assertIn('Cửa sổ này = Bếp 1', self.ctx(self.start('a')))
        cb = self.ctx(self.start('b'))
        self.assertIn('Cửa sổ này = Bếp 2', cb)
        self.assertIn('HANDOFF-bep-2.md', cb)
        f = os.path.join(self.cwd, 'app.py')
        self.assertEqual(self.edit('a', f), '')
        self.assertEqual(self.edit('a', 'app.py'), '', 'đường dẫn tương đối cùng file, cùng cửa sổ → được')
        o = json.loads(self.edit('b', f))
        self.assertEqual(o['hookSpecificOutput']['permissionDecision'], 'deny')
        self.assertIn('Bếp 1', o['hookSpecificOutput']['permissionDecisionReason'])
        self.assertIn('app.py (Bếp 1)', self.ctx(self.start('b', 'resume')))
        self.assertEqual(self.edit('b', os.path.join(self.cwd, 'khac.py')), '')
        self.end('a')
        self.assertEqual(self.edit('b', f), '', 'cửa sổ kia đóng → file tự nhả')

    def test_clear_giu_dung_bep(self):
        self.cai(nhieu_lan=True, tong_ket=False)
        self.start('a')
        self.start('b')
        self.end('a', 'clear')
        self.assertIn('Cửa sổ này = Bếp 1', self.ctx(self.start('a2', 'clear')))
        self.assertIn('Cửa sổ này = Bếp 3', self.ctx(self.start('c')))

    def test_het_han_giu_file(self):
        self.cai(nhieu_lan=True, tong_ket=False)
        f = os.path.join(self.cwd, 'app.py')
        self.start('a')
        self.start('b')
        self.edit('a', f)
        self.now = '2026-12-15T10:20'
        self.assertNotEqual(self.edit('b', f), '')
        self.now = '2026-12-15T10:31'
        self.assertEqual(self.edit('b', f), '', 'Bếp 1 im 31 phút > 30 → nhả')

    def test_ban_giao_rieng_va_lenh_tay(self):
        self.cai(nhieu_lan=True, tong_ket=False)
        with open(os.path.join(self.cwd, 'HANDOFF-bep-1.md'), 'w', encoding='utf-8') as fh:
            fh.write('Bước tiếp: viết test trang giỏ hàng\n')
        ts = datetime(2026, 12, 15, 9, 30).timestamp()
        os.utime(os.path.join(self.cwd, 'HANDOFF-bep-1.md'), (ts, ts))
        self.assertIn('Bước tiếp: viết test trang giỏ hàng', self.ctx(self.start('a')))
        self.start('b')
        f = os.path.join(self.cwd, 'app.py')
        self.edit('a', f)
        self.assertIn('Bếp 1', self.m2('lan', 'xem').stdout)
        self.assertIn('Đã nhả 1 file', self.m2('lan', 'tha', f).stdout)
        self.assertEqual(self.edit('b', f), '')

    def test_bat_bang_co_moi_truong_va_tat_rieng(self):
        f = os.path.join(self.cwd, 'app.py')
        self.them_env = {'TOI_UU_TOKEN_NHIEU_LAN': '1'}
        self.edit('a', f)
        self.assertNotEqual(self.edit('b', f), '')
        self.assertEqual(self.hook('giu_file.py', {'session_id': 'b', 'tool_input': {'file_path': f}},
                                   TOI_UU_TOKEN_NO_NHIEULAN='1'), '')


# ---------------------------------------------------------------- cấu hình + kích thước
class CaiDat(Nen):
    def test_cai_xem_tao(self):
        self.assertIn('Đã tạo', self.m2('cai', 'tao').stdout)
        self.assertIn('giữ nguyên', self.m2('cai', 'tao').stdout)
        out = self.m2('cai', 'xem').stdout
        self.assertIn('nhiều làn (nhiều cửa sổ): tắt', out)
        self.assertIn('tổng kết ngày: BẬT', out)
        self.assertEqual(self.m2('cai', 'bat', 'khong-co', ok=False).returncode, 1)

    def test_tieng_anh(self):
        self.cai(dien_thoai=True, tong_ket=False)
        self.assertIn('[Level 2 · phone]', self.ctx(self.start(TOI_UU_TOKEN_LANG='en')))

    def test_kich_thuoc_khoi_chen(self):
        """Đo chữ móc chèn vào ngữ cảnh (ước token = ký tự / 3 cho tiếng Việt có dấu)."""
        do = {'gom': len(self.ctx(self.prompt(HoiGom.DAI)))}
        self.cai(dien_thoai=True, nhieu_lan=True)
        for i in range(7):
            self.m2('viec', 'them', f'Việc số {i} khá dài một chút cho đủ chữ', '2026-12-15')
        self.now = '2026-12-15T21:05'
        self.m2('ghi', 'xong', 'Việc A')
        for i in range(6):
            self.m2('hoi', f'Câu hỏi số {i} về màu nút mua hàng?', 'Xanh lá', 'Cam')
        c = self.ctx(self.start('a'))
        do['phien_moi_toi_da'] = len(c)
        self.assertLessEqual(len(c.splitlines()), 15)
        self.assertLessEqual(do['gom'], 900)
        self.assertLessEqual(do['phien_moi_toi_da'], 3000)
        print('\n[đo] ký tự chèn:', do, '≈ token:', {k: v // 3 for k, v in do.items()}, file=sys.stderr)


# ---------------------------------------------------------------- bộ cài / gỡ (HOME giả, claude giả)
class TuNen(Nen):
    def doc_env(self):
        return json.load(open(os.path.join(self.cfg, 'settings.json'))).get('env', {})

    def test_env_vao_khong_de_gia_tri_co_san_va_bat_tat(self):
        os.makedirs(self.cfg, exist_ok=True)
        with open(os.path.join(self.cfg, 'settings.json'), 'w') as f:
            json.dump({'env': {'CLAUDE_CODE_AUTO_COMPACT_WINDOW': '200000'}, 'model': 'x'}, f)
        self.m2('cai', 'env-vao')
        self.assertEqual(self.doc_env(), {'CLAUDE_CODE_AUTO_COMPACT_WINDOW': '200000', 'TOI_UU_TOKEN_HANDOFF_DEFER': '1'})
        self.m2('cai', 'env-ra')                                   # giá trị người dùng tự đặt thì giữ
        self.assertEqual(self.doc_env(), {'CLAUDE_CODE_AUTO_COMPACT_WINDOW': '200000'})
        self.assertIn('tắt máy tự nén', self.m2('cai', 'tat', 'tu-nen').stdout)
        self.assertEqual(self.doc_env(), {})
        self.assertIn('bật máy tự nén', self.m2('cai', 'bat', 'tu-nen').stdout)
        self.assertEqual(self.doc_env(), {'CLAUDE_CODE_AUTO_COMPACT_WINDOW': '170000'})
        self.assertIn('máy tự nén chat dài: BẬT', self.m2('cai', 'xem').stdout)
        self.assertEqual(json.load(open(os.path.join(self.cfg, 'settings.json')))['model'], 'x')


class BoCai(Nen):
    def setUp(self):
        super().setUp()
        if not os.path.isdir(os.path.join(ROOT, '.git')):
            self.skipTest('bản đã cài (không có .git) — bỏ ca dựng bộ cài')
        self.out = os.path.join(self.tmp, 'dist')
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build_installer.py'), '--out', self.out],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode != 0:
            self.skipTest('không dựng được bộ cài (cần git): ' + r.stdout + r.stderr)
        self.file_cai = os.path.join(self.out, 'toi-uu-token-muc2-CAI-DAT.txt')
        self.bin = os.path.join(self.tmp, 'bin')
        os.makedirs(self.bin)
        self.log = os.path.join(self.tmp, 'claude.log')
        with open(os.path.join(self.bin, 'claude'), 'w') as f:
            f.write(f'#!/bin/sh\necho "$@" >> "{self.log}"\nexit 0\n')
        os.chmod(os.path.join(self.bin, 'claude'), 0o755)

    def chay(self, *cmd, **kw):
        e = self.env(PATH=self.bin + os.pathsep + os.environ.get('PATH', ''), **kw)
        e.pop('TOI_UU_TOKEN_MUC2_NOW')
        return subprocess.run(list(cmd), capture_output=True, text=True, env=e, cwd=self.tmp, timeout=120)

    def test_khong_co_muc1_thi_dung_0_ghi(self):
        r = self.chay('bash', self.file_cai)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn('Mức 1', r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.home, '.toi-uu-token-muc2')))
        self.assertFalse(os.path.exists(self.log))

    def test_python_gia_cua_mac_dung_0_ghi(self):  # Mac chưa có Command Line Tools: python3 có tên nhưng không chạy
        os.makedirs(os.path.join(self.home, '.toi-uu-token', 'hooks'))
        with open(os.path.join(self.bin, 'python3'), 'w') as f:
            f.write('#!/bin/sh\nexit 1\n')
        os.chmod(os.path.join(self.bin, 'python3'), 0o755)
        r = self.chay('bash', self.file_cai)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('Command Line Tools', r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.home, '.toi-uu-token-muc2')))
        self.assertFalse(os.path.exists(self.log))

    def test_muc1_cai_bang_plugin_van_nhan(self):  # Duet 16/12 ②: không có ~/.toi-uu-token nhưng có plugin
        os.makedirs(self.cfg, exist_ok=True)
        with open(os.path.join(self.cfg, 'settings.json'), 'w') as f:
            json.dump({'enabledPlugins': {'toi-uu-token@toi-uu-token': True}}, f)
        r = self.chay('bash', self.file_cai)
        self.assertNotEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertNotIn('Chưa thấy Tối ưu token Mức 1', r.stdout)

    def test_cloud_tu_choi(self):
        os.makedirs(os.path.join(self.home, '.toi-uu-token', 'hooks'))
        self.assertEqual(self.chay('bash', self.file_cai, CLAUDE_CODE_REMOTE='true').returncode, 2)

    def test_cai_roi_go(self):
        m1 = os.path.join(self.home, '.toi-uu-token', 'hooks')
        os.makedirs(m1)
        with open(os.path.join(m1, 'hooks.json'), 'w') as f:
            json.dump({'hooks': {'SessionStart': [{'hooks': [{'type': 'command', 'command': 'a'}]}],
                                 'Stop': [{'hooks': [{'type': 'command', 'command': 'b'}]}]}}, f)
        with open(os.path.join(self.cfg, 'settings.json'), 'w') as f:
            json.dump({'enabledPlugins': {'toi-uu-token@toi-uu-token': True}}, f)
        r = self.chay('bash', self.file_cai)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('Tự kiểm', r.stdout)
        self.assertNotIn('⚠️ 4/4', r.stdout, r.stdout)
        dest = os.path.join(self.home, '.toi-uu-token-muc2')
        self.assertTrue(os.path.exists(os.path.join(dest, 'hooks', 'phien_moi.py')))
        self.assertTrue(os.path.exists(os.path.join(self.data, 'cai_dat.json')))
        self.assertTrue(any(f.startswith('settings.json.bak-toi-uu-token-muc2-') for f in os.listdir(self.cfg)))
        env = json.load(open(os.path.join(self.cfg, 'settings.json'))).get('env', {})
        self.assertEqual(env.get('TOI_UU_TOKEN_HANDOFF_DEFER'), '1')          # chống nạp nhầm tab
        self.assertEqual(env.get('CLAUDE_CODE_AUTO_COMPACT_WINDOW'), '170000')  # máy tự nén
        log = open(self.log).read()
        self.assertIn('plugin install toi-uu-token-muc2@toi-uu-token-muc2 -s user', log)
        # gỡ
        with open(os.path.join(self.cfg, 'settings.json'), 'w') as f:
            json.dump({'enabledPlugins': {'toi-uu-token@toi-uu-token': True,
                                          'toi-uu-token-muc2@toi-uu-token-muc2': True},
                       'extraKnownMarketplaces': {'toi-uu-token-muc2': {}},
                       'env': {'TOI_UU_TOKEN_HANDOFF_DEFER': '1', 'CLAUDE_CODE_AUTO_COMPACT_WINDOW': '170000'}}, f)
        r = self.chay('bash', os.path.join(dest, 'tools', 'uninstall.sh'))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(dest))
        self.assertTrue(os.path.exists(os.path.join(self.data, 'cai_dat.json')), 'giữ sổ của người dùng')
        self.assertIn('Mức 1 còn nguyên: 2 móc', r.stdout)
        s = json.load(open(os.path.join(self.cfg, 'settings.json')))
        self.assertEqual(s['enabledPlugins'], {'toi-uu-token@toi-uu-token': True})
        self.assertEqual(s.get('env'), {}, 'gỡ bỏ 2 cờ Mức 2 đã đặt')
        self.assertNotIn('toi-uu-token-muc2', json.dumps(s))
        self.assertIn('plugin uninstall toi-uu-token-muc2@toi-uu-token-muc2', open(self.log).read())

    def test_tin_nhan_khong_lan_markdown(self):
        t = open(os.path.join(self.out, 'toi-uu-token-muc2-TIN-NHAN.txt'), encoding='utf-8').read()
        self.assertNotIn('```', t)
        self.assertIn('toi-uu-token-muc2-CAI-DAT', t)


class KhongLoThongTin(unittest.TestCase):
    def test_khong_ten_that_email(self):
        import re
        # tên tài khoản máy người dựng gói (lấy lúc chạy, không ghi cứng) + mọi email lạ
        may = os.path.basename(os.path.expanduser('~'))
        ten = '|' + re.escape(may) if len(may) >= 4 and may not in ('root', 'runner', 'home') else ''
        bad = re.compile(r'[\w.+-]+@(?!anthropic\.com|toi-uu-token\.local)[\w-]+\.[\w.]+' + ten)
        for d, _, fs in os.walk(ROOT):
            if any(x in d for x in ('.git', '__pycache__', 'dist')):
                continue
            for f in fs:
                if f.endswith(('.py', '.md', '.json', '.sh', '.txt')):
                    txt = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
                    hits = [m.group(0) for m in bad.finditer(txt)
                            if not m.group(0).startswith(('toi-uu-token', 'toi-uu-token-muc2'))]
                    self.assertEqual(hits, [], os.path.join(d, f))



class KhongSystemMessage(unittest.TestCase):
    """14/12: systemMessage hiện kèm tiền tố tiếng Anh "SessionStart:clear says:", khung ``` vỡ, điện thoại không
    chép được -> CẤM trong mọi móc; câu cho người dùng đi qua noi() để Claude tự nói bằng chữ thường."""
    def test_khong_systemMessage(self):
        d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hooks')
        for f in sorted(os.listdir(d)):
            if f.endswith('.py'):
                code = re.sub(r'""".*?"""', '', open(os.path.join(d, f), encoding='utf-8').read(), flags=re.S)
                self.assertNotIn("'systemMessage'", code, f)

class KhaoSatMay(Nen):
    def chay(self, tier=None, **do):
        if tier is not None:
            with open(os.path.join(self.cfg, '.claude.json'), 'w') as f:
                json.dump({'oauthAccount': {'organizationRateLimitTier': tier}}, f)
        base = {'ram_gb': 8, 'loi': 8, 'swap_pct': 30, 'dang_chay': 1, 'he': 'darwin'}
        base.update(do)
        return self.m2('may', TOI_UU_TOKEN_MUC2_MAY=json.dumps(base)).stdout

    def test_8gb_pro_ra_2(self):
        out = self.chay('default_claude_ai', ram_gb=8, dang_chay=5)
        self.assertIn('tối đa 2 việc', out)
        self.assertIn('gói Pro', out)
        self.assertIn('đóng bớt 3', out)
        with open(os.path.join(self.data, 'may.json')) as f:
            self.assertEqual(json.load(f)['n'], 2)

    def test_16gb_max5x_ra_4(self):
        self.assertIn('tối đa 4 việc', self.chay('default_claude_max_5x', ram_gb=16))

    def test_32gb_pro_ra_2_theo_goi(self):
        self.assertIn('tối đa 2 việc', self.chay('default_claude_ai', ram_gb=32))

    def test_32gb_max20x_ra_6_theo_ram(self):
        self.assertIn('tối đa 6 việc', self.chay('default_claude_max_20x', ram_gb=32))

    def test_swap_cao_tru_1(self):
        out = self.chay('default_claude_max_5x', ram_gb=16, swap_pct=85)
        self.assertIn('tối đa 3 việc', out)
        self.assertIn('bớt 1', out)

    def test_swap_66_khong_tru(self):
        self.assertIn('tối đa 2 việc', self.chay('default_claude_ai', ram_gb=8, swap_pct=66))

    def test_toi_thieu_1(self):
        self.assertIn('tối đa 1 việc', self.chay('default_claude_ai', ram_gb=4, swap_pct=95))

    def test_khong_do_duoc_ra_2(self):
        out = self.chay(None, ram_gb=None, loi=None, swap_pct=None, dang_chay=None, he='win32')
        self.assertIn('tối đa 2 việc', out)
        self.assertIn('chưa đo được', out)
        self.assertIn('chưa rõ gói', out)

    def test_goi_la_chi_tinh_ram(self):
        out = self.chay('goi_moi_la', ram_gb=16)
        self.assertIn('tối đa 4 việc', out)
        self.assertIn('chỉ tính theo RAM', out)


if __name__ == '__main__':
    unittest.main()
