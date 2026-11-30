# Bộ chuyển đổi môi trường: OpenCode

> **Chỉ áp dụng khi agent đang chạy trong OpenCode** — dấu hiệu: prompt hệ thống nêu agent chạy trong OpenCode và có khối `<env>` với `Working directory` / `Workspace root folder`. Agent khác **bỏ qua toàn bộ tệp này**. OpenCode tự nạp `AGENTS.md` nhưng không tự nạp tệp này: đọc nó ngay trong lượt Bước 1.
>
> Tệp gom các chi tiết phụ thuộc vào cách OpenCode vận hành. Khi OpenCode thay đổi, chỉ cần sửa tệp này, không phải sửa `SKILL.md`.

## 1. Lấy tệp PDF (quan trọng nhất)

**Tệp đính kèm trong khung chat không phải là tệp trên đĩa.** OpenCode nhúng nội dung tệp vào bản ghi phiên; bản thân tệp không nằm trong workspace, nên các lệnh `-PdfPath` (tách ảnh, `RenderPages`) chỉ chạy được khi có đường dẫn tới tệp thật. Agent nhận được một trong hai dạng, tùy model đang dùng:

- **Model có PDF input:** nhận nội dung tệp (chữ và ảnh từng trang) nhưng **không** nhận tên hay đường dẫn, và không ghi được ảnh trang ra đĩa.
- **Model không có PDF input:** nhận một dòng ghi chú `Attached file:` kèm đường dẫn tuyệt đối của tệp gốc nhưng **không** nhận nội dung.

Cách xử lý, theo thứ tự:

1. **Người dùng nêu tên hoặc đường dẫn tệp** (`input\bao-cao.pdf`, `@input/bao-cao.pdf`...): dùng đúng đường dẫn đó cho `-PdfPath` (Bước 1, Trường hợp 2).
2. **Tin nhắn có dòng `Attached file:` kèm đường dẫn:** kiểm tra tệp còn tồn tại (vd `Test-Path '<đường dẫn>'`) rồi dùng chính đường dẫn đó cho `-PdfPath`, không cần chép vào `input\`. Tệp không còn ở đường dẫn đó thì chuyển sang bước 4.
3. **Người dùng chỉ mô tả vị trí** (vd "file trong thư mục input"): tìm tệp `.pdf` trong đúng thư mục đó **một lần**; có nhiều tệp thì hỏi người dùng chọn tệp nào, không tự đoán.
4. **Không có đường dẫn dùng được** (model có PDF input, hoặc tệp đã di chuyển): **dừng ở Bước 1**, không dịch, và đề nghị người dùng cho đường dẫn tệp gốc hoặc đặt tệp PDF vào thư mục `input\` của dự án. Có thể dùng mẫu câu sau:

   > Tôi không có tệp PDF trên đĩa nên chưa tách được hình và chưa chạy được các công cụ. Bạn vui lòng cho tôi đường dẫn tới tệp PDF gốc, hoặc đặt tệp vào thư mục `input\` của dự án rồi cho tôi biết tên tệp.

- **Không** kết luận tệp rỗng hay "PDF scan không có chữ" khi không thấy nội dung: nếu tin nhắn có tệp đính kèm mà agent không nhận được cả nội dung lẫn đường dẫn, báo người dùng đổi sang model khác hoặc đặt tệp vào `input\`.
- **Không** tự `glob`/liệt kê toàn workspace để đoán tệp trùng với tệp đính kèm (như `demo\`, `tests\`), **không** đọc `opencode.db` hay các tệp dữ liệu của OpenCode (dữ liệu phiên riêng tư, schema nội bộ), và **không** lấy một tệp trong `input\` chỉ vì tên gần giống. Nếu nghi ngờ một tệp trong workspace là bản trùng, nêu tên tệp đó cho người dùng và chờ xác nhận; sau khi được xác nhận, đối chiếu số trang và số hình ở Bước 1 với nội dung đang có trong chat trước khi dịch.
- **Không** dịch trực tiếp từ nội dung trong khung chat khi chưa có tệp trên đĩa: agent không xuất được ảnh trang ra đĩa nên bản dịch sẽ mất hình, bảng ảnh và không có tên tệp để đặt tên đầu ra. Chỉ làm vậy khi người dùng đồng ý rõ sau khi được báo trước những mất mát đó.
- **Tên tệp đầu ra** (Bước 4) lấy theo tên tệp trong `input\` (hoặc đường dẫn người dùng nêu, hoặc đường dẫn trong ghi chú `Attached file:`), trừ khi người dùng chỉ định tên khác.
- *Ghi chú bảo trì:* khi OpenCode có cơ chế lưu tệp đính kèm ra đĩa (plugin, hook hoặc cấu hình), thêm bước chép tệp vào `work\` và ưu tiên đường dẫn đó; giữ nguyên thứ tự xử lý trên làm phương án dự phòng.

## 2. Chạy lệnh công cụ

- Dùng công cụ `shell` (chạy `pwsh` trên Windows). Chạy **nguyên văn** các lệnh `tools\*.ps1` trong `SKILL.md` (chỉ thay giá trị trong `<...>`), bọc đường dẫn bằng ngoặc đơn `'...'`.
- **Mỗi lệnh chạy riêng một lần gọi**, không nối nhiều lệnh bằng `;`, `&&` hay `|`, và không thêm lệnh `echo` phân cách.
- Công cụ `shell` có thời gian chờ mặc định 120 giây; lệnh Bước 4 (có xuất PDF bằng Edge/Chrome) có thể lâu hơn: đặt `timeout` khoảng 240000 ms.
- Lệnh có thể chạy song song khi độc lập với nhau (vd lệnh tách ảnh Bước 1 và việc đọc tệp SI): gọi cùng một lượt.

## 3. Đọc nội dung PDF

- Khi nội dung và ảnh từng trang đã có sẵn trong tin nhắn của người dùng, **không đọc lại tệp PDF**; chỉ cần tệp trên đĩa cho các lệnh tách ảnh và đóng gói (mục 1).
- Khi nội dung chưa có trong ngữ cảnh: đọc cả tệp bằng `read` với đường dẫn PDF **khi model có PDF input** — `read` trả về cả lớp chữ lẫn hình ảnh từng trang, giúp đối chiếu chính xác chữ, số liệu và hình ảnh. Nếu `read` báo `this model does not support pdf input`, model đang dùng chỉ có image input: đó **không** phải lỗi tệp và **không** được kết luận PDF rỗng — chuyển ngay sang `RenderPages` theo cụm `5–8` trang rồi `read` từng ảnh `work\pages\page_<p>.png` (mục "Agent không đọc trực tiếp được PDF" trong `SKILL.md`). `read` xem trực tiếp được tệp ảnh (`.png`, `.jpg`) khi model có image input; nếu cả `read` ảnh cũng báo lỗi cùng dạng thì model không có image input — báo người dùng đổi sang model khác.
- `read` tệp PDF và ảnh đọc **trọn tệp trong một lần gọi**: không cắt trang, không cắt byte và bỏ qua `offset`/`limit` — nên không có nguy cơ dịch thiếu trang mà không biết. Giới hạn duy nhất là kích thước tệp: quá `20 MiB` (`20.971.520` byte) thì `read` báo `Media exceeds 20971520 byte ingestion limit: <đường dẫn>`; gặp thông báo đó thì chuyển sang `RenderPages` theo cụm `5–8` trang (mục "Agent không đọc trực tiếp được PDF" trong `SKILL.md`), **không** kết luận tệp hỏng.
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

- **Giới hạn của `read`:** mỗi lần gọi đọc tối đa **2.000 dòng và 50 KiB** nội dung (ngưỡng nào tới trước thì dừng; luôn cắt trọn dòng). Các tệp SI đều dưới 300 dòng và ~42 KB nên luôn đọc trọn 1 lần an toàn. Dòng văn xuôi tiếng Việt rất dài nên **số dòng không phải thước đo tốt**: bản dịch ~10 trang đã ~66 KB (chỉ ~700–900 dòng) và bị cắt ở khoảng trang 8. Khi cần đọc lại `work\translated.md`, `manifest.json` hay tệp nháp lớn, luôn truyền `offset`/`limit` và đọc tiếp theo gợi ý `[Output truncated. Continue reading with offset: N]`; đừng chờ tới 2.000 dòng. `read` in kèm số thứ tự dòng (`12: ...`), nên `oldString` của `edit` phải là văn bản thuần, không kèm tiền tố số dòng.
- Công cụ `edit` yêu cầu `oldString` xuất hiện đúng một lần: dòng đánh dấu `LUKA-CONTINUE` chỉ được xuất hiện một lần trong tệp.
- Các lần gọi công cụ độc lập (vd nhiều `read` ảnh) đặt trong cùng một lượt; các bước phụ thuộc nhau thì đợi kết quả.
