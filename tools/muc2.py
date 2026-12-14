#!/usr/bin/env python3
"""Mức 2 — 1 script lệnh. Claude gọi nó khi người dùng nói thường ("nhắc tôi…", "tắt tổng kết"); người dùng không gõ.

  cai  xem | tao | bat <phần> | tat <phần> | gio HH:MM        phần: so-viec · gom · dien-thoai · tong-ket · nhieu-lan
  viec them "<tên>" YYYY-MM-DD [--lap tuan|thang|<N>ngay] | xong <mã|tên> | hen <mã> YYYY-MM-DD | bo <mã> | xem
  hoi  "<câu>" "<A mặc định>" "<B>" [--thu-muc DIR]         ghi câu Claude đã tự chọn mặc định → hiện ở tổng kết
  ghi  xong|do "<việc>" [--thu-muc DIR]                       nhật ký xong/dở cho tổng kết
  cho                                                         xem các câu đang chờ người dùng quyết
  tong-ket [hom-qua]                                          in tổng kết ngay (cả khi đã in)
  da-tra 1B 2A …                                              đánh dấu câu trong tổng kết mới nhất là đã trả lời
  lan  xem | tha "<file>" | tha --het                         nhiều làn: xem bếp nào giữ file nào · nhả file
  sua                                                         sửa file sổ bị hỏng (cất bản hỏng, dựng lại)
  may                                                         khảo sát máy → nên chạy tối đa mấy việc Claude cùng lúc
Chỉ thư viện chuẩn, không gọi mạng. Dữ liệu: ~/.claude/toi-uu-token-muc2 (TOI_UU_TOKEN_MUC2_HOME).
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hooks'))
import _chung as C  # noqa: E402
import _so_viec as SV  # noqa: E402

TEN_PHAN = {'so-viec': 'sổ nhắc việc', 'gom': 'hỏi gom 1 lần', 'dien-thoai': 'chế độ điện thoại',
            'tong-ket': 'tổng kết ngày', 'nhieu-lan': 'nhiều làn (nhiều cửa sổ)',
            'luat': 'luật nói 1 lần áp mọi dự án'}


def loi(msg):
    print('❌ ' + msg)
    sys.exit(1)


def _lay_co(args, co):
    if co in args:
        i = args.index(co)
        if i + 1 >= len(args):
            loi(f'{co} cần giá trị.')
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return None


# Mức 2 đặt 2 cờ môi trường vào settings.json của Claude Code (có sao lưu ở bộ cài; không đè giá trị bạn đã có)
CO_NAP_CHO = 'TOI_UU_TOKEN_HANDOFF_DEFER'        # nhiều tab chung thư mục: chỉ nạp bàn giao khi tin đầu là "tiếp"
CO_TU_NEN = 'CLAUDE_CODE_AUTO_COMPACT_WINDOW'    # chat dài máy tự nén ở ~170 nghìn chữ, không cần /clear
TU_NEN_MAC_DINH = '170000'


def _settings_path():
    return os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude'), 'settings.json')


def _sua_env(dat=None, bo=None):
    """dat: {khoá: giá trị} — chỉ thêm nếu chưa có · bo: {khoá: giá trị-của-Mức-2 hoặc None=bỏ mọi giá trị}."""
    p = _settings_path()
    try:
        with open(p, encoding='utf-8') as f:
            s = json.load(f)
    except FileNotFoundError:
        s = {}
    except Exception:
        loi(f'{p} không đọc được (JSON hỏng) — không sửa gì.')
    env = s.get('env') if isinstance(s.get('env'), dict) else {}
    doi = []
    for k, v in (dat or {}).items():
        if k not in env:
            env[k] = v
            doi.append('+' + k)
    for k, v in (bo or {}).items():
        if k in env and (v is None or str(env[k]) == v):
            env.pop(k)
            doi.append('-' + k)
    if doi:
        s['env'] = env
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = p + '.tmp-muc2'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
        os.replace(tmp, p)
    return env, doi


def _ghi_cai_dat(c):
    C.ghi_json(C.p('cai_dat.json'), c)


def cmd_cai(a):
    c, hong = C.doc_cai_dat()
    if not a or a[0] == 'xem':
        if hong:
            print(f'⚠️ cai_dat.json bị lỗi — đang dùng mặc định. Sửa: {C.lenh()} sua')
        for k, (khoa_cd, co) in C.PHAN.items():
            tt = 'BẬT' if C.bat(c, k) else 'tắt'
            them = f' (cờ {co}=1 đang tắt)' if os.environ.get(co) == '1' else ''
            print(f'- {TEN_PHAN[k]}: {tt}{them}')
        print(f'- giờ tổng kết: {c["gio_tong_ket"]}')
        env, _ = _sua_env()
        print(f'- máy tự nén chat dài: {"BẬT (" + str(env[CO_TU_NEN]) + ")" if CO_TU_NEN in env else "tắt"}')
        return
    if a[0] == 'env-vao':                 # bộ cài gọi: bật 2 cờ, không đè giá trị có sẵn
        _sua_env(dat={CO_NAP_CHO: '1', CO_TU_NEN: TU_NEN_MAC_DINH})
        return
    if a[0] == 'env-ra':                  # bộ gỡ gọi: bỏ đúng 2 cờ Mức 2 đã đặt
        _sua_env(bo={CO_NAP_CHO: '1', CO_TU_NEN: TU_NEN_MAC_DINH})
        return
    if a[0] in ('bat', 'tat') and len(a) == 2 and a[1] == 'tu-nen':
        if a[0] == 'bat':
            _sua_env(dat={CO_TU_NEN: TU_NEN_MAC_DINH})
            print('Đã bật máy tự nén: chat dài tới ~170 nghìn chữ máy tự tóm tắt, không cần /clear. '
                  'Thoát Claude Code rồi mở lại để có hiệu lực.')
        else:
            _sua_env(bo={CO_TU_NEN: None})
            print('Đã tắt máy tự nén: chat dài thì Claude ghi bàn giao, bạn gõ /clear rồi "tiếp". '
                  'Thoát Claude Code rồi mở lại để có hiệu lực.')
        return
    if a[0] == 'tao':
        if not os.path.exists(C.p('cai_dat.json')):
            _ghi_cai_dat(dict(C.MAC_DINH))
            print('Đã tạo cài đặt mặc định.')
        else:
            print('Cài đặt đã có, giữ nguyên.')
        return
    if a[0] in ('bat', 'tat') and len(a) == 2:
        if a[1] not in C.PHAN:
            loi(f'Không có phần "{a[1]}". Có: ' + ' · '.join(list(C.PHAN) + ['tu-nen']))
        if hong:
            loi(f'cai_dat.json bị lỗi — chạy "{C.lenh()} sua" trước.')
        c[C.PHAN[a[1]][0]] = a[0] == 'bat'
        _ghi_cai_dat(c)
        print(f'Đã {"bật" if a[0] == "bat" else "tắt"} {TEN_PHAN[a[1]]}. Có hiệu lực từ tin/phiên tiếp theo.')
        if a[1] == 'nhieu-lan' and a[0] == 'bat':
            print('Lưu ý: mỗi cửa sổ tốn token riêng — 3 cửa sổ ≈ 3 lần token. Mở các cửa sổ mới để nhận "Bếp".')
        return
    if a[0] == 'gio' and len(a) == 2:
        try:
            hh, mm = (int(x) for x in a[1].split(':'))
            assert 0 <= hh < 24 and 0 <= mm < 60
        except Exception:
            loi('Giờ cần dạng HH:MM, vd 20:00')
        if hong:
            loi(f'cai_dat.json bị lỗi — chạy "{C.lenh()} sua" trước.')
        c['gio_tong_ket'] = f'{hh:02d}:{mm:02d}'
        _ghi_cai_dat(c)
        print(f'Tổng kết sẽ hiện ở lần mở Claude đầu tiên sau {c["gio_tong_ket"]}.')
        return
    loi('Dùng: cai xem | tao | bat <phần> | tat <phần> | gio HH:MM')


def cmd_viec(a):
    if not a:
        loi('Dùng: viec them|xong|hen|bo|xem')
    k, a = a[0], a[1:]
    if k == 'them':
        lap = _lay_co(a, '--lap')
        if len(a) != 2:
            loi('Dùng: viec them "<tên>" YYYY-MM-DD [--lap tuan|thang|<N>ngay]')
        print(SV.them(a[0], a[1], lap))
    elif k == 'xong' and a:
        print(SV.xong(' '.join(a)))
    elif k == 'hen' and len(a) == 2:
        print(SV.hen(a[0], a[1]))
    elif k == 'bo' and a:
        print(SV.bo(' '.join(a)))
    elif k == 'xem':
        print(SV.xem())
    else:
        loi('Dùng: viec them "<tên>" YYYY-MM-DD [--lap …] | xong <mã> | hen <mã> YYYY-MM-DD | bo <mã> | xem')


def cmd_hoi(a):
    thu_muc = _lay_co(a, '--thu-muc') or os.getcwd()
    if len(a) != 3 or not all(x.strip() for x in a):
        loi('Dùng: hoi "<câu>" "<A mặc định>" "<B>"')
    C.them_tsv('cho_quyet.tsv', C.COT_CHO, {
        'luc': C.bay_gio().isoformat(timespec='seconds'), 'thu_muc': thu_muc, 'cau': a[0], 'A': a[1], 'B': a[2],
        'da_chon': 'A', 'trang_thai': 'cho'})
    print(f'Đã ghi câu chờ quyết: "{a[0]}" — đang dùng A ({a[1]}). Sẽ hiện ở tổng kết ngày.')


def cmd_ghi(a):
    thu_muc = _lay_co(a, '--thu-muc') or os.getcwd()
    if len(a) < 2 or a[0] not in ('xong', 'do'):
        loi('Dùng: ghi xong|do "<việc>"')
    viec = ' '.join(a[1:]).strip()
    C.them_tsv('nhat_ky.tsv', C.COT_NK, {'luc': C.bay_gio().isoformat(timespec='seconds'), 'thu_muc': thu_muc,
                                         'trang_thai': a[0], 'viec': viec})
    print(f'Đã ghi nhật ký: {"✅ xong" if a[0] == "xong" else "⏳ dở"} — {viec}')


def cmd_cho(_a):
    import _tong_ket as tk
    ds = tk.cau_cho()
    if not ds:
        print('Không có câu nào đang chờ bạn quyết.')
        return
    for r in ds:
        print(f'- {r["luc"][:16].replace("T", " ")} · {r["cau"]} — A {r["A"]} (đang dùng) · B {r["B"]} · {r["thu_muc"]}')


def cmd_tong_ket(a):
    import _tong_ket as tk
    from datetime import timedelta
    hq = bool(a and a[0] in ('hom-qua', 'homqua', 'yesterday'))
    ngay = C.hom_nay() - timedelta(days=1) if hq else C.hom_nay()
    khoi, data = tk.dung(ngay, 'hôm qua ' if hq else '')
    if not khoi:
        print(f'{"Hôm qua" if hq else "Hôm nay"} chưa có phiên nào — không có gì để tổng kết.')
        return
    tk.luu(data)
    print('\n'.join(khoi))


def cmd_da_tra(a):
    import re
    import _tong_ket as tk
    muc = [(int(m.group(1)), (m.group(2) or '').upper() or None) for m in re.finditer(r'(\d{1,2})\s*([A-Za-z])?', ' '.join(a))]
    if not muc:
        loi('Dùng: da-tra 1B 2A (hoặc da-tra 1 2)')
    print('\n'.join(tk.da_tra(muc)))


def cmd_lan(a):
    import _nhieu_lan as nl
    if not a or a[0] == 'xem':
        print(nl.xem())
        return
    if a[0] == 'tha' and len(a) == 2:
        if a[1] == '--het':
            n = nl.tha(het=True)
        else:
            n = nl.tha(path=a[1])
        print(f'Đã nhả {n} file.' + (' Cửa sổ khác giờ sửa được.' if n else ''))
        return
    loi('Dùng: lan xem | lan tha "<file>" | lan tha --het')


def cmd_sua(_a):
    """Cất bản hỏng thành <tên>.hong-<giờ>, dựng lại phần còn cứu được."""
    tg = C.bay_gio().strftime('%Y%m%d-%H%M%S')
    bao = []

    def cat(ten):
        dst = C.p(f'{ten}.hong-{tg}')
        shutil.copy2(C.p(ten), dst)
        return dst

    _, hong = C.doc_cai_dat()
    if hong:
        bao.append(f'cai_dat.json → về mặc định (bản hỏng: {cat("cai_dat.json")})')
        _ghi_cai_dat(dict(C.MAC_DINH))
    _, hong = C.doc_so_viec()
    if hong:
        cu = cat('so_viec.json')
        cuu = []
        try:
            raw = json.load(open(C.p('so_viec.json'), encoding='utf-8'))
            for v in raw if isinstance(raw, list) else []:
                try:
                    SV.date.fromisoformat(v['han'])
                    if v.get('ten'):
                        v.setdefault('id', C.tao_id(v['ten'], {x.get('id') for x in cuu}))
                        cuu.append(v)
                except Exception:
                    continue
        except Exception:
            pass
        C.ghi_json(C.p('so_viec.json'), cuu)
        bao.append(f'so_viec.json → cứu được {len(cuu)} việc (bản hỏng: {cu})')
    for ten, cot in (('cho_quyet.tsv', C.COT_CHO), ('nhat_ky.tsv', C.COT_NK)):
        if os.path.exists(C.p(ten)):
            rows, n = C.doc_tsv(ten, cot)
            if n:
                cu = cat(ten)
                C.ghi_tsv(ten, cot, rows)
                bao.append(f'{ten} → bỏ {n} dòng lỗi (bản cũ: {cu})')
    for ten in ('trang_thai.json', 'nhieu_lan.json'):
        f = C.p(ten)
        if os.path.exists(f):
            try:
                json.load(open(f, encoding='utf-8'))
            except Exception:
                bao.append(f'{ten} → dựng lại (bản hỏng: {cat(ten)})')
                os.remove(f)
    print('\n'.join(bao) if bao else 'Các sổ Mức 2 đều lành, không phải sửa gì.')


# ---- khảo sát máy: bao nhiêu việc Claude chạy cùng lúc là vừa (0 token, không gọi mạng) ----
GOI_N = (('max_20x', 'Max 20x', 8), ('max_5x', 'Max 5x', 4), ('claude_max', 'Max', 4),
         ('default_claude_ai', 'Pro', 2), ('pro', 'Pro', 2))


def _chay(*cmd):
    import subprocess
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return ''


def _do_may():
    """Trả {ram_gb, loi, swap_pct, dang_chay, he}; số nào không đọc được = None. Giả số đo: TOI_UU_TOKEN_MUC2_MAY."""
    gia = os.environ.get('TOI_UU_TOKEN_MUC2_MAY')
    if gia:
        d = json.loads(gia)
        return {k: d.get(k) for k in ('ram_gb', 'loi', 'swap_pct', 'dang_chay', 'he')}
    import re
    he, ram, swap = sys.platform, None, None
    if he == 'darwin':
        try:
            ram = int(_chay('sysctl', '-n', 'hw.memsize').strip()) / 2 ** 30
        except ValueError:
            pass
        m = re.search(r'total = ([\d.]+)M\s+used = ([\d.]+)M', _chay('sysctl', 'vm.swapusage'))
        if m and float(m.group(1)) > 0:
            swap = 100 * float(m.group(2)) / float(m.group(1))
    elif he.startswith('linux'):
        try:
            mi = {l.split(':')[0]: int(l.split()[1]) for l in open('/proc/meminfo') if len(l.split()) >= 2}
            ram = mi.get('MemTotal', 0) / 2 ** 20 or None
            if mi.get('SwapTotal'):
                swap = 100 * (mi['SwapTotal'] - mi.get('SwapFree', 0)) / mi['SwapTotal']
        except (OSError, ValueError):
            pass
    dang = C.dem_claude()
    return {'ram_gb': round(ram) if ram else None, 'loi': os.cpu_count(),
            'swap_pct': round(swap) if swap is not None else None, 'dang_chay': dang, 'he': he}


def _doc_goi():
    for f in (os.path.join(C.claude_dir(), '.claude.json'), os.path.expanduser('~/.claude.json')):
        try:
            tier = (json.load(open(f)).get('oauthAccount') or {}).get('organizationRateLimitTier') or ''
        except (OSError, ValueError):
            continue
        for khoa_, ten, n in GOI_N:
            if khoa_ in tier.lower():
                return ten, n
        return None, None
    return None, None


def tinh_n(ram_gb, swap_pct, goi_n):
    """N = min(theo RAM, theo gói); swap ≥80% → trừ 1; tối thiểu 1. Không đo được gì → 2."""
    ram_n = None if not ram_gb else (1 if ram_gb < 6 else 2 if ram_gb < 12 else 4 if ram_gb < 24 else 6)
    cac = [x for x in (ram_n, goi_n) if x]
    n = min(cac) if cac else 2
    if swap_pct is not None and swap_pct >= 80:
        n -= 1
    return max(1, n), ram_n


def cmd_may(_a):
    m = _do_may()
    goi, goi_n = _doc_goi()
    n, ram_n = tinh_n(m['ram_gb'], m['swap_pct'], goi_n)
    phan = []
    if m['ram_gb']:
        phan.append(f"{m['ram_gb']} GB RAM")
    if m['loi']:
        phan.append(f"{m['loi']} lõi")
    if m['swap_pct'] is not None:
        phan.append(f"bộ nhớ tạm (swap) đang dùng {m['swap_pct']}%")
    phan.append(f'gói {goi}' if goi else 'chưa rõ gói')
    if m['dang_chay'] is not None:
        phan.append(f"đang mở {m['dang_chay']} việc Claude")
    print(C.vi('Máy: ', 'Machine: ') + (' · '.join(phan) if m['ram_gb'] else 'chưa đo được RAM · ' + ' · '.join(phan)))
    print(f'Tối ưu: tối đa {n} việc Claude cùng lúc (cửa sổ + việc chạy nền + trợ lý con; việc nặng như '
          f'điều khiển Chrome/trình duyệt tính là 2).')
    ly = []
    if ram_n:
        ly.append(f"RAM {m['ram_gb']} GB hợp {ram_n}")
    if goi_n:
        ly.append(f'gói {goi} hợp {goi_n}')
    vi_sao = ' · '.join(ly) + ' → lấy số nhỏ hơn' if len(ly) == 2 else (' · '.join(ly) or 'không đo được máy → dùng mức an toàn 2')
    if not goi_n:
        vi_sao += ' (chưa rõ gói nên chỉ tính theo RAM)' if ram_n else ''
    if m['swap_pct'] is not None and m['swap_pct'] >= 80:
        vi_sao += f" · swap {m['swap_pct']}% (máy đang thiếu RAM) → bớt 1"
    if m['dang_chay'] and m['dang_chay'] > n:
        vi_sao += f". Đang mở {m['dang_chay']} > {n} → đóng bớt {m['dang_chay'] - n} cho đỡ treo máy và đỡ hết lượt sớm"
    print('Vì sao: ' + vi_sao + '.')
    os.makedirs(C.nha(), exist_ok=True)
    C.ghi_json(C.p('may.json'), dict(m, goi=goi, n=n, luc=C.bay_gio().isoformat(timespec='minutes')))


LENH = {'cai': cmd_cai, 'viec': cmd_viec, 'hoi': cmd_hoi, 'ghi': cmd_ghi, 'cho': cmd_cho, 'tong-ket': cmd_tong_ket,
        'da-tra': cmd_da_tra, 'lan': cmd_lan, 'sua': cmd_sua, 'may': cmd_may}


def main(argv):
    if not argv or argv[0] in ('-h', '--help', 'help') or argv[0] not in LENH:
        print(__doc__)
        return 0 if argv and argv[0] in ('-h', '--help', 'help') else (1 if argv else 0)
    try:
        LENH[argv[0]](list(argv[1:]))
    except SV.LoiSo as e:
        loi(str(e))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
