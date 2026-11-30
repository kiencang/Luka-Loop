# Bộ chuyển đổi môi trường: OpenCode

> **Chỉ áp dụng khi agent đang chạy trong OpenCode** — dấu hiệu: prompt hệ thống nêu agent chạy trong OpenCode và có khối `<env>` với `Working directory` / `Workspace root folder`. Agent khác **bỏ qua toàn bộ tệp này**. OpenCode tự nạp `AGENTS.md` nhưng không tự nạp tệp này: đọc nó ngay trong lượt Bước 1.
>
> Tệp gom các chi tiết phụ thuộc vào cách OpenCode vận hành. Khi OpenCode thay đổi, chỉ cần sửa tệp này, không phải sửa `SKILL.md`.

## 1. Lấy tệp PDF (quan trọng nhất)

**Tệp PDF tải lên khung chat không dùng được cho các công cụ.** OpenCode chỉ đưa cho agent nội dung đã đọc sẵn (chữ và ảnh từng trang) nằm trong tin nhắn: agent không nhận được byte của tệp, đường dẫn hay tên tệp gốc. Đã kiểm tra thư mục tạm của OpenCode, thư mục dữ liệu của OpenCode và workspace: không có bản sao tệp PDF nào trên đĩa. Các lệnh `-PdfPath` (tách ảnh, `RenderPages`) cần tệp thật nên không chạy được từ tệp đính kèm.

Cách xử lý, theo thứ tự:

1. **Người dùng nêu tên hoặc đường dẫn tệp** (`input\bao-cao.pdf`, `@input/bao-cao.pdf`...): dùng đúng đường dẫn đó cho `-PdfPath` (Bước 1, Trường hợp 2).
2. **Người dùng chỉ mô tả vị trí** (vd "file trong thư mục input"): tìm tệp `.pdf` trong đúng thư mục đó **một lần**; có nhiều tệp thì hỏi người dùng chọn tệp nào, không tự đoán.
3. **Người dùng chỉ đính kèm trong khung chat và không nêu tệp trên đĩa:** **dừng ở Bước 1**, không dịch, và đề nghị người dùng đặt tệp PDF vào thư mục `input\` của dự án rồi cho biết tên tệp. Có thể dùng mẫu câu sau:

   > Tôi không lưu được tệp PDF đính kèm trong khung chat ra đĩa (OpenCode chỉ cho tôi đọc nội dung, không cấp tệp), nên chưa tách được hình và chưa chạy được các công cụ. Bạn vui lòng đặt tệp PDF vào thư mục `input\` của dự án rồi cho tôi biết tên tệp.

- **Không** tự `glob`/liệt kê toàn workspace để đoán tệp trùng với tệp đính kèm (như `demo\`, `tests\`), **không** đọc `opencode.db` hay các tệp dữ liệu của OpenCode, và **không** lấy một tệp trong `input\` chỉ vì tên gần giống. Nếu nghi ngờ một tệp trong workspace là bản trùng, nêu tên tệp đó cho người dùng và chờ xác nhận; sau khi được xác nhận, đối chiếu số trang và số hình ở Bước 1 với nội dung đang có trong chat trước khi dịch.
- **Không** dịch trực tiếp từ nội dung trong khung chat khi chưa có tệp trên đĩa: agent không xuất được ảnh trang ra đĩa nên bản dịch sẽ mất hình, bảng ảnh và không có tên tệp để đặt tên đầu ra. Chỉ làm vậy khi người dùng đồng ý rõ sau khi được báo trước những mất mát đó.
- **Tên tệp đầu ra** (Bước 4) lấy theo tên tệp trong `input\` (hoặc đường dẫn người dùng nêu), trừ khi người dùng chỉ định tên khác.
- *Ghi chú bảo trì:* các nhận định trên dựa vào quan sát trên OpenCode hiện tại. Khi OpenCode có cách lưu tệp đính kèm ra đĩa (plugin, hook hoặc cấu hình), thay mục này bằng lệnh/đường dẫn tương ứng, giống `-TranscriptPath` của Antigravity.

## 2. Chạy lệnh công cụ

- Dùng công cụ `shell` (chạy `pwsh` trên Windows). Chạy **nguyên văn** các lệnh `tools\*.ps1` trong `SKILL.md` (chỉ thay giá trị trong `<...>`), bọc đường dẫn bằng ngoặc đơn `'...'`.
- **Mỗi lệnh chạy riêng một lần gọi**, không nối nhiều lệnh bằng `;`, `&&` hay `|`, và không thêm lệnh `echo` phân cách.
- Công cụ `shell` có thời gian chờ mặc định 120 giây; lệnh Bước 4 (có xuất PDF bằng Edge/Chrome) có thể lâu hơn: đặt `timeout` khoảng 240000 ms.
- Lệnh có thể chạy song song khi độc lập với nhau (vd lệnh tách ảnh Bước 1 và việc đọc tệp SI): gọi cùng một lượt.

## 3. Đọc nội dung PDF

- Khi nội dung và ảnh từng trang đã có sẵn trong tin nhắn của người dùng, **không đọc lại tệp PDF**; chỉ cần tệp trên đĩa cho các lệnh tách ảnh và đóng gói (mục 1).
- Khi nội dung chưa có trong ngữ cảnh: đọc cả tệp bằng `read` với đường dẫn PDF. Công cụ `read` trong OpenCode hỗ trợ đọc trực tiếp tệp `.pdf` (tự động trích xuất cả lớp chữ OCR lẫn hình ảnh từng trang vào ngữ cảnh) và xem trực tiếp tệp ảnh (`.png`, `.jpg`), giúp đối chiếu chính xác chữ, số liệu và hình ảnh; chỉ khi `read` báo lỗi không mở được tệp mới cần làm theo mục "Agent không đọc trực tiếp được PDF" trong `SKILL.md` (`RenderPages` theo cụm `5–8` trang rồi `read` từng ảnh `work\pages\page_<p>.png`).
- Không tự cài phần mềm, không gọi `python`/`pip`.

## 4. Ánh xạ thao tác trong `SKILL.md` sang công cụ OpenCode

| Cách viết trong `SKILL.md` | Công cụ OpenCode |
| :--- | :--- |
| "đọc tệp", "đọc trọn 1 lần" (các tệp SI) | `read` chỉ với `path`, không kèm `offset`/`limit` |
| "đọc theo từng đoạn" (`manifest.json` lớn, `work\translated.md` dài) | `read` với `offset`/`limit` |
| "mở xem song song" các ảnh đã tách | Nhiều lệnh `read` trong **cùng một lượt**, mỗi lệnh một đường dẫn ảnh cụ thể, không dùng ký tự đại diện `*` (công cụ `read` nạp trực tiếp hình ảnh để mô hình đa phương thức quan sát và đối chiếu) |
| "ghi nối dần" vào `work\draft.html` / `work\translated.md` / `work\glossary.md` | Lô đầu: `write` tạo tệp và đặt dòng đánh dấu `<!-- LUKA-CONTINUE -->` ngay trước phần đóng (`</article></body></html>` hoặc cuối tệp Markdown). Mỗi lô sau: `edit` thay đúng dòng đánh dấu bằng nội dung lô mới **kèm lại** dòng đánh dấu. Lô cuối: `edit` thay dòng đánh dấu bằng nội dung lô cuối **không** kèm lại dòng đánh dấu và **không** viết lại phần đóng (phần đóng đã nằm sẵn sau dòng đánh dấu); không để sót hai lần `</body></html>` |
| "đọc lại `work\glossary.md`" ở mỗi lô sau (tài liệu dài) | `read` tệp đó **trước khi dịch** từng lô từ Lô 2, rồi `edit` thay dòng đánh dấu (hoặc nối thêm vào cuối) để ghi các thuật ngữ mới của lô; không bỏ bước này dù nội dung cả tài liệu đã nằm trong ngữ cảnh |
| Tìm tệp (vd tệp `.pdf` trong `input\`) | `glob` với `pattern` giới hạn trong đúng thư mục, không quét toàn workspace |

- **Giới hạn của `read`:** Công cụ `read` của OpenCode mặc định và giới hạn trần 2.000 dòng mỗi lần gọi; các tệp SI đều nhỏ hơn 400 dòng nên luôn đọc trọn 1 lần an toàn. Với các tệp nháp dài hơn 2.000 dòng khi cần đọc lại, dùng `read` kèm `offset` và `limit`.
- Công cụ `edit` yêu cầu `oldString` xuất hiện đúng một lần: dòng đánh dấu `LUKA-CONTINUE` chỉ được xuất hiện một lần trong tệp.
- Các lần gọi công cụ độc lập (vd nhiều `read` ảnh) đặt trong cùng một lượt; các bước phụ thuộc nhau thì đợi kết quả.
