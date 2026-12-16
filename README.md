# Tối ưu token — Mức 2: bớt phải canh Claude từng bước

Mức 1 giúp lượt dùng Claude kéo dài hơn. **Mức 2 giúp bạn khỏi phải ngồi canh**: nói 1 lần là máy nhớ, Claude hỏi
gom 1 lần rồi tự làm tới đích, bạn điều khiển được từ điện thoại, cuối ngày nhận 1 tin tổng kết.

Dành cho: gói Claude trả phí (Pro trở lên), dùng **Claude Code** trên máy tính (app Claude → tab Code, hoặc
Terminal). **Cần cài Mức 1 trước.** Mọi phần chạy ngoài model → **0 token** cho phần máy tự làm; chỉ vài dòng nhắc
được chèn vào khi cần (số đo ở cuối trang).

## Cài 1 câu

Tải file [`toi-uu-token-muc2-CAI-DAT.txt`](https://github.com/Toi-uu-token/toi-uu-token-muc2/raw/main/dist/toi-uu-token-muc2-CAI-DAT.txt) về máy (cần Mức 1 trước: [toi-uu-token](https://github.com/Toi-uu-token/toi-uu-token)), mở app Claude → tab **Code** → chọn **Local** và một thư mục bất kỳ, chép nguyên câu dưới dán vào và gửi.
Bấm link mà thấy trang toàn chữ → chuột phải → **Lưu thành (Save As)** vào thư mục Tải về. Mac hiện hộp hỏi cài
**Command Line Tools** → bấm **Cài (Install)**, chờ xong rồi gửi lại câu.

```
Cài giúp tôi gói "Tối ưu token Mức 2". File cài tên bắt đầu bằng toi-uu-token-muc2-CAI-DAT, thường ở thư mục Tải về (Downloads) hoặc Zalo Received Files — không thấy thì tìm trong thư mục nhà, lấy file mới nhất. CHƯA cài gì cho tới khi tôi gõ "ok":
1. Bạn đang chạy trên máy tính của tôi hay máy chủ Cloud? Nếu Cloud → dừng, bảo tôi mở app Claude trên máy tính → tab Code → chọn Local rồi dán lại tin này.
2. Soi an toàn, KHÔNG chạy file: giải nén phần sau dòng __GOI__ ra một thư mục tạm, đọc các script. Báo 3 dòng: có gọi mạng không · có xoá/sửa file ngoài các chỗ của gói (~/.claude, ~/.toi-uu-token-muc2, thư mục tạm) không · có đụng mật khẩu, khoá bí mật không.
3. Kiểm máy đã có Mức 1 chưa: thư mục ~/.toi-uu-token HOẶC plugin toi-uu-token trong ~/.claude/settings.json (cài bằng /plugin). Chưa có cả hai → dừng, bảo tôi cài Mức 1 trước.
4. Tóm tắt tối đa 5 dòng rồi chờ. Tôi gõ "ok" → chạy file bằng bash, báo kết quả, rồi làm luôn theo ~/.toi-uu-token-muc2/commands/bat-dau.md (chỗ ${CLAUDE_PLUGIN_ROOT} là ~/.toi-uu-token-muc2).
```

Cài xong Claude hỏi bạn **2 câu trong 1 tin**: tổng kết hiện lúc mấy giờ (mặc định sau 21:00) · bạn điều khiển ở
**máy tính hay điện thoại** (mặc định máy tính). Muốn hỏi lại lúc nào cũng được: gõ `/toi-uu-token-muc2:bat-dau`.

Tự cài bằng tay (không qua Claude): `bash ~/Downloads/toi-uu-token-muc2-CAI-DAT.txt`. Chạy lại file = cập nhật.

## 5 phần chính

### ① Sổ nhắc việc — nói 1 lần, tới hạn máy nhắc
Bạn nói với Claude như nói với thư ký: *"nhắc tôi gia hạn tên miền thứ Sáu tuần sau"*. Claude tự tính ngày, ghi sổ,
báo lại 1 dòng. Tới hạn, mở Claude là dòng đầu tiên hiện `🔔 Đến hạn: Gia hạn tên miền (hạn 18/12)`.

- Ví dụ: hôm nay thứ Ba 15/12, bạn nói "nhắc tôi đóng tiền nhà ngày 31 hằng tháng" → sổ ghi 31/12, lặp hằng tháng.
  Tháng 2 không có ngày 31 → máy nhắc ngày 28 cho chắc, không bao giờ bỏ sót.
- Làm xong: nói "xong việc đóng tiền nhà" → việc lặp tự dời sang kỳ sau, việc 1 lần thì gạch khỏi sổ.
- **Với bạn:** khỏi ghi giấy, khỏi nhớ. Quên mở Claude 2 ngày → dòng nhắc ghi rõ "(trễ 2 ngày)".

### ② Chỉ hỏi câu không quay lại được — còn lại Claude tự chọn, tối báo
Khi bạn giao việc dài (tin từ 150 ký tự), máy nhắc Claude: mở đầu bằng 3 dòng suy nghĩ — **⚡ Vật lý** (con số đo
được cho 1 việc, vd "mỗi trang mất ~5 phút") · **✂️ Tối giản** (bỏ bớt gì) · **⚖️ 80/20** (chỗ tắc lớn nhất + 20%
việc gỡ được nó) — rồi làm một mạch. **Chỉ hỏi bạn câu không quay lại được** (xoá file · tiền · gửi ra ngoài · không
làm lại được), gom 1 tin, câu nào cũng có sẵn đáp án mặc định.

- Ví dụ: "làm lại trang bán hàng" → màu nút mua sai thì sửa lại được → Claude **không hỏi**, tự chọn xanh lá, làm
  tiếp, ghi lại câu "Màu nút mua: A xanh lá (đang dùng) · B cam". Tối, tổng kết ngày hiện câu này; muốn cam thì
  trả lời "1B".
- "Xoá 30 sản phẩm cũ" → không lấy lại được → Claude **hỏi trước**, không tự chọn.
- **Với bạn:** thay vì 8 lần bị hỏi lắt nhắt (mỗi lần phải quay lại máy), thường 0 lần; tối xem lại 1 lượt.
  Đây chỉ là **lời nhắc** cho Claude, không bao giờ chặn tin bạn gửi.

### ③ Điều khiển từ điện thoại
Để máy tính ở nhà, bạn nhắn Claude từ app Claude trên điện thoại (tính năng Remote Control của Claude Code).

- Bật: trong Claude Code trên máy tính gõ `/remote-control` (viết tắt `/rc`) → điện thoại mở app Claude → tab
  **Code** → chọn phiên vừa hiện. Máy tính phải **thức** (cắm sạc, tắt chế độ ngủ) — máy ngủ là mất kết nối.
- Lúc cài bạn chọn "điện thoại" (hoặc sau này nói "bật chế độ điện thoại") → máy dặn Claude: tự chạy lệnh, đừng bảo
  bạn "mở Terminal" hay "bấm Cmd+C"; file bạn cần xem thì gửi thẳng lên điện thoại (công cụ gửi file SendUserFile,
  nếu phiên có). Claude lỡ bảo bạn bấm phím → máy bắt Claude viết lại 1 lần. Việc thật sự phải ngồi máy (cắm USB…)
  → Claude ghi rõ **CẦN MÁY TÍNH** kèm lý do.
- **Với bạn:** đang ở ngoài vẫn giao việc, nhận kết quả, không bị kẹt ở câu "giờ bạn gõ lệnh này nhé".

### ④ Tổng kết 1 tin/ngày — trả lời "1A 2B" là xong
Lần đầu mở Claude sau 21:00 (đổi được), máy tự gom 1 tin (0 token, không cần Claude nghĩ):

```
📋 Tổng kết 15/12
✅ Xong: Sửa nút mua hàng · Viết trang giới thiệu
⏳ Đang dở: Trang câu hỏi thường gặp
❓ Cần bạn quyết (trả lời 1 lượt, vd "1B 2A"):
  1. Màu nút mua? — A Xanh lá (đang dùng) · B Cam
📅 Mai: Gửi hoá đơn (sổ hẹn)
```

- Bạn gõ `1B` → Claude đổi nút sang màu cam rồi đánh dấu đã xong. `1A` → giữ nguyên.
- Tối không mở Claude → sáng hôm sau mở là thấy "Tổng kết hôm qua". Mỗi ngày chỉ hiện 1 lần.
- Hôm đó không làm gì → không có tin nào (không làm phiền).
- **Với bạn:** 1 tin thay cho việc phải hỏi "hôm nay làm tới đâu rồi?", mọi việc chờ bạn quyết nằm chung 1 chỗ.

### ⑤ Luật nói 1 lần — mọi dự án cùng theo
Bạn nhắn "từ nay …", "lần sau nhớ …", "luôn luôn …" (hoặc "from now on", "always") → máy nhắc Claude ghi luật đó
vào file luật CHUNG `~/.claude/CLAUDE.md` (mục "Luật bạn dặn (Mức 2)"), không chỉ vào dự án đang mở.

- Ví dụ: ở dự án A bạn nói "từ nay trả lời ngắn" → sang dự án B, Claude cũng trả lời ngắn; không phải dặn lại.
- Luật chỉ đúng cho 1 dự án → Claude ghi vào CLAUDE.md của dự án đó. Claude báo lại 1 dòng "Đã ghi luật: …".

## ⑥ Tuỳ chọn: nhiều làn (mặc định TẮT)

Mở 2–5 cửa sổ Claude cùng lúc, mỗi cửa sổ làm 1 việc (gọi là "Bếp 1", "Bếp 2"…). Máy ghi cửa sổ nào đang sửa file nào:
Bếp 2 định sửa file Bếp 1 đang sửa → máy chặn lệnh sửa đó và bảo Bếp 2 làm phần khác. Mỗi bếp ghi bàn giao riêng
(`HANDOFF-bep-1.md`, `HANDOFF-bep-2.md`) để `/clear` rồi gõ "tiếp" không lẫn việc của nhau.

| | |
|---|---|
| **Lợi** | Làm song song (vd Bếp 1 viết trang chủ, Bếp 2 sửa lỗi giỏ hàng) · không cửa sổ nào ghi đè việc cửa sổ khác |
| **Hại** | Token tăng theo số cửa sổ — **5 cửa sổ ≈ 5 lần token**, hết lượt nhanh gấp 5 · người mới dễ rối (quên cửa sổ nào làm gì) |
| **Hợp với** | Người dùng nặng, quen Claude Code, gói lượt lớn. **Người mới: để tắt.** |

- Bật: nói "bật nhiều làn" (hoặc đặt biến `TOI_UU_TOKEN_NHIEU_LAN=1`). Tắt: "tắt nhiều làn".
- File tự nhả khi cửa sổ giữ nó đóng/`/clear`, hoặc sau 30 phút cửa sổ đó không sửa gì (`TOI_UU_TOKEN_LAN_PHUT`).
  Muốn giành lại ngay: nói "nhả file app.py".
- Giới hạn: máy chỉ canh lệnh sửa file của Claude (Edit/Write); lệnh shell tự ghi file (vd `echo > file`) không bị
  canh.

## Tắt từng phần

Nói với Claude (Claude tự chạy lệnh), có hiệu lực từ tin/phiên tiếp theo:

| Phần | Nói | Hoặc biến môi trường (`env` trong `~/.claude/settings.json`) |
|---|---|---|
| ① Sổ nhắc việc | "tắt sổ việc" | `TOI_UU_TOKEN_NO_SOVIEC=1` |
| ② Hỏi gom | "tắt hỏi gom" | `TOI_UU_TOKEN_NO_HOIGOM=1` |
| ③ Điện thoại | "tắt chế độ điện thoại" | `TOI_UU_TOKEN_NO_DIENTHOAI=1` |
| ④ Tổng kết | "tắt tổng kết" · đổi giờ: "tổng kết lúc 20:00" | `TOI_UU_TOKEN_NO_TONGKET=1` |
| ⑤ Luật nói 1 lần | "tắt luật nói 1 lần" | `TOI_UU_TOKEN_NO_LUAT=1` |
| ⑥ Nhiều làn | "tắt nhiều làn" | `TOI_UU_TOKEN_NO_NHIEULAN=1` |
| Cả Mức 2 | — | `TOI_UU_TOKEN_NO_MUC2=1` (`TOI_UU_TOKEN_OFF=1` tắt cả Mức 1 lẫn 2) |

Xem đang bật gì: nói "Mức 2 đang bật gì". Chữ tiếng Anh: `TOI_UU_TOKEN_LANG=en`. Tin dài bao nhiêu thì nhắc hỏi gom:
`TOI_UU_TOKEN_RESTATE_CHARS` (mặc định 150, dùng chung với Mức 1).

## Gỡ

Nói "gỡ Mức 2", hoặc chạy `bash ~/.toi-uu-token-muc2/tools/uninstall.sh`. Gỡ plugin + thư mục cài, **giữ** sổ của
bạn (`~/.claude/toi-uu-token-muc2`) và **không đụng Mức 1** (cuối lệnh in "✅ Mức 1 còn nguyên: N móc").

## Dữ liệu ở đâu · an toàn

- Tất cả nằm trên máy bạn: `~/.claude/toi-uu-token-muc2/` — `cai_dat.json` (bật/tắt), `so_viec.json` (sổ nhắc),
  `nhat_ky.tsv` + `cho_quyet.tsv` (xong/dở, câu chờ quyết — tự xoá dòng cũ hơn 60 ngày), `tong_ket_<ngày>.json`.
- **Không gọi mạng**, chỉ dùng Python có sẵn (3.9+). Mỗi móc lỗi gì cũng tự bỏ qua, không bao giờ chặn bạn gõ.
- File sổ hỏng (vd sửa tay sai) → dòng đầu phiên báo ⚠️, nói "sửa sổ Mức 2" → máy cất bản hỏng, cứu phần còn đọc
  được.
- Hai cửa sổ cùng ghi sổ → có khoá file, không mất dòng.

## Tốn bao nhiêu token

Phần máy làm (ghi sổ, gom tổng kết, canh file) = 0 token. Chỉ phần chữ chèn vào cho Claude đọc mới tính (đo bằng
`tests/test_muc2.py`, ước token ≈ ký tự ÷ 3 với tiếng Việt có dấu):

| Lúc nào | Chữ chèn | ≈ token |
|---|---|---|
| Tin ngắn ("ok", "tiếp", lệnh `/`) | 0 | 0 |
| Tin dài (≥150 ký tự) → nhắc hỏi gom | ~630 ký tự | ~200 |
| Mở phiên, không có gì báo | 0 | 0 |
| Mở phiên, nặng nhất (7 việc đến hạn + tổng kết 6 câu + điện thoại + nhiều làn) | ~1.700 ký tự, ≤15 dòng | ~570 |

Ví dụ: 1 ngày 20 tin dài + 3 lần mở phiên ≈ 20×200 + 3×300 ≈ 5.000 token — chưa bằng 1 lần Claude đọc 1 file
code 400 dòng. Đổi lại bạn bớt được các lượt hỏi qua hỏi lại (mỗi lượt Claude đọc lại cả cuộc chat, thường 20–60k
token).

## Ghi chú

- Điện thoại: máy tính phải bật và thức suốt lúc bạn điều khiển từ xa.
- Windows: dùng qua WSL (khoá file chống ghi trùng cần Mac/Linux/WSL).
- Ngày thứ 7 sau khi cài, máy hiện 1 tin cảm ơn duy nhất: giới thiệu Mức 3 (đang làm) + dòng ủng hộ tuỳ hỉ (VietQR).
  Tắt cả tin: `TOI_UU_TOKEN_NO_DAY7=1` · chỉ bỏ dòng ủng hộ: `TOI_UU_TOKEN_NO_DONATE=1`. Mức 1 vừa hiện tin của nó thì Mức 2 đợi hôm sau.
- Mức 3 chưa phát hành; ra sẽ đăng ở https://github.com/Toi-uu-token.
- Tự kiểm: `python3 -m pytest tests -q` (hoặc `python3 tests/test_muc2.py`).
