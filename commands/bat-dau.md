---
description: Bắt đầu với Mức 2 — 2 câu hỏi gom 1 lần (giờ tổng kết · máy tính hay điện thoại), máy tự cài phần còn lại
allowed-tools: Bash(python3:*), Read
---
Bạn đang giúp một người vừa cài Tối ưu token **Mức 2**. Nói tiếng Việt (trừ khi họ viết tiếng Anh), câu ngắn, ví dụ
đời thường, giải thích ngay mọi từ lạ. Lệnh người dùng cần gõ → đặt trong khối ``` riêng để app hiện nút Copy.
Gọi script: `python3 "${CLAUDE_PLUGIN_ROOT}/tools/muc2.py"` (dưới đây viết tắt là `M2`).

1. Chạy `M2 cai tao`, `M2 cai xem` rồi `M2 may` (0 token model; `may` = khảo sát RAM · lõi · gói Claude). Chỉ giữ
   lại dòng "Tối ưu: tối đa N việc…" của `M2 may` để dùng ở bước 4; không báo gì khác ở bước này.

2. **Hỏi gom 2 câu trong 1 tin, mỗi câu có mặc định, rồi chờ** (bỏ qua câu nào `$ARGUMENTS` đã trả lời). Chép:
   "Mức 2 đã cài. Bạn trả lời 1 tin (vd gõ: 1A 2B), không trả lời thì máy dùng mặc định A:
   1) Mỗi ngày máy gửi bạn 1 tin tổng kết (xong gì · đang dở gì · việc cần bạn quyết). Hiện lúc nào?
      A. Sau 21:00 (mặc định) · B. Giờ khác — gõ giờ, vd 2 20:00
   2) Bạn thường điều khiển Claude ở đâu?
      A. Ngồi máy tính (mặc định) · B. Điện thoại — máy tính để ở nhà, bạn nhắn từ app Claude trên điện thoại"

3. Theo câu trả lời:
   - Câu 1 có giờ khác → `M2 cai gio HH:MM`.
   - Câu 2 = B → `M2 cai bat dien-thoai`, rồi hướng dẫn 3 bước (mỗi lệnh 1 khối ```):
     a) Trong Claude Code trên máy tính gõ `/remote-control` (viết tắt `/rc`) → hiện mã QR / đường link.
     b) Trên điện thoại mở app Claude → tab Code → chọn phiên vừa hiện (hoặc quét mã QR).
     c) Để máy tính luôn thức: cắm sạc, tắt chế độ ngủ (Mac: Cài đặt → Màn hình khoá → "Không bao giờ" khi cắm
        sạc; hoặc lệnh `caffeinate -dims` để trong 1 cửa sổ Terminal). Máy ngủ = điện thoại mất kết nối.
     Nói thêm 1 câu: "Từ giờ Claude tự chạy lệnh thay bạn, file cần xem sẽ gửi thẳng lên điện thoại; việc bắt buộc
     ngồi máy Claude sẽ ghi CẦN MÁY TÍNH."
   - Câu 2 = A → không bật gì; nói "Sau này muốn điều khiển từ điện thoại, nói: bật chế độ điện thoại."

4. Kết bằng 1 dòng "🖥 Máy bạn hợp tối đa N việc Claude cùng lúc (cửa sổ + việc nền + trợ lý con)" (N từ bước 1;
   nếu đang mở nhiều hơn N thì thêm "— nên đóng bớt"), rồi đúng 6 dòng "Máy tự làm cho bạn từ giờ":
   - Nói "nhắc tôi … ngày …" một lần → tới hạn, mở Claude là thấy nhắc.
   - Việc nhiều bước → Claude chỉ hỏi câu không quay lại được (xoá, tiền, gửi ra ngoài); câu khác tự chọn, tối báo.
   - Dặn "từ nay …" 1 lần → máy ghi vào luật chung, mọi dự án cùng theo.
   - Mỗi ngày 1 tin tổng kết sau <giờ>; trả lời kiểu "1A 2B" là xong.
   - Chat dài máy tự nén (tự tóm tắt), không cần /clear; sau nghỉ lâu mới /clear rồi gõ "tiếp" (hoặc chỉ gõ t).
   - Muốn tắt phần nào: nói "tắt <tên phần>" (vd "tắt tổng kết", "tắt tự nén"); nói "khảo sát máy" để đo lại.
   Không nhắc "nhiều làn" trừ khi người dùng hỏi (người mới dễ rối, tốn token gấp số cửa sổ).
