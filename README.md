# Luka-Loop

Công cụ cho AI Agent trên Windows: dịch tài liệu PDF từ tiếng Anh sang tiếng Việt, xuất bản dịch ở cả hai định dạng HTML và PDF.

![Bản gốc tiếng Anh (trái) và bản dịch tiếng Việt giữ bố cục (phải)](demo/demo-2.png)

> [!TIP]
> ### ⬇️ Tải Luka-Loop: [luka-loop-win-x64.zip](https://github.com/kiencang/Luka-Loop/releases/latest/download/luka-loop-win-x64.zip)
> ![Tổng lượt tải](https://img.shields.io/github/downloads/kiencang/Luka-Loop/total?label=L%C6%B0%E1%BB%A3t%20t%E1%BA%A3i&color=brightgreen)<br>
> Luôn là bản mới nhất. Nếu mở trang [GitHub Releases](https://github.com/kiencang/Luka-Loop/releases), hãy chọn tệp **`luka-loop-win-x64.zip`** trong mục **Assets**, không tải `Source code (zip)` vì gói mã nguồn thô từ Git không kèm sẵn `extract_assets.exe`.

> [!IMPORTANT]
> Người dùng không nên tải lên nội dung vi phạm bản quyền hoặc các chính sách khác của Google hoặc các Agent tương tự. Xem thêm chính sách của Google tại đây: [https://policies.google.com/terms/generative-ai/use-policy](https://policies.google.com/terms/generative-ai/use-policy)

Công cụ AI Agent tự động dịch tài liệu PDF từ tiếng Anh sang tiếng Việt. Không yêu cầu cài thêm bất cứ phần mềm hỗ trợ nào (ngoài công cụ này và phần mềm desktop Agent mà bạn hay dùng). Chỉ cần mở thư mục trên các agent như [Antigravity](https://antigravity.google/), [Claude Code](https://claude.com/product/claude-code), [OpenCode](https://opencode.ai/) là bắt đầu dùng được ngay. Một số agent khác mà bạn có thể thử là [Cursor](https://cursor.com/) và [Goose](https://goose-docs.ai/).

## Bắt đầu nhanh
1. **Tải** gói [luka-loop-win-x64.zip](https://github.com/kiencang/Luka-Loop/releases/latest/download/luka-loop-win-x64.zip).
2. **Giải nén** file zip đó ở bất kỳ thư mục làm việc nào mà bạn muốn, nhớ chọn tùy chọn **`Extract Here`**. Mở thư mục `luka-loop` vừa giải nén, thấy ngay file có tên `AGENTS.md` nghĩa là bạn đã giải nén thành công (nếu thích, bạn có thể đổi tên thư mục `luka-loop` sang tên khác cũng không vấn đề gì).
3. **Mở thư mục** `luka-loop` trong Agent bạn dùng: [Antigravity](#dùng-với-antigravity), [Claude Code](#dùng-với-claude-code) hoặc [OpenCode](#dùng-với-opencode).
4. **Tải file PDF lên** (hoặc đặt vào thư mục `input/`) rồi gõ [câu lệnh dịch](#câu-lệnh-cần-biết).

> [!WARNING]
> Nếu giải nén theo kiểu `Extract to` sẽ tạo thành 2 thư mục lồng nhau và sẽ không dùng được, nên bạn nhớ dùng `Extract Here` nhé!

## Câu lệnh cần biết
Bấm nút sao chép ở góc mỗi khung rồi dán vào khung chat của Agent.

### Dịch mặc định (bản đọc 1 cột)
```text
Dịch sang tiếng Việt.
```
Agent sẽ tiến hành dịch và gửi kết quả về ở cả 2 định dạng HTML và PDF. Định dạng HTML thường có kết quả hiển thị tốt hơn.

### Dịch giữ định dạng gốc
```text
Dịch sang tiếng Việt, giữ định dạng.
```
Dùng khi muốn bản dịch **giữ sát bố cục/thiết kế gốc** của từng trang của PDF (sách, tạp chí, tài liệu nhiều cột...). Các cách nói tương tự như "bảo toàn thiết kế/layout" hay "giữ bố cục" cũng được Agent hiểu.

> [!NOTE]
> Cách dịch yêu cầu bố cục giống bản gốc sẽ tiêu tốn token hơn đáng kể, khoảng gần gấp đôi so với kiểu mặc định, vì thế bạn chỉ nên dùng khi cần thiết.

### Chia sách thành từng chương
```text
Chia cuốn ten-sach.pdf trong input
```
Xem chi tiết ở mục [Chia sách PDF dày thành từng chương](#chia-sách-pdf-dày-thành-từng-chương).

## Giới hạn & định dạng

| | Giới hạn |
|---|---|
| Định dạng đầu vào | PDF, nên là PDF tiêu chuẩn |
| Dịch liền một mạch (giới hạn an toàn) | **300 trang** và **1.000 hình** cho mỗi tệp PDF |
| Chia sách thành chương | tới **3.000 trang** (PDF tiêu chuẩn có lớp văn bản) |
| Tự chia cho subagent | phiên dịch trên **45 trang** |
| Tải file lên từ khung chat Antigravity | **10MB**; file lớn hơn thì đặt vào thư mục `input/` |
| Định dạng đầu ra | **HTML** và PDF |

- Những cuốn trên 300 trang bạn cần tách ra để dịch dần. Nếu muốn dịch một chương cụ thể thay vì cả cuốn, bạn hãy [chia nó thành từng chương](#chia-sách-pdf-dày-thành-từng-chương), công cụ có sẵn tính năng này.
- Với PDF scan ứng dụng vẫn dùng bình thường nhưng tốn thời gian hơn khá nhiều (nếu file scan nhiều ảnh chụp lồng bên trong; file tiêu chuẩn thì tách ảnh rất nhanh).
- Với những phiên dịch trên 45 trang trong một lượt, mặc định ứng dụng sẽ tách ra thành các khối dịch nhỏ hơn và gọi **subagent** cho từng khối để xử lý, vẫn đảm bảo thuật ngữ thống nhất trọn vẹn trong phiên; kết quả xuất ra của phiên đó là kết quả tổng hợp của các subagent con.

## Chọn phiên bản nào?

| Bạn cần… | Nên dùng |
|---|---|
| Dịch PDF tiêu chuẩn trên máy, cùng Agent desktop | **Luka-Loop** (bản này) |
| Chủ yếu dịch PDF scan | [Max-Luka-Loop](https://github.com/kiencang/Max-Luka-Loop): dùng công nghệ tách hình phù hợp hơn cho định dạng scan. Nó mạnh hơn trên các file scan, nhưng nếu là file PDF tiêu chuẩn, thường phiên bản nhỏ gọn (Luka-Loop) lại tốt hơn đáng kể |
| Cách dùng đơn giản hơn, không phải cài cắm phần mềm gì nhiều, chất lượng tương đương với Gemini | [skill-luka-loop](https://github.com/kiencang/skill-luka-loop): thậm chí còn dịch được cả chữ nằm trong hình, tính năng mà công cụ Luka-Loop hiện không có. Ngoài ra ngưỡng trên Gemini Task dịch thoải mái hơn trên Antigravity đáng kể. |

## Dùng với Agent

### Dùng với Antigravity
Phần khó nhất đã xong! Giờ để dùng công cụ dịch, bạn chỉ việc vào Antigravity, chọn `Workspace > Create Project > Add Folder`, rồi bạn thêm thư mục vừa giải nén xong là OK.

Giờ thì bạn chỉ việc tải file PDF vào khung chat rồi gõ câu lệnh kiểu như `Dịch sang tiếng Việt.` là agent Gemini sẽ tiến hành dịch, và gửi kết quả về ở cả 2 định dạng HTML và PDF.

Dung lượng file: Nếu bạn tải file lên từ khung chat, giới hạn của Antigravity là 10MB, trường hợp bạn có file lớn hơn, bạn nên đặt vào thư mục `input` của chương trình này.

> [!WARNING]
> - Khi làm việc với Antigravity, bạn có thể chọn chế độ **Turbo** (thay vì mặc định Request Review) để tránh phải xác nhận lặp lại các lệnh đóng gói; tuy nhiên **chỉ nên dùng Turbo với tài liệu PDF từ nguồn tin cậy** *(với PDF lạ, nên giữ Request Review để kiểm soát lệnh thực thi)*.
> - Nếu đặt thư mục `luka-loop` bên trong vùng đồng bộ đám mây (OneDrive, Google Drive, Dropbox...), hãy bật tùy chọn giữ tệp ngoại tuyến trên máy (*Always keep on this device* / *Mirror files* / *Available offline*) để `extract_assets.exe` nạp đủ các thư viện đi kèm và tránh lồng đường dẫn quá sâu vượt giới hạn ký tự trên Windows.

### Dùng với Claude Code
Ngoài Antigravity, bạn có thể dùng công cụ với **Claude Code** (tab Code trong ứng dụng Claude desktop) trên Windows:

- Mở thư mục `luka-loop` trong Claude Code. Lần đầu mở, hãy chấp nhận hộp thoại tin cậy thư mục (workspace trust) để các quyền chạy sẵn trong [`.claude/settings.json`](./.claude/settings.json) có hiệu lực.
- Gõ yêu cầu kèm đường dẫn tệp PDF, ví dụ `Dịch input/bao-cao.pdf sang tiếng Việt.` (hoặc thêm `giữ định dạng` nếu muốn giữ bố cục gốc).
- Với PDF trên 10 trang, agent dựng ảnh từng cụm trang bằng `extract_assets.exe` có sẵn (PyMuPDF) để đọc, nên không cần cài thêm chương trình `pdftoppm` (poppler) mà công cụ đọc PDF của Claude Code đòi hỏi khi đọc theo cụm trang.
- [`.claude/settings.json`](./.claude/settings.json) cho phép Claude Code chạy 4 script công cụ trong `tools\` mà không hỏi lại mỗi lần. Nếu muốn được hỏi trước mỗi lệnh, xóa các dòng trong `permissions.allow`.

### Dùng với OpenCode
Bạn cũng có thể mở thư mục `luka-loop` trong **OpenCode** trên Windows để dịch tài liệu:

- **Nên đặt tệp PDF vào thư mục `input/`:** Với OpenCode, không phải model nào cũng nhận được tệp PDF gửi qua khung chat. Nếu model bạn đang dùng không nhận, hãy đặt tệp PDF vào thư mục `input/` của dự án rồi ra lệnh dịch. Đặt vào `input/` vẫn là cách chắc chắn nhất, dùng được với mọi model.
- **Ra lệnh dịch:** Gõ yêu cầu kèm tên hoặc đường dẫn tệp, ví dụ `Dịch file input/bao-cao.pdf sang tiếng Việt.` (hoặc thêm `giữ định dạng` nếu muốn giữ bố cục gốc).
- Agent trong OpenCode sẽ tự động nhận diện môi trường, chạy các lệnh qua `pwsh` và nạp bộ chuyển đổi riêng [`.agents/adapters/opencode.md`](./.agents/adapters/opencode.md) mà không cần cấu hình thêm.

## Chia sách PDF dày thành từng chương
Với sách PDF **tiêu chuẩn (có lớp văn bản)** dài hàng trăm đến hàng nghìn trang (tối đa **3.000 trang**, không áp dụng cho PDF scan thuần ảnh), bạn có thể đặt sách vào thư mục `input/` rồi nhắn tự nhiên như `Chia cuốn ten-sach.pdf trong input` hoặc `Tách sách trong input thành từng chương`:

- Agent tự nhận diện Bookmark điện tử (hoặc tự dò Mục lục in nếu sách không có Bookmark), tự chia nhỏ mọi chương dài trên `100` trang và xuất toàn bộ tệp PDF con vào thư mục riêng `book-split/<tên_sách>/` (giữ nguyên 100% trang, tách riêng phần đầu sách và cuối sách, tự đánh số `_2`, `_3`… nếu chia lại).
- Việc chia sách đã được tiến hành kiểm tra trên đa dạng các thể loại sách và có mức chính xác cao, tuy nhiên trên một định dạng quá đặc biệt có thể không như ý, bạn nên kiểm tra lại việc chia tách để đảm bảo đúng ý bạn nhất.

Quy trình gợi ý:
1. Đặt sách vào `input/`, nhắn `Chia cuốn ten-sach.pdf trong input`.
2. Mở `book-split/<tên_sách>/` kiểm tra các tệp chương nếu bạn muốn, ứng dụng cũng hiển thị ngay danh sách chương trong giao diện ứng dụng để bạn tiện kiểm tra.
3. Dịch từng chương, ví dụ `Dịch book-split/ten-sach/03_chuong_2.pdf sang tiếng Việt.` (thêm `giữ định dạng` nếu muốn giữ bố cục gốc).

## Yêu cầu hệ thống
- **Hệ điều hành:** Windows 10 hoặc Windows 11 **64-bit (x64)** *(bộ công cụ `extract_assets.exe` hiện biên dịch ở kiến trúc x64, chưa hỗ trợ Windows 32-bit), hầu hết các máy tính hiện nay trên thị trường đều là bản 64-bit*.
- **PowerShell:** Hỗ trợ cả **Windows PowerShell 5.1** (có sẵn mặc định trên Windows 10/11) lẫn **PowerShell 7+** (`pwsh.exe`), không yêu cầu cấu hình thêm.
- **Trình duyệt (tùy chọn để tự động xuất PDF):** Công cụ dùng Microsoft Edge (ưu tiên) hoặc Google Chrome để xuất tệp PDF. Nếu không có, quy trình vẫn xuất hoàn chỉnh tệp `*_vi.html`.

## Về chi phí
Công cụ này dùng được với các Agent cung cấp dịch vụ miễn phí (thường ngưỡng thấp) hoặc API Key (dùng đến đâu trả tiền đến đấy) hoặc gói thuê bao (subscription, trả cố định hàng tháng).

- Với ai dùng API Key sẽ có chi phí đã tiêu mà bên dịch vụ bán cung cấp;
- Với gói thuê bao (trả tiền hàng tháng, ví dụ 20$/tháng), thường rẻ hơn khá nhiều tính trên trung bình;
- Ví dụ: Dịch 50 trang bảo toàn định dạng hết khoảng 20-30% ngưỡng 5h, tương đương 4-5% ngưỡng cả tuần với Gemini 4 Hydrogen Medium hoặc Sonnet 5.5 Medium;
- Dùng các model cao hơn sẽ cho chất lượng bản dịch tốt hơn, cũng như việc bảo toàn định dạng gốc (nếu bạn yêu cầu agent) chính xác hơn;
- Thường không cần dùng model cao nhất, quy tắc kinh nghiệm là bạn nên chọn model thuộc nhóm gần tốt nhất là đủ cân bằng chi phí & chất lượng;

## Lý do tồn tại
Tôi đã có sản phẩm https://github.com/kiencang/PDF-silaTranslator có chức năng tương đương, nhưng hiện tại chỉ API Key trả phí mới sử dụng được. Mặc dù ngưỡng miễn phí của Antigravity không lớn, nhưng nếu dịch tài liệu nhỏ vẫn được, còn với tài liệu dài, dịch nhiều vẫn cần các tài khoản có phí (nhưng tính trên trung bình, vẫn rẻ hơn khá nhiều so với việc dịch bằng cách mua API Key).

Ngoài ra, việc sử dụng các thư viện python chất lượng cao như PyMuPDF giúp công cụ có sự cải tiến tốt hơn trong khả năng tách ảnh, khi bạn thử, bạn sẽ thấy đa số các file PDF nó có khả năng bảo toàn định dạng rất tốt.

## Tuyên bố từ chối trách nhiệm
Công cụ này có thể được sử dụng cho mục đích nghiên cứu và học tập cá nhân.

> [!CAUTION]
> Bản dịch do AI tạo nên có thể có sai sót; với tài liệu y khoa, pháp lý hoặc có số liệu quan trọng, hãy đối chiếu với bản gốc trước khi sử dụng.

`Luka-Loop` cũng như người phát triển nó không đưa ra bất kỳ bảo đảm rõ ràng hay ngụ ý nào, cũng như không tuyên bố rằng công cụ sẽ vận hành hoàn hảo, chính xác hoặc cập nhật. Người phát triển sẽ không chịu trách nhiệm cho bất kỳ tổn thất hay thiệt hại nào phát sinh trực tiếp hoặc gián tiếp liên quan đến hoặc phát sinh từ việc sử dụng công cụ này.

---

## Dành cho người phát triển

<details>
<summary><b>Cấu trúc dự án</b></summary>
<br>

- [`AGENTS.md`](./AGENTS.md) — Quy tắc điều phối dành cho AI Agent trong workspace.
- [`.agents/skills/pdf-to-html-vi/`](./.agents/skills/pdf-to-html-vi/) — Skill mặc định `pdf-to-html-vi` (giao diện 1 cột) gồm quy trình 4 bước ([`SKILL.md`](./.agents/skills/pdf-to-html-vi/SKILL.md)) và bộ dịch thuật học thuật / dàn trang ([`si_academic_html.md`](./.agents/skills/pdf-to-html-vi/si_academic_html.md)).
- [`.agents/skills/pdf-to-html-vi-layout/`](./.agents/skills/pdf-to-html-vi-layout/) — Skill tùy chọn `pdf-to-html-vi-layout` (kích hoạt khi yêu cầu bảo toàn thiết kế/layout) gồm quy trình tách pha tiết kiệm token ([`SKILL.md`](./.agents/skills/pdf-to-html-vi-layout/SKILL.md)), bộ quy chuẩn chuyên dịch ([`si_translation.md`](./.agents/skills/pdf-to-html-vi-layout/si_translation.md)), bộ quy chuẩn thiết kế từng trang ([`si_layout.md`](./.agents/skills/pdf-to-html-vi-layout/si_layout.md)) và quy trình điều phối subagent cho tài liệu dài `> 45` trang ([`si_long_doc.md`](./.agents/skills/pdf-to-html-vi-layout/si_long_doc.md)).
- [`.agents/skills/split-pdf-book/`](./.agents/skills/split-pdf-book/) — Skill `split-pdf-book` (kích hoạt khi yêu cầu chia/tách sách PDF tiêu chuẩn trong `input/` thành từng chương gọn nhẹ vào `book-split/`, giữ nguyên 100% phần đầu và cuối sách, tự tách chương `> 100` trang).
- [`CLAUDE.md`](./CLAUDE.md), [`.claude/`](./.claude/) và [`.agents/adapters/claude-code.md`](./.agents/adapters/claude-code.md) — Hỗ trợ Claude Code: `CLAUDE.md` nạp `AGENTS.md` cùng bộ chuyển đổi riêng; `.claude/skills/` chỉ là lối vào trỏ tới skill gốc trong `.agents/skills/` (không sao chép quy trình); `.claude/settings.json` cho phép sẵn đúng 4 lệnh công cụ.
- [`.agents/adapters/antigravity.md`](./.agents/adapters/antigravity.md) — Bộ chuyển đổi riêng cho Antigravity: gom mọi chi tiết phụ thuộc vào Antigravity (lấy PDF kéo-thả vào khung chat, tên tệp tạm, ánh xạ sang công cụ `read_file`...). `AGENTS.md` và các `SKILL.md` viết trung lập để có thể dùng với agent khác (Codex, Cursor...); khi Antigravity thay đổi cách vận hành, chỉ cần sửa tệp này.
- [`.agents/adapters/opencode.md`](./.agents/adapters/opencode.md) — Bộ chuyển đổi riêng cho OpenCode: gom mọi chi tiết phụ thuộc vào OpenCode (nhận diện qua khối `<env>`, hướng dẫn đặt PDF vào `input\`, timeout cho lệnh xuất PDF, năng lực đọc trực tiếp PDF/ảnh của `read` và kỹ thuật nối dần bằng `edit`).
- [`tools/`](./tools/) — Bộ công cụ thực thi portable (`extract_assets.exe`) cùng các script PowerShell bọc CLI mỏng:
  - [`extract_pdf_assets.ps1`](./tools/extract_pdf_assets.ps1) gọi `tools/extract_assets/extract_assets.exe` để phân giải tệp PDF (qua `-PdfPath` hoặc `-TranscriptPath`), tách ảnh/sơ đồ, xuất `manifest.json` và thu gọn tóm tắt trên stdout.
  - [`pdf_fallback_tools.ps1`](./tools/pdf_fallback_tools.ps1) gọi `tools/extract_assets/extract_assets.exe` (PyMuPDF) để render trang PDF scan, cắt khung ảnh theo JSON kèm auto-trim, lập kế hoạch khúc (`PlanChunks`) và kiểm tra toàn vẹn bản dịch khúc (`CheckChunks`) cho tài liệu dài `> 45` trang.
  - [`html_packager.ps1`](./tools/html_packager.ps1) chuyển tiếp sang `tools/extract_assets/extract_assets.exe` để tự lắp ghép các khúc subagent (`-HeadPath`/`-PlanPath`), tối ưu & nhúng ảnh Base64 trong bộ nhớ (không tạo ảnh tạm trên đĩa), bơm lớp vỏ đọc [`reader_shell.html`](./tools/reader_shell.html) (hoặc bỏ qua khi bật `-PreserveLayout`), kiểm định Auto-QA, tự động đánh số chống ghi đè (`_2`, `_3`...), xuất PDF và dọn sạch `work/`.
  - [`split_pdf_book.ps1`](./tools/split_pdf_book.ps1) chuyển tiếp sang `tools/extract_assets/extract_assets.exe` để khảo sát (`InspectBook`), định vị trang theo mục lục in (`ResolveSplit`) và cắt sách PDF tiêu chuẩn (`SplitBook`) từ `input/` sang `book-split/`.
  - [`_path_guards.ps1`](./tools/_path_guards.ps1) — Tiện ích PowerShell kiểm tra an toàn đường dẫn và gọi `extract_assets.exe` (kèm phát hiện tệp đám mây offline).
  - [`src/`](./tools/src/) ([`extract_assets.py`](./tools/src/extract_assets.py), [`figure_detector/`](./tools/src/figure_detector/), [`image_ops.py`](./tools/src/image_ops.py), [`chunk_ops.py`](./tools/src/chunk_ops.py), [`packager.py`](./tools/src/packager.py), [`reader_shell.py`](./tools/src/reader_shell.py), [`html_qa.py`](./tools/src/html_qa.py), [`mathjax_guard.py`](./tools/src/mathjax_guard.py), [`pdf_export.py`](./tools/src/pdf_export.py), [`output_paths.py`](./tools/src/output_paths.py), [`transcript.py`](./tools/src/transcript.py), [`manifest.py`](./tools/src/manifest.py), [`book_splitter/`](./tools/src/book_splitter/), [`path_guards.py`](./tools/src/path_guards.py)) & [`src/requirements-build.txt`](./tools/src/requirements-build.txt) — Mã nguồn Python gốc và danh sách gói ghim phiên bản dùng trên GitHub Actions (hoặc chạy [`build_extractor.ps1`](./tools/build_extractor.ps1) khi phát triển ở máy cá nhân) để biên dịch ra `extract_assets.exe` *(khi chạy dịch thuật hoặc chia sách, ứng dụng này tuyệt đối không gọi Python hệ thống)*.
- `input/` — Thư mục chứa tệp tin đầu vào, quan trọng khi file PDF hơn 10MB thì cần đặt vào đó, nếu không đến giới hạn ấy, người dùng có thể tải lên ngay từ khung chat mà không cần đặt vào thư mục input;
- `output/` — Thư mục chứa tệp đầu ra (`*_vi.html`/`*_vi.pdf` cho bản đọc mượt mặc định; `*_layout_vi.html`/`*_layout_vi.pdf` cho bản bảo toàn thiết kế; tự động thêm `_2`, `_3`... nếu dịch lại nhiều lần cùng một file), tự động được tạo khi đóng gói và được bỏ qua bởi [`.gitignore`](./.gitignore).
- `book-split/` — Thư mục chứa kết quả chia sách (`book-split/<tên_sách>/`, tự động thêm `_2`, `_3`... nếu chia lại), tự động được tạo khi chạy `split-pdf-book` và được bỏ qua bởi [`.gitignore`](./.gitignore).
- [`demo/`](./demo/) — Bộ tài liệu PDF mẫu do AI tạo để trình diễn và kiểm chứng thủ công với Agent (xem [`demo/README.md`](./demo/README.md)).
- [`dev/`](./dev/) — Tài liệu và công cụ phát triển nội bộ ([`DEVELOPMENT.md`](./dev/DEVELOPMENT.md), đánh giá DocLayNet, chấm mù A/B và lịch sử chất lượng tách hình [`quality_history.md`](./dev/quality_history.md)).

</details>

<details>
<summary><b>Giấy phép & Thành phần Bên thứ ba (License & Third-Party Notices)</b></summary>
<br>

- **Mã nguồn gốc của `Luka-Loop`:** Phần kịch bản điều phối Agent, Skill, script PowerShell, lớp vỏ [`tools/reader_shell.html`](./tools/reader_shell.html) và bộ mã nguồn tự viết trong [`tools/src/`](./tools/src/) ([`extract_assets.py`](./tools/src/extract_assets.py), [`figure_detector/`](./tools/src/figure_detector/), [`image_ops.py`](./tools/src/image_ops.py), [`chunk_ops.py`](./tools/src/chunk_ops.py), [`packager.py`](./tools/src/packager.py), [`reader_shell.py`](./tools/src/reader_shell.py), [`html_qa.py`](./tools/src/html_qa.py), [`mathjax_guard.py`](./tools/src/mathjax_guard.py), [`pdf_export.py`](./tools/src/pdf_export.py), [`output_paths.py`](./tools/src/output_paths.py), [`transcript.py`](./tools/src/transcript.py), [`manifest.py`](./tools/src/manifest.py), [`book_splitter/`](./tools/src/book_splitter/), [`path_guards.py`](./tools/src/path_guards.py)) được cấp phép theo **MIT License** — xem chi tiết tại [`LICENSE`](./LICENSE).
- **Bộ công cụ thực thi dựng sẵn (`tools/extract_assets/`):** Bản đóng gói portable phân phối kèm trong gói phát hành Release (`luka-loop-win-x64.zip`, biên dịch tự động qua GitHub Actions từ [`tools/build_extractor.ps1`](./tools/build_extractor.ps1)) có tích hợp các thành phần phần mềm bên thứ ba và chịu sự điều chỉnh của giấy phép tương ứng từng thành phần:
  - **PyMuPDF / MuPDF:** Cấp phép theo **AGPL-3.0**; toàn bộ mã nguồn tương ứng của công cụ thực thi được công khai đầy đủ tại [`tools/src/`](./tools/src/).
  - **Python 3.12.7:** Cấp phép theo **PSF License v2**.
  - **OpenSSL 3.0.15 (`libcrypto-3.dll`):** Cấp phép theo **Apache License 2.0**.
  - **PyInstaller:** Bootloader theo **GPL-2.0-or-later** (kèm *Bootloader Exception*) và runtime hooks theo **Apache License 2.0**.
  - **Microsoft Visual C++ Runtime / Universal CRT:** Thuộc bản quyền của Microsoft Corporation.

Vui lòng xem đầy đủ thông báo bản quyền và toàn văn các giấy phép bên thứ ba tại [`THIRD_PARTY_LICENSES.md`](./THIRD_PARTY_LICENSES.md) và thư mục [`licenses/`](./licenses/).

</details>
