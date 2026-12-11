# Changelog

Tất cả những thay đổi đáng chú ý của dự án **Luka-Loop** sẽ được ghi lại trong file này.

## [1.1.84] - 2026-12-12
### Changed
- **Bảng in xoay ngang và độ rộng cột bảng ở chế độ giữ thiết kế (`.agents/skills/pdf-to-html-vi-layout/si_layout.md`, `SKILL.md`):** port từ skill-luka-loop 1.0.21. Bảng mà bản gốc in xoay 90° trên trang dọc, hoặc bảng trên trang gốc khổ ngang, được dựng thẳng trên trang `.page-landscape` rộng `1300px` (thay vì bị ép vào trần `1000px`), cuộn ngang trên màn hình hẹp, và riêng các trang này in ra khổ A4 ngang qua trang in có tên `@page landscape` (đã thử với `html_packager.ps1 -PreserveLayout -AlsoPdf`). Mục 3.4 yêu cầu để trình duyệt tự chia độ rộng cột theo nội dung, không dùng `table-layout: fixed` kèm `<colgroup>` chia % cho mọi cột, không cắt giữa chữ trong ô bảng; Checklist kiểm cả hai. Đồng bộ thông số `si_layout.md` trong `SKILL.md` (`~295 dòng / ~37 KB`).

## [1.1.83] - 2026-12-11
### Security
- **Ghim MathJax đúng phiên bản `3.2.2` (`tools/src/html_qa.py`, `.agents/skills/pdf-to-html-vi/si_academic_html.md`, `.agents/skills/pdf-to-html-vi-layout/si_layout.md`, hai `SKILL.md`):** thẻ `<script>` mẫu trước đây trỏ tới `mathjax@3`, địa chỉ tự đi theo bản 3.x mới nhất; vì CSP tin cả thư mục MathJax, một bản 3.x bị chèn mã độc trong tương lai sẽ lọt vào mọi bản dịch đã giao. npm không cho đăng lại cùng số phiên bản với nội dung khác, nên thẻ mẫu nay dùng `mathjax@3.2.2` (bản 3.x cuối cùng, phát hành 2022; `mathjax@3` hiện trả về đúng tệp này nên hiển thị không đổi). Auto-QA chỉ chấp nhận `3.2.2` từ jsDelivr hoặc cdnjs, thông báo lỗi ghi sẵn thẻ đúng; test mới bảo đảm thẻ trong hai tệp SI khớp địa chỉ Auto-QA chấp nhận. Bản dịch đã giao không bị ảnh hưởng. Port từ skill-luka-loop (`cd43256`).

### Fixed
- **Xuất PDF không còn báo lỗi nhầm khi môi trường có biến `__COMPAT_LAYER` (`tools/src/pdf_export.py`):** khi tiến trình cha mang biến tương thích ứng dụng của Windows (gặp dạng `__COMPAT_LAYER=DetectorsAppHealth` trong một số ứng dụng desktop; PowerShell 7 truyền biến này xuống, Windows PowerShell 5.1 thì không), Edge tự khởi động lại và tiến trình được gọi thoát với mã 0 trước khi PDF được ghi, nên công cụ báo "Headless browser failed to export PDF (exit=0)" dù PDF xuất hiện ngay sau đó. Nay chỉ bản sao môi trường truyền cho Edge bỏ biến này; môi trường của máy và các lệnh khác giữ nguyên, các lớp an toàn khi in PDF (hồ sơ tạm, danh sách tên miền cho phép, CSP) không đổi. Bộ test PowerShell 7 chạy trong môi trường có biến này từ 14/17 lên 17/17.

## [1.1.82] - 2026-12-11
### Changed
- **Cắt lại ảnh bị cắt hỏng rõ ràng ở cả hai skill (`.agents/skills/pdf-to-html-vi/SKILL.md`, `.agents/skills/pdf-to-html-vi-layout/SKILL.md`):** agent vốn đã phải mở xem từng ảnh đã tách để đối chiếu với trang gốc, nhưng chỉ hình bị tách sót mới được đưa sang `RenderPages` + `CropFromJson`; ảnh đã tách mà hỏng thì vẫn được dùng. Nay ảnh Nhóm B thiếu một phần hình, mất nhãn trục (axis labels, tick labels), chú giải (legend) hay chữ trong hình, hoặc dính chữ ngoài hình (đoạn văn, chú thích hình) được cắt lại theo Phụ lục và dùng `out_name` mới thay ảnh cũ. Hình bị gộp không nằm trong danh sách vì các hình con thường thuộc cùng một hình; sơ đồ đơn giản (Nhóm A) bị cắt hỏng vẫn dựng bằng HTML/CSS. Port từ skill-luka-loop 1.0.19.

## [1.1.81] - 2026-12-11
### Changed
- **Thuật ngữ web chuẩn trong chỉ dẫn của cả hai skill (`.agents/skills/pdf-to-html-vi-layout/si_layout.md`, `si_translation.md`, `SKILL.md`; `.agents/skills/pdf-to-html-vi/si_academic_html.md`, `SKILL.md`):** thay những từ dịch gượng hoặc sai nghĩa bằng thuật ngữ agent quen dùng trong ngành web: *Typography*, *Senior Layout Engineer & Typographer*, *sans-serif*, `font-weight` (thay cho "trọng số"), `badge`, *Base CSS*, *media query*, *Pre-flight Checklist*, "nhiễu (noise)" của bản scan (thay cho "tạp âm", vốn là nhiễu âm thanh), "thẻ trung gian (intermediate tags)"; riêng `pdf-to-html-vi`: *Senior Front-end Engineer*, *reader shell*, nút chuyển *theme*, *lightbox*, *inject*, "khả năng truy cập (accessibility)" (thay cho "Truy cập"), *semantic HTML*, *wrap*. Chỉ đổi câu chữ, không đổi luật hay số mục. Port từ skill-luka-loop 1.0.18.

## [1.1.80] - 2026-12-10
### Changed
- **Chú giải tiếng Anh cho các từ tiếng Việt nhiều nghĩa trong chế độ giữ thiết kế (`.agents/skills/pdf-to-html-vi-layout/si_translation.md`, `.agents/skills/pdf-to-html-vi-layout/si_layout.md`):** thêm *(caption)* sau "chú thích ảnh/hình", *(node)* sau "ô" của sơ đồ (phân biệt với ô bảng và ô lưới `.col-grid`), *(horizontal band)* sau "dải", *(span all columns)* sau "vắt ngang toàn bộ bề rộng các cột" (phân biệt với đoạn văn vắt từ cột trái sang cột phải) và *(connector)* sau "đường nối". Chỉ đổi câu chữ, không đổi luật. Port từ skill-luka-loop 1.0.16.

## [1.1.79] - 2026-12-09
### Changed
- **Sơ đồ nhiều chữ lưu dưới dạng ảnh được dựng lại bằng HTML/CSS ở chế độ giữ thiết kế (`.agents/skills/pdf-to-html-vi-layout/si_translation.md`, `.agents/skills/pdf-to-html-vi-layout/si_layout.md`, `.agents/skills/pdf-to-html-vi-layout/SKILL.md`):** rà 5 phần của một báo cáo y khoa cho thấy các lưu đồ và chu trình được lưu trong PDF dưới dạng ảnh luôn bị giữ ảnh kèm khối "Nhãn trên hình (dịch)" dài, vì luật cũ xếp mọi hình `"raster"`/`"hybrid"` vào Nhóm B; trong khi sơ đồ cùng loại vẽ bằng nét vector lại được dựng lại đạt.
  - `si_translation.md`: chọn Nhóm A hay B theo nội dung hình, không theo `source`. Hình chủ yếu là chữ trong ô nối bằng mũi tên/đường kẻ/hình khối đơn giản (lưu đồ, cây quyết định, sơ đồ bậc, chu trình, sơ đồ tổ chức) gắn `[DIAGRAM-A]` kể cả khi là ảnh, dịch đủ chữ, ghi ô–mũi tên–nhãn nhánh theo thứ tự đọc, mở ảnh đã tách để đọc chữ nhỏ; chỉ giữ Nhóm B cho ảnh chụp, biểu đồ số liệu, hình giải phẫu/bản đồ hoặc hình nhiều biểu tượng minh họa.
  - `si_layout.md` Mục 4: thêm ngoại lệ cho luật `"raster"`/`"hybrid"` → Nhóm B và mục mới "Dựng sơ đồ Nhóm A" áp dụng cho mọi loại sơ đồ (lưu đồ, cây quyết định, sơ đồ tổ chức, làn song song, dòng thời gian, chu trình…): giữ lưới hàng–cột của bản gốc, chữ trong ô `0.8–0.85rem`; mọi đường nối phải là đường vẽ thật, cấm thay bằng chữ mô tả; nối thẳng giữa hai ô kề nhau dùng CSS, còn đường gấp khúc, quay lui, hợp/rẽ nhánh, chéo hoặc nối xa dùng một `<svg>` phủ vùng sơ đồ; nhãn trên đường nối giữ hình thức gốc; điểm đầu–điểm cuối của đường nối trung thành với bản gốc (chạm sát, chừa khoảng hay trỏ vào vùng như bản gốc) và độ dài co giãn theo bố cục HTML, không để đoạn mũi tên ngắn lơ lửng khi hàng lưới giãn ra. Bản dịch thử sau bước đầu cho thấy agent đã dựng đủ ô nhưng thay mọi mũi tên ngang/quay lui/hợp nhánh bằng dòng chữ mô tả và không dùng `<svg>` nào. Checklist điểm 4 kiểm tra không còn sơ đồ nhiều chữ bị giữ ảnh, số ô và số đường nối khớp bản gốc.
  - `si_layout.md` Mục 2.2: ngoại lệ nới rộng từng trang `.page-wide` (`--page-width: 960px`, trần `1000px`) chỉ cho trang mà nội dung chính là sơ đồ dựng lại cần thêm bề ngang; mọi trang khác bắt buộc giữ bề rộng chung của tài liệu. Bản in vẫn ép mọi trang về khổ A4 như cũ.
  - `si_translation.md`: khối `[DIAGRAM-A]` ghi vị trí hàng–cột từng ô và liệt kê đủ mọi đường nối `ô A → ô B`. Đồng bộ thông số dòng/KB của hai tệp SI trong `SKILL.md` (`12/12` `test_skill_contracts.py` PASS).

## [1.1.78] - 2026-12-09
### Changed
- **Luật chia cột theo dải ở chế độ giữ thiết kế, kèm cổng Auto-QA (`.agents/skills/pdf-to-html-vi-layout/si_layout.md`, `.agents/skills/pdf-to-html-vi-layout/SKILL.md`, `tools/src/html_qa.py`, `tools/src/packager.py`):** rà 5 chương sách nhiều hình cho thấy agent tự đặt lớp lưới `.two-col` cho cả những dải chỉ có chữ, giữ hoặc dời chỗ ngắt cột của bản gốc nên tiếng Việt dài hơn làm một cột dài hẳn ra, cột kia bỏ trống (29 khối lưới chỉ có chữ, nặng nhất lệch ~20 dòng).
  - Mục 3.1 của `si_layout.md` viết lại: tách dải trước (hình/bảng/tiêu đề vắt ngang nằm ngoài khối cột); dải **chỉ có chữ** bắt buộc dùng một khối `.multi-column-flow`, không giữ chỗ ngắt cột gốc; dải có **hình/bảng nằm gọn trong một cột** dùng lớp lưới chuẩn mới `.col-grid` (thêm vào Global CSS và bộ CSS mẫu), đoạn văn vắt cột được cắt đúng chỗ bản gốc cắt, không dời về đầu câu/đầu mục; checklist điểm 2 và dòng mô tả Global CSS trong `SKILL.md` cập nhật theo.
  - Auto-QA dưới `-PreserveLayout` từ chối khối `.col-grid` mà không cột nào chứa hình hay bảng (`<img>`, `<svg>`, `<table>`, `<figure>`…), liệt kê các trang `pdf-page-N` cần viết lại thành cột liên tục (điểm 8 của cổng Auto-QA trong `SKILL.md`). Đo trên bản dịch lại chương 32 trang: kiểm tra chỉ đúng 13 dải chỉ có chữ bị dựng bằng lưới; bản thử 6 trang dựng đúng luật vẫn qua.

## [1.1.77] - 2026-12-09
### Changed
- **Dựng bố cục bằng cách nhìn lại trang gốc thay vì dựa vào trí nhớ từ pha dịch ở chế độ giữ thiết kế (`.agents/skills/pdf-to-html-vi-layout/SKILL.md`, `.agents/skills/pdf-to-html-vi-layout/si_layout.md`):** với tài liệu dài, pha dựng bố cục từng dựng trang theo trí nhớ nên đổi số cột và mất màu bảng. Bước 2 nay ghi rõ quy tắc "không đọc lại tệp PDF lần 2" (kể cả trong các tệp adapter) chỉ áp dụng cho pha dịch, và ảnh trang đã render được giữ lại để Bước 3 mở xem lại; Bước 3 có mục mới "Độ dài tài liệu & nhìn lại trang gốc": xem các trang tiêu biểu trước khi viết Global CSS, và trước mỗi cụm trang mở xem song song `work\pages\page_<p>.png` của cụm đó (hoặc `RenderPages` với `-Scale` mặc định nếu chưa có) rồi đối chiếu từng trang (số cột, bảng/hình vắt ngang, màu nền/chữ/ô bảng, đường kẻ, vị trí), áp dụng cho mọi độ dài tài liệu. Checklist Mục 5 của `si_layout.md` thành 6 điểm: điểm 2 kiểm tra số cột của từng trang so với ảnh gốc (vùng 1 cột, bảng/hình vắt ngang không bị nhốt vào một cột), điểm 6 mới yêu cầu mỗi trang được dựng ngay sau khi xem lại ảnh trang gốc; đồng bộ thông số dòng/KB của `si_layout.md` trong `SKILL.md` (`12/12` `test_skill_contracts.py` PASS).

## [1.1.76] - 2026-12-08
### Changed
- **Làm rõ dấu câu vắt trang `<!-- cont -->` thành cặp dấu ở ranh giới trang trong chế độ giữ thiết kế (`.agents/skills/pdf-to-html-vi-layout/si_translation.md`, `.agents/skills/pdf-to-html-vi-layout/si_layout.md`):** bỏ yêu cầu mơ hồ "đánh dấu chính xác chỗ chia cắt" bên trong câu (không ánh xạ được khi câu tiếng Việt đổi trật tự từ); nay đặt `<!-- cont -->` ở cuối Trang `N` (sát ngay sau mảnh câu đầu, trước `[FN]`/`[FOOTER]`) và ở đầu Trang `N+1` (sát ngay trước phần câu còn lại, sau `[HEADER]`), chia câu tiếng Việt tại ranh giới cụm từ/mệnh đề tự nhiên sao cho mỗi mảnh ứng xấp xỉ phần chữ gốc trên trang đó; `si_layout.md` mô tả đây là cặp dấu và checklist ghi rõ "nối mượt những câu vắt trang".

## [1.1.75] - 2026-12-07
### Changed
- **Siết chuẩn độ rộng trang & lề ngang cho tài liệu 1 cột ở chế độ giữ thiết kế (`.agents/skills/pdf-to-html-vi-layout/si_layout.md`, `.agents/skills/pdf-to-html-vi-layout/SKILL.md`):**
  - Thay hướng dẫn độ rộng cũ ở Mục 2.2 bằng bảng chọn 3 bậc rõ ràng (`--page-width`, `--page-pad-x` và lề in `@page`) nhắm vùng chữ thực `640px–680px` (`~72–80` ký tự/dòng ở `Inter 18px`) cho tài liệu 1 cột tiêu chuẩn (`760px–780px`, lề ngang `48px–56px`), tách biệt với tài liệu 1 cột có sidebar/bảng rất rộng (`820px–860px`) và tài liệu 2–3 cột/slide ngang (`920px–1000px`), kèm quy tắc không kéo rộng cả tài liệu 1 cột lên `>= 840px` chỉ vì một vài bảng ngắn.
  - Đổi giá trị mặc định trong bộ CSS mẫu Mục 2.4 từ `--page-width: 900px` sang `--page-width: 780px` kèm biến `--page-pad-x: 52px` (`.pdf-page { padding: 40px var(--page-pad-x); }`), cập nhật `@page { size: A4; margin: 12mm 16mm; }` cho bản PDF 1 cột cân đối hơn, bổ sung bước rà soát độ rộng theo số cột vào Checklist Mục 5 và đồng bộ thông số dòng/KB của `si_layout.md` trong `SKILL.md` (`12/12` `test_skill_contracts.py` PASS).

## [1.1.74] - 2026-12-07
### Fixed
- **Cứu hộ phần đuôi sách thiếu bookmark/mục lục, bảo toàn thứ tự đọc dòng có số mũ chú thích và hoàn thiện lan truyền đơn điệu vùng cuối sách trong bộ chia sách (`tools/src/book_splitter/` — `constants.py`, `features.py`, `planner.py`, `subsplit.py`):**
  - **Cứu hộ đuôi sách `Bibliography` / `Works Cited` / `References` / `Index` bị thiếu (`constants.py`, `features.py`, `planner.py`):** bổ sung `_detect_trailing_back_matter` quét nhẹ vùng `25%` cuối sách sau mốc cuối cùng để phát hiện tiêu đề lớn đầu trang (`>= 1,35× body_size`, `0,07 <= y0 <= 0,45`) chưa có trong bookmark hoặc mục lục in; tích hợp đầy đủ chốt bảo vệ chống cắt nhầm mục `References` lặp lại ở cuối từng chương, bỏ qua trang thông báo mỏng `< 5` trang ở trang cuối sách và không cứu hộ trùng tên mục đã có.
  - **Bảo toàn thứ tự đọc ngang khi tiêu đề có chỉ số mũ & mở rộng chốt `k + 1` chẻ chương dài (`features.py`, `subsplit.py`):** bổ sung `_sort_lines_reading_order` gom các mảnh chữ chồng lấn dọc thực sự (`overlap >= 45%`, `Δy0 <= 0,015`) theo thứ tự trái → phải để chỉ số mũ chú thích (như `¹`) không nâng nhẹ cạnh trên `y0` làm đảo ngược số thứ tự mục trước tên tiêu đề; đồng thời mở rộng nhánh thử `k + 1` tránh `midpoint` trong `_subdivide_long_chapter` sang cả nguồn tiêu đề `features` (chỉ nhận khi thực sự giảm số `midpoint`).
  - **Lan truyền kẹp giữa cho báo cáo có phụ lục dữ liệu mở sớm (`planner.py`):** trong `_propagate_monotonic_back_matter`, hạ ngưỡng kẹp giữa xuống `>= 30%` tổng số trang khi mốc mở đầu là phần cuối sách mạnh (không thuộc nhóm nhạy cảm giữa sách như `Glossary`/`Notes`), phía sau không còn `Chapter`/`Part`/`Epilogue`/`Afterword` và có chốt `back_matter` cuối sách ở `>= 65%` — đưa số cuốn bị đảo thứ tự vùng về **`0/105`**.
  - **Kết quả đo (`dev/book_splitter_quality_history.md`):** trên 105 sách `train` (0 hồi quy), Auto `Clean Book` tăng `62,9% → 67,6%` (`66 → 71/105`, +5 cuốn), `ZoneExact` tăng `72,4% → 75,2%`, `PageRole` tăng `98,8% → 99,3%`, `Boundary F1 (±1p)` tăng `98,4% → 98,6%`, `SubClean` nhảy vọt `89,7% → 98,6%` (`71/72`, chỉ còn 1 vết cắt xấu toàn kho) và Forced Tier 1 `Clean Book` tăng `64,7% → 70,6%` (`66 → 72/102`, +6 cuốn); trên 10 sách `holdout` khóa độc lập (0 hồi quy), Auto giữ nguyên `60,0%` (`6/10`) và Forced Tier 1 `Clean Book` tăng `33,3% → 44,4%` (`3 → 4/9`, +11,1 pp), `ZoneExact` tăng `33,3% → 44,4%`; bổ sung 4 unit test hồi quy mới trong `tests/test_book_planner.py` (`251/251` Python, `17/17` PS 5.1, `17/17` PS 7, `ruff` và `mypy` 0 lỗi).

## [1.1.73] - 2026-12-07
### Changed
- **Chuẩn hóa độ phức tạp mã nguồn (`C901 <= 25`), tách bộ test chia sách và kích hoạt kiểm tra kiểu tĩnh `mypy` trong CI (`pyproject.toml`, `.github/workflows/ci.yml`, `tools/src/`, `tests/`) — tái cấu trúc kỹ thuật thuần túy, không thay đổi hành vi người dùng:**
  - **Giảm độ phức tạp rẽ nhánh (`C901 <= 25`) & xóa mã lặp (`tools/src/book_splitter/`, `tools/src/packager.py`, `tools/src/pdf_export.py`):** tách gọn toàn bộ 8 hàm phức tạp trong bộ chia sách (`_extract_visual_rows`, `_score_row_subset`, `_choose_primary_level`, `_extract_primary_and_subs`, `_snap_off_by_one_bookmarks`, `_score_entry_candidates`, `_extract_book_page_features`, `_merge_tiny_parts`) cùng `embed_images_and_package` trong `packager.py`; bảo toàn chuỗi ngoại lệ (`from exc`, `B904`) trong `pdf_export.py`.
  - **Tách tệp test chia sách (`tests/`):** tách `test_book_splitter.py` (`3.055` dòng · `61` test) thành `_book_splitter_helpers.py` và 5 tệp test theo module (`test_book_bookmarks.py`, `test_book_printed_toc.py`, `test_book_alignment.py`, `test_book_planner.py`, `test_book_actions_security.py`).
  - **Thêm `pyproject.toml` khóa chuẩn `ruff` (`E, F, B, C901 <= 25`) và `mypy==1.15.0` vào CI (`.github/workflows/ci.yml`, `tools/src/path_guards.py`, `tools/src/book_splitter/printed_toc.py`):** bổ sung `@overload` cho `assert_safe_output_path(Path) -> Path`, mở rộng `protected_paths` sang `Sequence[str | Path] | None`, và kích hoạt kiểm tra kiểu tĩnh trên 21 tệp nguồn (`book_splitter/` + lõi/đóng gói/bảo mật/CLI), giữ nguyên 100% mã `figure_detector/` và `image_ops.py` để bảo toàn dấu vân tay DocLayNet.
  - **Kiểm chứng:** `mypy` **0 lỗi** trên `21` tệp, `ruff` **0 lỗi**, **247/247** Python unittest, **17/17** PowerShell 5.1, **17/17** PowerShell 7 và khớp giống hệt **100% từng trường dữ liệu** trên `105/105` sách `train` so với `v1.1.71`.

## [1.1.72] - 2026-12-07
### Changed
- **Tái cấu trúc thuần túy mã nguồn bộ chia sách (`tools/src/book_splitter/`, `dev/DEVELOPMENT.md`) — không thay đổi hành vi hay thuật toán:**
  - Tách đôi `toc.py` (`1.855` dòng) thành `bookmarks.py` (Tầng 0 bookmark nhúng, `864` dòng), `printed_toc.py` (Tầng 1 mục lục in trực quan, `1.005` dòng) và giữ `toc.py` (`53` dòng) làm lớp tương thích re-export.
  - Tách logic chia nhỏ chương `> 100` trang sang `subsplit.py` (`298` dòng) và tách hàm `_build_split_plan` (`362 → ~75` dòng) trong `planner.py` thành 5 hàm pha rõ trách nhiệm (`_dedupe_and_absorb_dividers`, `_find_first_body_index`, `_find_lettered_appendix_indices`, `_is_back_matter_entry`, `_propagate_monotonic_back_matter`).
  - Tách hàm `_align_entries_dp` (`379 → ~40` dòng) trong `alignment.py` thành 4 bước độc lập (`_bootstrap_coarse_offset_model`, `_score_entry_candidates`, `_solve_monotonic_dp`, `_build_resolved_alignment`).
  - Bảo toàn phân tầng 1 chiều không vòng lặp trên toàn bộ 10 module; kiểm chứng khớp giống hệt **100% từng trường dữ liệu** trên `105/105` sách `train` (48.325 trang) so với `v1.1.71`, **247/247** Python unittest, **17/17** PowerShell 5.1, **17/17** PowerShell 7 và `ruff` 0 lỗi.

## [1.1.71] - 2026-12-07
### Fixed
- **Nâng cấp chia phụ lục cuối sách, gom nhóm phần ngắn kề nhau và căn chỉnh số trang La Mã trong bộ chia sách (`tools/src/book_splitter/` — `constants.py`, `features.py`, `toc.py`, `alignment.py`, `planner.py`, `actions.py`):**
  - **Mở vỏ bọc cuối sách & kế thừa `role="back_matter"` (`constants.py`, `toc.py`, `planner.py`, `actions.py`):** tự động mở các vỏ bọc trần `Appendices`, `Annexes`, `Back Matter`, `Dissenting Statements` khi chứa các phụ lục con rõ ràng (giữ chốt bảo vệ cho vỏ bọc không đánh chữ cái như `Selected Hints`/`Selected Solutions`), truyền `role="back_matter"` xuống toàn bộ mục con trực tiếp và bảo toàn vai trò khi hấp thụ trang ngăn; đồng thời bật Case 2 của `_snap_off_by_one_bookmarks` cho chính divider `Appendices` đã mở vỏ bọc để nắn đúng bookmark LaTeX bị neo nhầm vào cuối chương trước.
  - **Gom cụm phần nhỏ kề nhau trước khi nhập vào láng giềng lớn (`planner.py`):** bổ sung Pass 1 trong `_merge_tiny_parts` để ghép các mục nhỏ (`< 5` trang) kề nhau cùng vai trò thành cụm đủ lớn (`>= 5` trang) trước khi Pass 2 nhập phần dư vào chương/phụ lục lớn bên cạnh, giúp không nuốt nhầm cả dãy mục cuối sách (như cụm chỉ mục, bản quyền ảnh, colophon) vào một phần lớn duy nhất.
  - **Căn chỉnh số trang La Mã từ header/footer & chiết khấu tiêu đề 1 từ (`features.py`, `constants.py`, `alignment.py`):** trích xuất số trang La Mã đứng độc lập hoặc ở mép dòng đầu/chân trang (`i..lxxx`) vào `hf_labels`, bổ sung khoảng cách trang La Mã vào DP và chỉ áp dụng trọng số nhãn nâng cao (`lbl_score = 3,2`) khi không có `expected_p` (tránh đếm trùng với `off_score` của trang Ả Rập); chiết khấu điểm khi truy vấn 1 từ khớp lọt trong tiêu đề nhiều từ chuyên biệt (vd. `Index` trong `Index of People`, giữ nguyên độ ưu tiên cho tiền tố cấu trúc như `Chapter 1 Introduction`).
  - **Kết quả đo (`dev/book_splitter_quality_history.md`):** trên 105 sách `train`, Auto Clean tăng `56,2% → 62,9%` (`59 → 66/105`, +7 cuốn), Auto Boundary F1 (±1p) tăng `98,0% → 98,4%`, Forced Tier 1 Clean tăng `59,8% → 64,7%` (`61 → 66/102`, +5 cuốn), lỗi căn chỉnh nặng `Severe > 1p` giảm `14 → 10`; trên 10 sách `holdout` khóa độc lập, Auto Clean tăng `40,0% → 60,0%` (`4 → 6/10`, +20,0 pp), Auto Boundary F1 (±1p) tăng `92,8% → 95,2%` (+2,4 pp), Forced Tier 1 Clean tăng `11,1% → 33,3%` (`1 → 3/9`) và Boundary F1 (±1p) tăng `93,5% → 95,2%`; bổ sung 3 bộ unit test hồi quy mới (`247/247` Python, `17/17` PS 5.1, `17/17` PS 7, `ruff` 0 lỗi).

## [1.1.70] - 2026-12-07
### Added
- **Bộ khung benchmark 4 trục công khai cho bộ chia sách (`dev/eval_book_splitter.py`, `dev/lint_book_truth.py`, `dev/book_benchmark_spec.md`, `dev/book_structure_guide.html`, `dev/book_splitter_quality_history.md`, `dev/DEVELOPMENT.md`):** tách biệt Ground Truth chuẩn công nghiệp (NISO BITS + W3C EPUB 3 + ICDAR BSE, Schema v1.1) khỏi lớp chiếu chính sách vận hành (*Policy Projection*), đo đồng thời 4 trục (TOC in, căn chỉnh `ResolveSplit`, kế hoạch đầu-cuối Auto & Forced Tier 1, an toàn & tốc độ) trên tập `train` (105 sách · 48.325 trang) và tập `holdout` khóa (10 sách · 4.816 trang).

### Fixed
- **Tối ưu toàn diện bộ chia sách Tầng 0 & Tầng 1 dựa trên phân tích lỗi có hệ thống trên 105 sách `train` và kiểm chứng khóa trên 10 sách `holdout` (`tools/src/book_splitter/` — `constants.py`, `features.py`, `toc.py`, `alignment.py`, `planner.py`, `actions.py`):**
  - **Hợp nhất `label + title` & nhận diện `Part → Chapter` (`constants.py`, `toc.py`, `planner.py`):** dùng `_entry_full_title` xuyên suốt bước chọn cấp chính, mở rộng regex số chương kèm dấu `:`/`.`, và bổ sung **Case 3** nhận trang ngăn `Part` không nhãn có trang trắng mặt trái (`gap == 2` trên ≥ 60% nhóm thân sách, chặn chương có trang dẫn `gap == 1` và `Chapter N`).
  - **Căn chỉnh hai pha chống tràn mục đầu sách (`alignment.py`, `actions.py`):** thêm `_align_primary_entries_two_phase` (căn thân sách trước, sau đó khóa tiền tố Front Matter hoàn toàn trước trang đầu thân sách và neo mục tự trỏ `Contents` vào `min(toc_pages)`) — giảm `PreTocBleed` về **0** trên cả `train` (`30 → 0`) lẫn `holdout` (`2 → 0`); đồng thời hạ mức tin cậy các trang văn bản dày không khớp tiêu đề và ưu tiên tiêu đề chương chính xác (`prom=True, ts >= 0,82`) khi mục lục in lệch ±1–2 trang.
  - **Giải mã UTF-16BE `PageLabels`, phân vùng đơn điệu & chia nhỏ chương >100 trang (`constants.py`, `features.py`, `planner.py`):** giải mã tiền tố `<FEFF...>` trong `PageLabels`, gấp Front Matter theo số trang La Mã khi thiếu `PageLabels`, nhận diện phụ lục chữ cái `A., B., C.` sau chương đánh số (kể cả khi phụ lục dài chiếm >50% sách) và ở sách không đánh số chương, bảo vệ `Glossary` giữa sách, lan truyền `back_matter` đơn điệu theo nhóm chương, và bổ sung Priority 2b nhận tiêu đề đậm có cấu trúc (`§ 107`, `Section N`…) khi chia chương dài.
  - **Sửa các lỗi biên mục lục in & tăng tốc quét trang (`toc.py`, `constants.py`, `features.py`):** loại trang trắng mặt trái chỉ mang tiêu đề chạy `Contents`, giữ trang đuôi TOC 1 dòng (`SilentTrunc`: `1 → 0`), tách `Brief Contents` khỏi `Full Contents`, gắn cờ trang ảnh trống ngay trước TOC bắt đầu giữa sách, và tắt `TEXT_PRESERVE_IMAGES` trong `get_text("dict")` giúp giảm mạnh thời gian xử lý sách nhiều hình (`holdout` max `112,26s → 18,48s`, nhanh hơn `6,1×`).
  - **Kết quả đo (`dev/book_splitter_quality_history.md`):** trên 105 sách `train`, TOC Exact `89,2% → 97,1%`, Auto Boundary F1 (±1p) `90,1% → 98,0%`, Auto ZoneExact `55,2% → 72,4%`, Forced Tier 1 Boundary F1 (±1p) `84,2% → 97,8%`, Clean Book tăng `29,4% → 59,8%` (0 hồi quy thật); trên 10 sách `holdout` khóa, Forced Tier 1 Boundary F1 (±1p) tăng `82,2% → 93,5%`, `PageConserv = 100%`, `Cap ≤ 100p = 100%`; bổ sung 6 bộ unit test hồi quy tổng hợp (`tests/test_book_splitter.py`).

## [1.1.69] - 2026-12-06
### Added
- **Auto-QA chặn tag trung gian còn sót trong HTML thành phẩm (`tools/src/html_qa.py`, `.agents/skills/pdf-to-html-vi/SKILL.md`, `.agents/skills/pdf-to-html-vi-layout/SKILL.md`, `si_layout.md`):** trước đây Auto-QA bỏ qua mọi comment HTML nên `<!-- cont -->`, `<!-- p:N -->`/`<!-- /p:N -->`, `<!-- LUKA-CONTINUE -->` và thẻ ngoặc vuông của chế độ giữ thiết kế (`[HEADER]`, `[FIG: ...]`, `[TBL-IMG: ...]`, `[CALLOUT]`, `[FN]`...) có thể lọt vào bản cuối nếu Agent quên chuyển hóa. Nay QA từ chối các dấu này (cả dạng comment lẫn dạng chữ hiển thị như `&lt;!-- cont --&gt;`), bỏ qua nội dung trong `<pre>`/`<code>`/`<textarea>` và các comment ghi chú thông thường; kèm unit test dương/âm, quét lại 62 bản HTML đã xuất không có dương tính giả.

## [1.1.68] - 2026-12-03
### Changed
- **Bổ sung quy tắc mềm có neo giúp Agent chủ động kiểm chứng mục lục in khi phát hiện bất thường ngữ nghĩa (`.agents/skills/split-pdf-book/SKILL.md`):**
  - Giữ nguyên luồng đọc text thuần nhanh gọn khi `toc_pages_text[]` mạch lạc, thứ tự chương và số trang liên tục hợp lý (chặn lạm dụng xuất ảnh trên sách bình thường).
  - Cho phép Agent **chủ động kiểm tra lại mục lục ngay cả khi JSON không bật cờ cảnh báo cứng** (`toc_coverage_warning` / `garbled_toc_adjacent_pages`) khi nhận thấy dấu hiệu bất thường rõ rệt từ nội dung *(nhảy cóc số thứ tự chương, mục lục mở đầu hoặc đứt ngang lưng chừng, văn bản trộn ngang nhiều cột/lệch số trang hoặc điểm bất nhất không thể kết luận chắc từ text thuần)* — đã kiểm chứng thực tế bằng sách có mục lục chú giải 2 trang lách sạch 100% cờ cứng, Agent tự phát hiện đoạn đứt lưng chừng và tách chuẩn đủ `17/17` phần (`456/456` trang).

## [1.1.67] - 2026-12-03
### Fixed
- **Đào sâu tối ưu nhận diện & tách cột mục lục in Tầng 1 qua 30 cuốn sách tiếng Anh đa thể loại mới (tổng kho kiểm định đạt 106 sách / 51.445 trang, 31/106 cuốn đi qua Tầng 1) — nâng tỷ lệ mục lục in sạch 100% từ `83,3%` (`25/30`) lên `100%` (`30/30`) trên tập mới và `98,1%` (`101/103`) toàn kho, không suy thoái trên 76 cuốn cũ (`tools/src/book_splitter/constants.py`, `toc.py`):**
  - **Hỗ trợ mục lục 3 cột dạng lưới thẻ & chốt giữ trang tiếp nối (`toc.py`):** mở rộng tách cột cho bố cục có khối tiêu đề/tóm tắt ngang đỉnh trang (`y <= 0,38`), bổ sung bộ tách 3 cột sạch (`col_id = 1, 2, 3`) theo khe dọc liên tục, và thêm chốt `continues_past_max` ngăn dòng dẫn đầu (`Executive Summary 12`) cắt cụt trang mục lục tiếp nối (`Ch.3 68..Ch.5 122`).
  - **Hỗ trợ trang dàn đôi ngang 2-up chỉ có một nửa là mục lục (`toc.py`, `constants.py`):** tách riêng hai nửa trái/phải của trang ngang (`width >= 1,15 × height`, khe giữa `>= 12 pt`) và chấm điểm độc lập qua `_score_row_subset` để văn xuôi trang đối diện (bản quyền, lời cảm ơn) không làm nhiễu hoặc loại nhầm mục lục; hỗ trợ dấu ngoặc kép đầu dòng trước số trang trái và hiệu chỉnh ngưỡng độ phủ `_check_toc_page_coverage` cho sách 2-up.
  - **Tự động nhận diện mục lục chỉ có siêu liên kết nội bộ không in số trang (`toc.py`, `constants.py`):** nhận tiêu đề số ít `Table of Content`, ánh xạ liên kết nhảy trang nội bộ (`LINK_GOTO`) về đúng dòng tiêu đề (`_attach_goto_links_to_rows`, `_goto_link_stats`, không tốn chi phí thêm khi trang đã có `>= 4` dòng số trang in) và xuất mốc `[pdf p.N]` giữ nguyên thụt lề phân cấp.
  - **Tìm rãnh dọc chính xác bằng sweep-line & hỗ trợ số trang có tiền tố chữ cái (`toc.py`, `constants.py`):** bổ sung `_find_column_gutters` dò đúng khe trắng lệch tâm (`x ≈ 0,53` trên trang lề đóng gáy rộng thay vì ép tâm `0,50`) để không xén mất số trang cột trái; mở rộng `_TOC_LINE_TRAILING_PAGE_RE` và quy tắc ghép dòng đuôi nhận số trang kiểu sổ tay kỹ thuật (`A-1`, `G-1`, `I-1`).
  - **Nhận nhãn chương kèm số thứ tự (`11. CHAPTER 11`), bảng mục lục đặt tên `"Index"` & lọc `Graphs`/`Diagrams` (`constants.py`, `toc.py`):** mở rộng `_BARE_TOC_STRUCTURAL_LABEL_RE` cho tiền tố số thứ tự (khôi phục trọn mục lục dạng bảng có cột `Sl. ... Page No.` thay vì dừng giữa chừng), nhận bảng đầu sách mang tiêu đề `"Index"` chỉ khi đi kèm tiêu đề cột mục lục (`_TOC_TABLE_HEADER_RE`), và bổ sung `Graphs`/`Diagrams` vào `_NON_TOC_LIST_RE`.
  - **Kiểm thử tự động & an toàn hiệu năng (`tests/test_book_splitter.py`):** bổ sung bộ unit test bao phủ cả 6 cơ chế mới cùng chốt âm chống dương tính giả — `237/237` Python, `17/17` PowerShell 5.1, `17/17` PowerShell 7, `ruff` 0 lỗi, kiểm định ReDoS 43 regex × tải xấu 50.000 ký tự `<= 29,7 ms`, `0/106` cảnh báo giả `toc_coverage_warning`, `106/106` sách (`51.445` trang) bảo toàn 100% số trang.

## [1.1.66] - 2026-12-03
### Changed
- **Cải thiện hiển thị tiến độ thân thiện cho người dùng khi chia sách (`.agents/skills/split-pdf-book/SKILL.md`):** cập nhật mô tả quy trình linh hoạt (`2` bước khi sách đã có sẵn danh mục chương chuẩn, `3` bước khi cần phân tích mục lục in) và bổ sung nguyên tắc chỉ liệt kê những bước thực sự cần chạy — không tạo sẵn bước phân tích mục lục rồi đánh dấu bỏ qua/gạch ngang (`Skipped`) gây hiểu nhầm cho người dùng phổ thông, đồng thời diễn đạt tự nhiên thay vì nhắc *"bỏ qua Bước 2"*.

## [1.1.65] - 2026-12-03
### Added
- **Hai lớp cờ bảo vệ kích hoạt AI soi lại mục lục bằng mắt ở Tầng 1 (`tools/src/book_splitter/constants.py`, `toc.py`, `actions.py`, `.agents/skills/split-pdf-book/SKILL.md`):**
  - **Cảnh báo độ phủ mục lục ở Bước 1 (`toc_coverage_warning`):** khi sách dài `>= 80` trang, mục lục in có số trang Ả Rập nhưng số trang lớn nhất chỉ phủ `< 60%` tổng số trang sách (và còn trang kế tiếp), `InspectBook` phát cảnh báo để agent dùng `-ProbePages` hoặc xuất ảnh bằng `tools\pdf_fallback_tools.ps1` (`-Action RenderPages`) kiểm tra ngay (`0/76` dương tính giả trên toàn kho kiểm thử).
  - **Cờ chương / khoảng đầu sách dài bất thường ở Bước 2 (`needs_toc_visual_check`, `suspicious_long_chapters[]`):** nếu khoảng trống trước chương đầu hoặc bất kỳ chương chính nào sau `ResolveSplit` vượt `> 200` trang hoặc `> 35%` tổng số trang (trên sách `>= 60` trang), tự động bật `needs_toc_visual_check = true` và `needs_confirmation = true`, bắt buộc agent xuất ảnh các trang mục lục và trang liền kề để soi lại bằng mắt trước khi cắt.

### Fixed
- **Nâng cấp tổng quát bộ nhận diện & trích xuất mục lục in Tầng 1 (`tools/src/book_splitter/constants.py`, `toc.py`, `features.py`, `planner.py`) — nâng tỷ lệ mục lục in sạch 100% cả biên trang lẫn thứ tự đọc trên 73 sách có mục lục từ `86,3%` (`63/73`) lên `97,3%` (`71/73`), `zero_flags` từ `50/76` lên `62/76`:**
  - **Chuẩn hóa tọa độ trang xoay `page.rotation_matrix` (`constants.py`, `toc.py`, `features.py`, `planner.py`):** quy đổi mọi `bbox` từ `get_text("dict")` sang hệ tọa độ hiển thị xoay ở toàn bộ 4 điểm gọi — xử lý triệt để sách 2-up xoay ngang `90°` (`LaValle` từ đảo trục X/Y thành `102/102` dòng đơn điệu tuyệt đối).
  - **Chống cắt cụt mục lục có nhãn cấu trúc trần & tiêu đề chạy mang số trang (`constants.py`, `toc.py`):** loại `CHAPTER N` / `UNIT N` / `PART N` đứng độc lập và running header `Contents N` / `TABLE OF CONTENTS N` khỏi số trang mục lục; chuyển chốt dừng lùi trang sang trung vị 3 số đầu kết hợp đa số `>= 60%` trong 5 số đầu — khôi phục đủ `100%` trang mục lục trên cả `4/4` giáo trình OpenStax (trước mất `75–83%` đuôi) trong khi vẫn dừng chuẩn trước mini-TOC chương 1 (`Title 17`).
  - **Hỗ trợ mục lục số trang bên trái (1 cột & 2 cột) (`constants.py`, `toc.py`):** bổ sung `_leading_page_stats` yêu cầu chuỗi số tăng có độ trải trang thực, chặn sạch danh sách liệt kê `1, 2, 3...` (`step_eq_1 >= 65%`, `0` dương tính giả trên danh sách cơ quan tác giả `1..80` của `CERN p.2`) và dãy năm `1800..2099` — tách sạch mục lục 2 cột đánh số trái (`USNPS`, từ `n=0` lên `toc=[4, 5, 6]` đơn điệu hoàn chỉnh).
  - **Phân hoạch 2 cột rời nhau theo trung điểm & chống xén/trùng mảnh (`toc.py`):** mở rộng vùng thân 2 cột `y = 0,04..0,97` (sách lề hẹp `UNDP p.12–13`, `LaValle p.3`), phân hoạch rời tuyệt đối theo `x_mid` diệt lỗi nhân bản số trang 1 chữ số sát rãnh, chấm điểm rãnh theo độ rộng khe trắng + ưu tiên tâm `0,50` + phạt số mồ côi chống xén nhãn mục cột 2, và hỗ trợ trang cuối 2 cột chỉ còn `2–3` dòng đuôi (`LaValle p.4`).
  - **Tiêu đề `Contents` hạ thấp, danh mục hình dính chữ LaTeX & bảo toàn thụt lề phân cấp (`constants.py`, `toc.py`):** nhận tiêu đề display `>= 13 pt` tới `y0 <= 0,60` (`UIUC`, `Modern Robotics`), bỏ qua running header nhỏ đầu trang; mở rộng `_NON_TOC_LIST_RE` cho `Listof Figures` (`Bookdown`) và `Table of Figures` (`NASA`); giữ thụt lề `0 / 2 / 4` khoảng trắng theo từng cột (trừ chân trang `y1 > 0,94`) cho mục lục không đánh số (`OECD`).
  - **Kiểm thử tự động (`tests/test_book_splitter.py`):** bổ sung 2 bộ unit test toàn diện cho toàn bộ 7 nhóm sửa lỗi mục lục, xoay trang `90°`, rãnh 2 cột hẹp và 2 lớp cờ cảnh báo soi ảnh mục lục — tổng `236/236` Python, `17/17` PowerShell 5.1, `17/17` PowerShell 7, `ruff` 0 lỗi, ReDoS 50.000 ký tự `<= 18,5 ms`, `77` tệp PDF / `40.463` trang bảo toàn 100% số trang.

## [1.1.64] - 2026-12-03
### Changed
- **Nâng ngưỡng gộp tối thiểu từ `3` lên `5` trang & giữ `Epilogue`/`Afterword` làm `chapter` (`tools/src/book_splitter/constants.py`, `planner.py`):** nâng `DEFAULT_MIN_CHAPTER_PAGES = 5` để tránh chia vụn các đoạn ngắn 3–4 trang (chỉ gộp trong cùng vai trò, bảo toàn `00_front_matter` và không vượt trần `100` trang); gỡ `epilogue`/`afterword` khỏi `_BACK_MATTER_RE` để phần kết tiểu thuyết giữ nguyên vai trò chương chính.

### Fixed
- **Tổng rà soát & mở rộng độ phủ bộ chia sách trên kho 76 sách tiếng Anh đa thể loại / 23 nhà xuất bản (40.007 trang — bổ sung 30 cuốn văn học, nhân văn, luật, chính sách, lịch sử, báo cáo quốc tế cùng kiểm tra trực quan 63 trang ranh giới):**
  - **Lọc rác bookmark MS Word/Acrobat & cây phụ `BOXES`/`FIGURES`/`TABLES` (`toc.py`, `constants.py`):** loại bỏ mốc ẩn `_Hlk`/`_Ref`/`_Toc`/`_GoBack`, bookmark tên tệp Acrobat (`*.pdf`, `Cover-Front`…) và các cây con phụ (`BOXES`, `FIGURES`, `TABLES`, `MAPS`…) trước khi kiểm định đơn điệu; tự động đánh rớt Tầng 0 xuống Tầng 1 khi cây bookmark Word vừa nhiễu rác vừa thiếu mảng cuối sách (UNDP, Open Humanities, World Bank).
  - **Cải thiện chọn cấp chương & gỡ vỏ bọc đơn (`toc.py`):** tự động hạ cấp gỡ vỏ đơn bọc sách/chương (`War and Peace`, `Moby-Dick`, `World Bank`) để bìa sách tự gom vào `00_front_matter`; yêu cầu trung bình `avg_lvl2 >= 8,0` trang và tiểu mục không thập phân khi hạ cấp wrapper `Section` (`FJC Benchbook` gọn 10 phần thay vì 41 mảnh); nới trần chọn cấp cho sách nhiều front/back matter (`Cambridge UP`); gộp cặp bookmark tách dòng (`Chapter 1` + tên chương trên cùng trang như Saylor).
  - **Chuẩn hóa số PUA oldstyle, phân cách PUA & số trang giãn chữ (`constants.py`, `features.py`, `toc.py`):** ánh xạ chữ số kiểu cũ Adobe PUA (`U+F643..F64C`, `U+F730..F739`) sang ASCII, chuyển ký tự phân cách PUA (như `\uf07c` của OECD) sang `" | "`, nhận khoảng trắng rộng `\u2002-\u2009\t` và số trang giãn chữ (`3 8` → `38`, `1 0 9` → `109`) — khôi phục hàng trăm neo số trang Tầng 1 trên FCIC, CUP, OECD và World Bank.
  - **Khôi phục mục lục InDesign `\ufffd` & chốt dừng mục lục chính xác (`toc.py`, `constants.py`, `actions.py`, `SKILL.md`):** hỗ trợ dấu dẫn `\ufffd` (UNESCO) và chấm đầu dòng (WHO); dừng đúng trước bảng `FIGURES`/`TABLES`, trang `Preface` văn xuôi (`WEF`), trang lịch sử tái bản (`May 1939…` của Fed) hoặc khi số trang quay đầu đột ngột (`Title 17`); siết regex số La Mã chuẩn `1..199` (loại từ tiếng Anh như `"civil"`, `"mild"`, `"dim"`); bổ sung cờ `garbled_toc_adjacent_pages` cảnh báo trang mục lục liền kề bị lỗi mã font ToUnicode CMap (`Mises` p.5, đã loại dương tính giả từ đường chấm `\ufffd` đọc rõ trên UNESCO) kèm hướng dẫn trong `.agents/skills/split-pdf-book/SKILL.md`.
  - **Bảo toàn độ dư khi chia nhỏ chương `> 100` trang & giữ đơn điệu chặt ở Tầng 1 (`planner.py`, `alignment.py`):** nâng `k + 1` khi trung bình vượt 90% trần hoặc thử `k + 1` nếu còn `midpoint` (đưa `midpoint` về `0` trên cả 30 cuốn mới, kể cả *War and Peace* 2.299p và *Moby-Dick* 861p); khởi tạo offset thô từ ≥2 tiêu đề cỡ lớn khi không có mỏ neo và bảo đảm ứng viên tiến nghiêm ngặt trong DP (`non_mono = 0`).
  - **Phân loại chuẩn đầu/cuối sách (`constants.py`, `planner.py`):** chặn `PageLabels` nuốt chương đánh số trần `1 ...` theo sau bởi `2 ...` (`FedReserve`); mở rộng từ vựng đầu/cuối sách (`works cited`, `selected bibliography`, `back cover`, `statistical appendixes`, `photo/illustration credits`, `links for print edition`, `creative commons ... preface`, `acknowledgments` ở 20% cuối sách); chặn gán `back_matter` ở 25% đầu sách trước chương 1 và tự quy các mục không nhãn kẹp giữa hai phần cuối sách về `back_matter`.

### Security
- **Triệt tiêu hoàn toàn ReDoS quay lui đa thức & chặn treo CPU ở `ResolveSplit` (`tools/src/book_splitter/constants.py`, `toc.py`, `features.py`, `actions.py`, `alignment.py`):**
  - Viết lại các regex khớp dòng mục lục, nén đường chấm, số trang biên và tiêu đề đầu sách (`_TOC_LINE_TRAILING_PAGE_RE`, `_LONG_DOT_LEADER_RE`, `_EDGE_PAGE_NUM_RE`, `_LETTERSPACED_EDGE_NUM_RE`, `_FRONT_MATTER_RE`, `_STANDALONE_PAGE_NUM_RE`) bằng định lượng chiếm hữu (`++`, `{2,}+`, `*+`) và nhóm nguyên tử `(?>...)`, đồng thời bỏ qua dòng dị biệt `> 500` ký tự — đưa mọi trường hợp tải xấu 50.000 ký tự về tuyến tính `O(N)` (`<= 32 ms` so với `> 29 giây` trước khi vá), hoàn toàn không giảm độ chính xác trên 40.007 trang thực tế.
  - Đặt trần `MAX_RESOLVE_ENTRIES = 1000` cho `ResolveSplit` và giới hạn vòng suy diễn offset thô không mỏ neo ở tối đa `40` mục rải đều (dừng sớm khi đạt `>= 5` mốc đồng thuận).
  - **Kiểm thử tự động (`tests/test_book_splitter.py`):** bổ sung 9 bộ unit test mới (gồm bài test tải xấu ReDoS & trần `ResolveSplit` — tổng 49 test cho `book_splitter`, 234/234 Python, 17/17 PowerShell 5.1 & PowerShell 7, `ruff` sạch, 76/76 sách thực tế bảo toàn 100% trang).

## [1.1.63] - 2026-12-02
### Added
- **Gộp thông minh các phần quá vụn (`< 3` trang) cùng vai trò trong bộ chia sách (`tools/src/book_splitter/planner.py`, `constants.py`):** bổ sung `_merge_tiny_parts` (`DEFAULT_MIN_CHAPTER_PAGES = 3`, chỉ kích hoạt trên sách `>= 30` trang) với 3 chốt chặn bảo toàn cấu trúc:
  - Chỉ gộp trong cùng nhóm vai trò (`chapter` với `chapter`, `back_matter` với `back_matter`; tuyệt đối giữ riêng `00_front_matter` và không gộp xuyên ranh giới đầu/thân/cuối sách).
  - Ưu tiên gộp lùi vào phần trước; tự động chuyển sang gộp tiến khi là phần đầu của nhóm, khi vừa hấp thụ trang ngăn `Part` (`absorbed_part_divider`), hoặc khi gộp lùi vượt trần `100` trang (`max_chapter_pages`).
  - Giữ tên tệp gọn theo phần chủ lớn nhất, ghi rõ các mục đã gộp vào `merged_titles` / `title` (`(+ ...)`) và đánh lại số thứ tự `01_`, `02_` liên tục không bỏ số.

### Fixed
- **Tổng rà soát & gia cố bộ chia sách trên toàn bộ kho 46 sách khoa học thực tế (27.634 trang, gồm cả kiểm chứng trực quan từng ranh giới):**
  - **Sửa lỗi đẩy lệch phụ lục & xóa nhầm `Appendices` trong `_snap_off_by_one_bookmarks` (`toc.py`, `constants.py`):** hỗ trợ ghép 2 dòng tiêu đề liên tiếp (kiểu OpenStax `APPENDIX D` + tên), giữ dòng tiêu đề lớn/đậm sát mép trên `y0 = 0,025..0,065` (AsciiDoc), siết Case 2 chỉ áp cho wrapper trụi (`Appendices`, `Annexes`, `Back Matter`) theo mốc con trực tiếp `_first_child_page` và siết Case 4 không xóa wrapper sở hữu con trực tiếp hoặc kéo dài `> 15` trang (như PreTeXt `Appendices` 72p) — dứt điểm lỗi cắt hụt phụ lục trên OpenStax, AsciiDoc và PreTeXt.
  - **Khôi phục trích xuất số trang tiêu đề chạy & sách lề rộng 6×9 trên giấy Letter/A4 (`features.py`):** xây dựng `hf_text` bảo toàn khoảng trắng rộng (`>= 2`), byte điều khiển/tab (`\x1f`, `\t`) và khoảng trống ngang giữa 2 span (`>= 10 pt`) trước khi chạy `_EDGE_PAGE_NUM_RE`, đồng thời luôn đưa dòng trên cùng (`min_y0 <= 0,25`) và dòng dưới cùng (`max_y1 >= 0,75`) vào vùng quét số trang — khôi phục hàng nghìn neo Tầng 1 trên OpenStax, Pressbooks, InDesign/NASA và bản preprint Cambridge UP / Chapman & Hall.
  - **Nâng chất lượng tự chia chương `> 100` trang & khử nhiễu ký hiệu toán học (`toc.py`, `features.py`, `planner.py`):** giữ thêm tiểu mục cấp 3 (`primary_lvl + 2`, `sub_depth = 2`) làm tầng dự phòng 1b chỉ khi không có tiểu mục L2 trong cửa sổ cân bằng; dùng cỡ chữ trung bình có trọng số `ln["size"]` thay cho `max_size` để chặn mũi tên/ký hiệu toán cao (`→`, `∑`) và drop-cap làm giả tiêu đề lớn; lọc bỏ dòng biểu đồ ký hiệu (`alnum < 55%`) và nhãn cuối phần (`Exercises`, `Problems`, `Summary`) ở Priority 2.
  - **Chuẩn hóa vai trò hậu lục `back_matter` (`constants.py`, `planner.py`):** tôn trọng `role="back_matter"` tường minh từ `spec.json` ở Tầng 1, bổ sung `Back Matter` (PreTeXt), `List of Figures/Exercises/Symbols...` ở 35% cuối sách, `About the Author(s)` ở 15% cuối sách và chuỗi phụ lục chữ cái `A, B, C...` kiểu LaTeX `\appendix` / GNU Texinfo đứng sau `>= 2` chương đánh số.
  - **Kiểm thử tự động (`tests/test_book_splitter.py`):** bổ sung 7 bộ unit test dương/âm mới (tổng 40 test cho `book_splitter`, 225/225 Python, 17/17 PowerShell 5.1 & PowerShell 7, `ruff` sạch, 46/46 sách thực tế PASS Tầng 0, 45/45 nhận đúng trang mục lục Tầng 1 và 706/706 mốc `high` trên toàn bộ 37 cuốn có bookmark không ghép 2-up).

## [1.1.62] - 2026-12-02
### Fixed
- **Mở rộng độ phủ bộ chia sách PDF (`tools/src/book_splitter/`) qua kiểm thử 10 sách khoa học đa dạng mới (tổng 36 sách thực tế / 21.849 trang):**
  - **Mục lục in dùng gạch nối dẫn trang & hậu lục `Annex`/`Annexes` (`constants.py`):** mở rộng `_TOC_DOTTED_RE`, `_TOC_LINE_TRAILING_PAGE_RE` và `_LONG_DOT_LEADER_RE` để nhận và nén chuỗi gạch nối/gạch ngang/gạch dưới (`---`, `–––`, `—`, `___`) phổ biến ở ấn phẩm InDesign/UN như IPCC *(vẫn giữ nguyên bộ lọc chặn phép trừ đơn `x - 5`)*; bổ sung `annex`/`annexes` vào danh mục hậu lục và tiêu đề chương.
  - **Co giãn ngưỡng cụm `global_offset` theo độ dài sách (`alignment.py`):** đặt ngưỡng ủng hộ tối thiểu `min_global_support = max(3, min(12, int(total_pages * 0.04)))` và không dùng các cụm nhiễu nhỏ lẻ khi chưa có `global_offset` tin cậy trên sách dài `>= 80` trang, ngăn 2–3 cặp trùng ngẫu nhiên trên sách xoay ngang 2-up/không số trang làm lệch toàn bộ định vị Tầng 1.
  - **Lọc bookmark ma `# (APPENDIX) Appendix {-}` của Pandoc / R Bookdown (`toc.py`, `constants.py`):** bổ sung Trường hợp 4 trong `_snap_off_by_one_bookmarks` để loại bỏ mục `Appendix`/`Appendices` trụi bị neo nhầm vào đúng trang mục con L2 của chương liền trước *(không có tiêu đề phụ lục trên `p..p+2` và phía sau còn mục chính kế tiếp)*, giữ trọn trang cuối chương mà không chạm các phụ lục thật.
  - **Kiểm thử tự động & kiểm chứng không suy thoái (`tests/test_book_splitter.py`):** bổ sung 3 bộ unit test dương/âm tương ứng (tổng 218/218 Python, 17/17 PowerShell 5.1 & PowerShell 7, `ruff` sạch, 36/36 sách thực tế PASS Tầng 0 và 35/35 nhận đúng trang mục lục Tầng 1).

## [1.1.61] - 2026-12-02
### Changed
- **Chuẩn hóa mẫu bảng phản hồi & bảng xác nhận 4 cột cố định cho skill `split-pdf-book` (`.agents/skills/split-pdf-book/SKILL.md`):** thống nhất tiêu đề 4 cột `STT | Tên phần | Trang PDF | Số trang` cho cả bảng hỏi xác nhận ở Bước 2 lẫn bảng kết quả sau khi chia xong ở Bước 3, bỏ cột `Ghi chú` dư thừa trong bảng và chuyển phần ghi chú *(chương tự tách `> 100` trang hoặc mốc cần kiểm tra)* xuống ngay bên dưới bảng để kết quả nhất quán, gọn gàng qua mọi lượt chạy.

## [1.1.60] - 2026-12-02
### Security
- **Gia cố bảo mật nhánh đọc Bookmark & chia sách (`tools/src/book_splitter/`):**
  - **Chống Prompt Injection tàng hình & tràn ngữ cảnh (`constants.py`, `confinement.py`, `planner.py`, `actions.py`):** mở rộng `_clean_bookmark_title` xóa toàn bộ ký tự ẩn Unicode nhóm `Cf` *(Zero-Width `U+200B..U+200F`, đảo hướng Bidi `U+202A..U+202E`, BOM, gạch nối mềm và khối Unicode Tag `U+E0000..U+E007F`)* trong khi giữ nguyên dấu tiếng Việt; cắt gọn mềm tiêu đề/nhãn bookmark ở mức `300` ký tự *(không cắt dòng thô trang Mục lục in)* và siết chặt giới hạn `MAX_PLAN_STDOUT_BYTES` ngay cả ở phần tử đầu tiên của `_compact_items_for_stdout`.
  - **Chống PDF Outline Bomb & CPU DoS (`toc.py`, `actions.py`):** áp trần mật độ bookmark thô `min(50.000, max(5.000, total_pages × 15))` *(tự động loại bom outline trên PDF mỏng về Tầng 1/2 mà vẫn cho phép tài liệu tra cứu 3.000 trang chứa tới 45.000 bookmark; trên 10.000 mục tự động lọc giữ cấp `<= 3` trong `O(N)`)*; bổ sung bộ đệm dòng theo trang, khử trùng lặp va chạm và ngân sách `250` trang duy nhất trong `_snap_off_by_one_bookmarks`; tiền làm sạch `src_toc` một lần duy nhất (`_preclean_source_toc`) trước khi cắt tệp con trong `split_book`.
  - **Chống Disk Amplification Bomb & `-SpecJson` quá cỡ (`planner.py`, `confinement.py`, `actions.py`):** đặt trần `MAX_SPLIT_PARTS = 500` tệp đầu ra trong `_validate_and_normalize_parts` *(đủ thoải mái cho bách khoa 3.000 trang chia mỗi 6–10 trang/phần, chặn bom nhân bản hàng nghìn tệp)*; bắt buộc `-SpecJson` có đuôi `.json` và dung lượng `<= 10 MB` (`MAX_SPEC_JSON_BYTES`) trước khi nạp vào RAM; giới hạn `<= 5.000` mục TOC trong `resolve_split`.
  - **Kiểm thử tấn công mô phỏng & bảo vệ sách dày (`tests/test_book_splitter.py`):** bổ sung 4 bộ unit test chuyên sâu (Unicode Tag/Bidi + tiêu đề 50 KB, bom 6.000 bookmark trên PDF 50p vs tài liệu API 3.000p có 14.000 bookmark, bom 1.000 bookmark `"Index"` trùng trang, kế hoạch 300 phần hợp lệ vs 501 phần bị chặn, `-SpecJson` sai đuôi/quá cỡ — tổng 215/215 Python, 17/17 PowerShell 5.1 & 7, 26/26 sách thực tế PASS).

## [1.1.59] - 2026-12-02
### Changed
- **Tái cấu trúc `tools/src/book_splitter.py` thành package phân tầng một chiều `tools/src/book_splitter/`:** tách mã nguồn bộ chia sách (~3.000 dòng) thành 7 module tách biệt trách nhiệm không vòng phụ thuộc (`constants`, `confinement`, `features`, `toc`, `alignment`, `planner`, `actions` + `__init__.py` giữ nguyên toàn bộ giao diện công khai); đồng bộ tài liệu kiến trúc và ghi chú kiểm tra kết quả chia sách trong `README.md`, `dev/DEVELOPMENT.md`, `dev/quality_history.md` và `THIRD_PARTY_LICENSES.md`.

### Fixed
- **Nâng cao độ chính xác chia sách trên 26 sách học thuật/kỹ thuật đa dạng (17.508 trang, cả Tầng 0, Tầng 1 và kiểm chứng trực quan từng ranh giới trang):**
  - **Tầng 1 — Tách cột Mục lục in 2 cột & ưu tiên Mục lục có tiêu đề (`toc.py`, `constants.py`):** tách riêng cột trái/phải qua rãnh dọc giữa trang (tránh nối liền 2 chương trên cùng dòng như sách FAA) và nén chuỗi chấm dẫn dài giúp tiết kiệm ~40–50% token; mở rộng nhận diện bảng không phải mục lục (`Errata`, `Change Log`, `Revision/Document History`, `List of Examples/Algorithms/Listings`) trong cửa sổ 5 dòng đầu (`y <= 0,25`) với phạt âm mạnh và ưu tiên chuỗi mục lục có tiêu đề `Contents`/`Table of Contents` thực sự (chặn câu văn thường *"the contents of..."*).
  - **Tầng 1 — Lọc cụm offset nhiễu & ưu tiên cụm neo chủ đạo (`alignment.py`):** loại bỏ các cụm nhảy xa nhỏ lẻ sinh ra từ bảng `Errata`/tra cứu ở đầu sách, luôn ưu tiên neo thuộc cụm có số lượng ủng hộ lớn nhất khi trùng `printed_page`, và luôn đưa ứng viên `printed_page + global_offset` vào tập DP.
  - **Tầng 0 — Cây Bookmark pha cấp, `Part` viết bằng chữ & phần đầu/cuối sách (`toc.py`, `planner.py`, `constants.py`):** bảo toàn chương L1 độc lập đứng trước `Part I` trong cây pha cấp (chuyển con L2 vào `subs`), nâng trần nhận diện lên 12 Part / 20 mục L1, nhận diện nhãn `Part`/`Chapter` viết bằng chữ tiếng Anh (`One`–`Twelve`), bổ sung nhìn trước mốc đầu sách an toàn cho sách mở đầu bằng tên sách/tài liệu kỹ thuật (`Abstract`, `Keywords`, `Errata`, `Executive Summary`, `Revision History`, `Change Log`) mà vẫn chặn trước `Chapter 1` / `Introduction` / mục dài `>= 12` trang, đồng thời gán đúng `back_matter` cho các chỉ mục phụ cuối sách (`Variable/Concept/Command/Python Module Index`, `Acronyms`, `Image Credits`) với chốt chặn không chạm chương đánh số hay giữa sách.
  - **Tự hiệu chỉnh bookmark LaTeX lệch trang & gộp mục `Exercises` lặp lại (`toc.py`, `actions.py`):** tự động đẩy tiến `+1..+2` trang với các bookmark cuối sách bị lệch sang trang cuối chương liền trước (lỗi kinh điển của LaTeX `hyperref` trên `Index`, `Bibliography`, `Appendices`) kèm khôi phục khi 2 mục cuối sách trỏ trùng 1 trang lỗi; tự giáng các mục cuối chương không đánh số lặp lại `>= 2` lần (`Exercises`, `Problems`, `Review Questions`, `Summary`, `Further Reading`…) xuống `subs` để giữ bài tập nằm trọn trong chương chứa chúng.
  - **Chọn điểm tự chia nhỏ chương `> 100` trang theo vị trí đầu trang (`planner.py`):** ưu tiên mốc tiểu mục mở đầu ở phần trên trang (`y <= 0,25`, đọc thuần tọa độ chữ không render ảnh) bên trong cửa sổ khả thi `[min_allowed, max_allowed]`, tránh cắt vào tiểu mục nằm giữa/cuối trang và giữ cân bằng độ dài giữa các phần.
  - **Kiểm thử tự động:** bổ sung 10 unit test dương + âm trong `tests/test_book_splitter.py` (tổng 26 test cho `book_splitter`, 211/211 Python, 17/17 PowerShell 5.1 & PowerShell 7).

## [1.1.58] - 2026-12-01
### Added
- **Skill chia sách PDF (`split-pdf-book`):**
  - Kích hoạt khi người dùng yêu cầu *"chia sách"*, *"tách sách"*, *"tách chương"*, *"chia file PDF"*, *"split book"*… đối với sách PDF tiêu chuẩn (có lớp văn bản) đặt trong `input\`, xuất kết quả gọn vào thư mục riêng `book-split\<tên_sách>\` (tự động đánh số `_2`, `_3`… nếu chia lại, không ghi đè). Từ chối sớm PDF scan thuần ảnh (`SCANNED_PDF`) và áp trần an toàn tối đa `3.000` trang/sách.
  - **Chiến lược 3 tầng tự động (`tools/src/book_splitter.py`, `tools/src/extract_assets.py`, `tools/split_pdf_book.ps1`):**
    - *Tầng 0 (Bookmark điện tử):* kiểm định tính hợp lệ của `doc.get_toc()`, làm sạch byte `\u0000`/ký tự điều khiển, rút gọn stdout theo cấp chương chính (vẫn giữ tiểu mục cấp 2 nội bộ để tách chương dài), tự nhận diện Part chữ La Mã trần kiểu LaTeX (`I`, `II`, `III`…) theo 3 điều kiện cấu trúc chặt, tự hấp thụ trang ngăn Part 0–2 trang vào đầu chương liền sau, tự gộp phần đầu sách theo `PageLabels` khi có tiền tố phi-Ả Rập (`i, ii...`) nhưng vẫn bảo vệ `Chapter 1`, và hỗ trợ `-PlanOut` ghi thẳng kế hoạch JSON vào `work\`.
    - *Tầng 1 (Mục lục in không có Bookmark):* dò trang Mục lục trong 60 trang đầu bằng tái dựng hàng ngang trực quan theo tọa độ `y` (khớp cột số trang căn phải kiểu LaTeX/InDesign/OpenStax và tránh phạt nhầm dòng `List of figures/tables` bên trong `Contents`), sau đó định vị trang PDF thật qua `ResolveSplit` kết hợp 3 tín hiệu (offset header/footer từng đoạn + khớp mờ tiêu đề cỡ chữ lớn + căn chỉnh đồng bộ quy hoạch động DP) kèm tìm kiếm 2 pha tăng tốc.
    - *Tầng 2 (Fallback không có Mục lục):* dò tiêu đề lớn trong sách và trình bảng đề xuất để người dùng xác nhận trước khi cắt.
  - **Bảo toàn 100% trang & tự tách chương dài `> 100` trang:** tách riêng `00_front_matter` và phần cuối sách (`Appendix`, `Answer Key`, `Solutions`, `References`, `Bibliography`, `Index`…), tự chia cân bằng mọi chương `> 100` trang theo mốc tiểu mục cấp 2 → tiêu đề lớn → điểm giữa, xác thực 0 sót trang / 0 trùng trang (`[SPLIT QA PASS]`).
  - **Rào chắn chống tràn ngữ cảnh & chống lặp:** tự rút gọn bản xem trước `suggested_plan[]` / `resolved_entries[]` trên stdout khi `> 120` mục hoặc `> 40 KB` *(khi đã ghi đầy đủ vào `-PlanOut`, vẫn giữ đầu + cuối + mọi mốc `medium`/`low` & chương tự tách)*, tóm gọn danh sách tệp `SplitBook` khi `> 150` tệp, khóa vòng trùng tên thư mục `<= 9999`, và quy định hạn mức `5 / 5 / 5` kèm nguyên tắc dừng sớm khi 2 lần liên tiếp không tiến triển trong `.agents/skills/split-pdf-book/SKILL.md`.
  - **Đồng bộ hệ sinh thái & kiểm thử:** cập nhật `AGENTS.md`, `.claude/skills/split-pdf-book/SKILL.md`, `.claude/settings.json`, `.agents/adapters/claude-code.md`, `.gitignore`, `README.md`, `THIRD_PARTY_LICENSES.md`, `dev/DEVELOPMENT.md`, `dev/quality_history.md`; bổ sung 16 unit test trong `tests/test_book_splitter.py`, kiểm thử tích hợp end-to-end qua `extract_assets.exe` trong `tests/test_powershell.ps1` và kiểm định hợp đồng trong `tests/test_skill_contracts.py`.

## [1.1.57] - 2026-12-01
### Changed
- **Chuẩn hóa bộ thẻ mở–đóng thống nhất cho tệp trung gian `work\translated.md` & lồng `[FIG-LABELS]` vào trong `[FIG]` (skill `pdf-to-html-vi-layout`):**
  - Mọi thẻ bọc nội dung trong `.agents/skills/pdf-to-html-vi-layout/si_translation.md` (`[HEADER]`, `[FOOTER]`, `[FIG: ...]`, `[FIG-LABELS]`, `[DIAGRAM-A]`, `[CALLOUT]`, `[FN]`) đều bắt buộc dùng cặp mở–đóng `[TAG] ... [/TAG]` (hỗ trợ cả 1 dòng lẫn nhiều dòng); chỉ 2 thẻ chèn vị trí không bọc văn bản (`[TBL-IMG: ...]` và `<!-- cont -->`) là thẻ đơn.
  - Quy định đặt `[FIG-LABELS] ... [/FIG-LABELS]` lồng bên trong `[FIG: ...] ... [/FIG]` (ngay sau chú thích, hoặc làm nội dung duy nhất khi ảnh không có chú thích gốc) để ánh xạ 1–1 sang `<figure><img><figcaption>...<span class="fig-labels">...</span></figcaption></figure>` ở Bước 3, kèm ví dụ cấu trúc đầy đủ trong Mục 4 của `si_translation.md`.
  - Đồng bộ quy tắc thẻ mở–đóng, danh sách chốt chặn rà sót thẻ thô và thông số kích thước `si_translation.md` (`~165 dòng / ~30 KB`) sang `.agents/skills/pdf-to-html-vi-layout/SKILL.md` và `.agents/skills/pdf-to-html-vi-layout/si_layout.md`.
- **Tinh gọn hướng dẫn sử dụng trong `README.md`:** tách mục *Hướng dẫn chung* và *Dùng với Antigravity*, rút gọn câu lệnh mẫu và đồng bộ phần *Dùng với OpenCode*.

## [1.1.56] - 2026-12-01
### Fixed
- **Mục 3 trong `.agents/adapters/opencode.md` (kiểm chứng trên OpenCode 2.4.3):** ghi rõ `read` đọc trọn tệp PDF/ảnh trong một lần gọi (không cắt trang, bỏ qua `offset`/`limit`) và ngưỡng cứng `20 MiB` với thông báo `Media exceeds 20971520 byte ingestion limit` — gặp thông báo đó thì chuyển sang `RenderPages`, không kết luận tệp hỏng.
- **Mục 3 trong `.agents/adapters/opencode.md` (kiểm chứng trên OpenCode 2.4.3, model không có PDF input):** `read` trên tệp `.pdf` báo `this model does not support pdf input` khi model chỉ có image input — ghi rõ đây là tín hiệu chuyển ngay sang `RenderPages` chứ không phải lỗi tệp và không được kết luận PDF rỗng; thêm nhánh model không có cả image input thì báo người dùng đổi model.
- **Mục 1 trong `.agents/adapters/opencode.md` (kiểm chứng trên OpenCode 2.4.3):** bỏ khẳng định sai "agent không nhận được byte, đường dẫn hay tên tệp gốc". Ghi đúng hai dạng agent nhận được tùy model — có PDF input thì nhận nội dung nhưng không có đường dẫn; không có PDF input thì nhận ghi chú `Attached file:` kèm đường dẫn tuyệt đối nhưng không có nội dung — thêm bước dùng trực tiếp đường dẫn đó sau khi `Test-Path` (không cần chép vào `input\`), thêm quy tắc không kết luận tệp rỗng khi không nhận được cả hai, và nêu lý do cấm đọc `opencode.db` (dữ liệu phiên riêng tư, schema nội bộ). Đồng bộ câu hướng dẫn tương ứng ở mục *Dùng với OpenCode* trong `README.md`.
- **Giới hạn `read` trong `.agents/adapters/opencode.md` (đo trên OpenCode 2.4.3):** ghi đủ hai ngưỡng 2.000 dòng và 50 KiB mỗi lần gọi (cắt trọn dòng, đọc tiếp bằng `offset`/`limit`), nêu mật độ chữ thật (bản dịch ~10 trang ≈ 66 KB nên bị cắt ở khoảng trang 8 dù chưa tới 2.000 dòng) và nhắc bỏ tiền tố số dòng khi dùng `oldString` của `edit`.

## [1.1.55] - 2026-11-30
### Added
- **Bộ chuyển đổi cho OpenCode (`.agents/adapters/opencode.md`):** ghi rõ OpenCode không lưu tệp PDF đính kèm trong chat ra đĩa (agent chỉ nhận nội dung đã đọc, không có đường dẫn) nên phải đề nghị người dùng đặt tệp vào `input\` và không được đoán tệp thay thế; kèm cách chạy lệnh bằng `shell` (một lệnh mỗi lần gọi, `timeout` cho Bước 4), ghi nhận năng lực của `read` với PDF/ảnh (kèm giới hạn trần 2.000 dòng) và bảng ánh xạ `read`/`write`/`edit`/`glob` cho các thao tác "đọc theo đoạn", "mở xem song song", "ghi nối dần" (kể cả bước đọc lại `work\glossary.md` từ Lô 2). `AGENTS.md` đồng bộ dấu hiệu nhận diện môi trường OpenCode (`<env>` chứa `Working directory` / `Workspace root folder`) và liên kết tới bộ chuyển đổi này; `README.md` bổ sung mục hướng dẫn *Dùng với OpenCode*.

## [1.1.54] - 2026-11-30
### Added
- **Quy trình bảng thuật ngữ lũy tiến (`work\glossary.md`) cho tài liệu dài phải chia lô dịch (cả hai skill `pdf-to-html-vi` và `pdf-to-html-vi-layout`):**
  - **Cơ chế mô phỏng dịch giả con người theo từng lô:** kích hoạt tự động khi tài liệu phải chia lô (`> 10 trang` ở `pdf-to-html-vi`, `> 6 trang` ở `pdf-to-html-vi-layout`; áp dụng cho cả PDF chuẩn lẫn PDF scan dài; tài liệu ngắn dịch 1 lần thì bỏ qua). Lô 1 đọc lướt để khởi tạo `work\glossary.md` rồi bám sát dịch; từ Lô 2 trở đi luôn đọc lại bảng hiện có, ghi nối dần thuật ngữ mới phát sinh (không sửa đè mục cũ) rồi mới dịch, và tự dọn sạch cùng thư mục `work\` ở Bước 4.
  - **Tiêu chí chọn lọc tinh gọn trong `si_academic_html.md` và `si_translation.md` (Mục 3):** gồm *Quy tắc Vàng* tách thành 3 gạch đầu dòng rành mạch, 4 nhóm *Bắt buộc ghi*, 4 nhóm *Tuyệt đối không ghi* (kể cả thuật ngữ chỉ xuất hiện 1 lần đã được câu gốc giải thích ngay tại chỗ), định dạng 1 dòng tối giản `- <EN> → <VI dùng lại>` kèm nhãn thống nhất `[đã chú thích lần đầu]` (vế phải chỉ ghi dạng dùng lại sạch để tránh mở ngoặc lặp ở các lô sau) và ngân sách mềm (`15–35` mục cho Lô 1, `5–15` mục mới mỗi lô sau).
  - **Đồng bộ bộ chuyển đổi & thông số kích thước:** bổ sung `work\glossary.md` vào quy ước `"ghi nối dần"` trong `.agents/adapters/antigravity.md` và `.agents/adapters/claude-code.md`; cập nhật thông số kích thước `si_academic_html.md` (`~294 dòng / ~41 KB`) và `si_translation.md` (`~156 dòng / ~29 KB`) trong hai tệp `SKILL.md`.

## [1.1.53] - 2026-11-29
### Added
- **Bộ 4 tệp PDF kiểm chứng bảo toàn thiết kế thực tế (`demo/layout_benchmark/`):** bổ sung 4 tài liệu born-digital chuẩn khoa học–kỹ thuật (tổng 17 trang, phủ đủ cả 4 loại hình ảnh `raster`, `vector`, `hybrid` và `table_cell`) kèm bộ script tạo lại trong `demo/layout_benchmark/src/` (`build_all.py`, `common.py`, `doc01_ieee.py`–`doc04_landscape.py`) và tài liệu mô tả chi tiết trong `demo/README.md`:
  - `01_ieee_2col_signal_processing_5p.pdf` (A4 dọc, 5 trang): bài báo IEEE 2 cột, `Algorithm 1`, bảng 9 cột gộp ô vắt trang (`Table I`), 7 phương trình đánh số, `References` 2 cột.
  - `02_textbook_margin_heat_transfer_4p.pdf` (A4 dọc, 4 trang): chương giáo trình lề bất đối xứng 66/30, 4 hộp sư phạm mã màu, bảng `Table 4.1` kèm 4 ảnh nhỏ `table_cell`, bài tập lồng cấp.
  - `03_policy_report_energy_storage_4p.pdf` (A4 dọc, 4 trang): báo cáo kỹ thuật–chính sách có banner tối màu, 4 thẻ KPI, khối 60/36 kèm hộp tối `Technical Spotlight`, 3 thẻ kịch bản, ma trận huy hiệu trạng thái và lưới 4 trụ cột.
  - `04_landscape_deck_ml_inference_4p.pdf` (A4 ngang, 4 trang): bộ slide khổ ngang 60/40, sơ đồ luồng, bảng 9 cột dày và hàng 3 biểu đồ bằng chiều cao kèm dải kết luận nền tối.

### Fixed
- **Cải thiện thực chứng độ ổn định bố cục HTML & PDF trong `si_layout.md` (chế độ `pdf-to-html-vi-layout`):**
  - **Chặn vỡ bố cục nhiều cột / thẻ KPI / lề bên khi xuất PDF & chuẩn hóa khổ giấy A4:** bắt buộc mọi truy vấn responsive màn hình nhỏ phải viết `@media screen and (max-width: ...)` (cấm viết thiếu `screen and` khiến vùng in A4 `~703px` kích hoạt nhầm bố cục 1 cột di động) và đặt `@page { size: A4; margin: 10mm 12mm; }` trong Global CSS mẫu (khổ ngang vẫn đổi sang `size: A4 landscape;`).
  - **Chuẩn hóa công thức đánh số `.eq-row` / `.eq-main` / `.eq-num` & triệt tiêu thanh cuộn dọc thừa:** bổ sung bộ class công thức vào Global CSS mẫu (`overflow-x: auto; overflow-y: hidden; padding: 4px 0;` trên HTML, `.eq-main mjx-container { margin: 0 !important; }` và `overflow: visible !important;` trong `@media print`), đồng thời bắt buộc tách số hiệu `(1)`, `(4.3)` ra `<span class="eq-num">` thay vì nhồi `\qquad (1)` trong LaTeX — giúp số phương trình thẳng hàng sát mép phải trên HTML và xóa hoàn toàn thanh cuộn xám trên PDF.
  - **Chống gãy số trang ở thanh đầu/chân trang:** thêm `.running-header > :last-child, .page-footer > :last-child { flex-shrink: 0; white-space: nowrap; }` để nhãn `Trang X / Y` / `Slide X / Y` không bị bẻ thành 2 dòng.
- **Đồng bộ thông số kích thước `si_layout.md` trong `.agents/skills/pdf-to-html-vi-layout/SKILL.md`** (`~264 dòng / ~25 KB`).

## [1.1.52] - 2026-11-29
### Changed
- **Đồng bộ tài liệu dự án & lịch sử chất lượng:** bổ sung `mathjax_guard.py` vào danh sách mã nguồn `tools/src/` trong `README.md`, `THIRD_PARTY_LICENSES.md` và `dev/DEVELOPMENT.md`; bổ sung `main_text.py` vào sơ đồ phân tầng `figure_detector/` trong `dev/DEVELOPMENT.md`; sửa lỗi chính tả nhỏ và bổ sung mục `demo/` & `dev/` trong `README.md`; cập nhật phạm vi phiên bản trên `dev/quality_history.md` tới `v1.1.52`.
- **Thu hẹp quyền mặc định của CI (`.github/workflows/ci.yml`):** khai báo rõ `permissions: contents: read` theo nguyên tắc đặc quyền tối thiểu cho workflow kiểm thử.
- **Chuẩn hóa kết thúc dòng (EOF LF):** bổ sung ký tự xuống dòng cuối tệp cho `dev/ab_history/ab_key_AB9.json` và `dev/ab_history/ab_key_AB10.json`.

## [1.1.51] - 2026-11-29
### Added
- **Bổ sung bộ PDF thử thách SI thủ công trong `demo/`:** thêm bài báo khoa học giả lập 3 trang do AI tạo (`demo/SI_Benchmark_Paper_Demo.pdf`, phủ đủ 3 loại ảnh `raster` / `vector` / `hybrid`, bảng học thuật 8 cột, công thức toán, quy đổi đơn vị, thang rào đón/thống kê Mục 2.2 và ngắt trang `<!-- cont -->`), script tái tạo `demo/build_si_benchmark_pdf.py` và `demo/README.md` ghi rõ nguồn gốc mô phỏng AI.

### Changed
- **Mở rộng thang mức khẳng định, nhân quả, thống kê & đồng bộ ví dụ *few-shot* trong cả hai bộ SI dịch thuật (`si_academic_html.md`, `si_translation.md`):**
  - Mục 2.2 bổ sung đầy đủ các nhóm từ khoa học dễ dịch lệch bậc: rào đón yếu & tường thuật quan điểm tác giả khác (`appear/seem to`, `tend to`, `may not` ≠ `cannot`, `observe/find`, `is consistent with/supports`, tách `demonstrate` khỏi `prove`, `confirm/establish`, `hypothesize`, `argue/claim`); phân tách nhóm tương quan/đóng góp (`associated with`, `predict`, `contribute to`, `mediate/modulate`) với nhân quả trực tiếp (`cause/induce/lead to/drive`); tách `significant` (*có ý nghĩa thống kê*) khỏi `substantial/considerable` (*đáng kể*), `percentage points` (*điểm phần trăm*) khỏi `%`, bổ sung `negligible`/`marginal(ly)`/`comparable`; khóa biên logic (`no evidence of X` ≠ không có X, `necessary` ≠ `sufficient`, `if` ≠ `only if` ≠ `iff`, `at least/at most`) và cấm cả việc tự lược bỏ rào đón/phạm vi giới hạn.
  - Mục 2.1 đồng bộ toàn bộ 6 ví dụ *few-shot* cho nhất quán 100% với Mục 2.2 (sửa `significant` → `substantial` ở #1, giữ lực khẳng định `overcomes` ở #3, sửa `suggests` → *gợi ý* / `established` → *xác lập* / `correlation` → *mối tương quan* ở #4, chuẩn hóa #5/#6) và bổ sung ví dụ #7 minh họa kết quả thống kê, điểm phần trăm và phủ định bằng chứng (`no evidence`).
- **Chuẩn hóa độ chính xác quy đổi đơn vị & định dạng số liệu khoa học ở Mục 3 (`si_academic_html.md`, `si_translation.md`):**
  - Giải quyết mâu thuẫn giữa ví dụ quy đổi (`5 lbs → khoảng 2,3 kg`, `10 inches → 25,4 cm`) và quy tắc làm tròn: giữ số quy đổi gọn, chính xác (không làm tròn thô thành `2 kg`, không kéo dài đuôi thập phân thừa), giữ độ chi tiết tương đương khi số gốc có nhiều chữ số thập phân (`5,25 lbs → khoảng 2,38 kg`, `1,250 inches → 31,75 mm`), chỉ thêm *"khoảng"* khi có làm tròn và bỏ *"khoảng"* khi đúng tuyệt đối theo hệ số định nghĩa.
  - Thống nhất phạm vi dùng dấu `,` thập phân cho cả văn xuôi, bảng biểu (`<table>`) và nhãn sơ đồ Nhóm A, đồng thời quy ước đổi dấu phẩy phân cách trong khoảng tin cậy/cặp tọa độ thành dấu `;` (`95% CI [0.42, 0.89]` → `khoảng tin cậy 95% [0,42; 0,89]`).
- **Đồng bộ quy tắc cấm macro LaTeX và lệnh riêng của MathJax sang Pha 2 (`si_translation.md`):** bổ sung quy định không định nghĩa macro LaTeX (`\newcommand`, `\def`, `\let`, `\newenvironment`...), không dùng `\mmlToken`/`\bbox`/`\require` (đóng khung dùng `\boxed{...}`), và bọc tên lệnh LaTeX nhắc trong câu văn bằng backticks (`` `\url` ``) ngay từ bước tạo `work\translated.md` để tránh bị Auto-QA chặn lại ở Bước 4.
- **Giữ nhất quán thuật ngữ khi dịch súc tích cho cột bảng/hộp hẹp (`si_translation.md` Mục 4.4):** ưu tiên dùng ký hiệu/từ viết tắt đã định nghĩa trong bài (vd `RMSE`, `SD`, `CI`) hoặc lược từ nối thừa, tuyệt đối không đổi sang thuật ngữ khác làm lệch với thân bài và không cắt từ khóa bản chất của đại lượng (vd *trung bình* vs *trung vị*, *hiệu chỉnh* vs *thô*).
- **Làm rõ Ưu tiên #4 và chuẩn hóa văn phong thích ứng (*Adaptive Tone*) trong `si_academic_html.md`:** sửa Ưu tiên #4 thành *Bảo toàn cấu trúc & định dạng nhấn mạnh gốc* (giữ phân cấp mục, bảng, danh sách, đậm/nghiêng và bố cục phụ 2–3 cột khi an toàn; thân bài đa cột vẫn bắt buộc gộp về 1 cột theo Mục 4.2), đồng thời thay mục *Ưu tiên giọng chủ động (Có điều kiện)* ở Mục 2 bằng *Văn phong thích ứng* tách rõ tài liệu khoa học/kỹ thuật/y sinh (giữ giọng khách quan, câu bị động thực nghiệm khi đặt trọng tâm vào đối tượng nghiên cứu) và tài liệu xã hội/truyền thông/phổ thông (ưu tiên giọng chủ động sáng rõ).
- **Bỏ quy định chèn dấu `...` nhân tạo ở ngắt trang `<!-- cont -->` (`si_layout.md` Mục 3.2):** khi phần cuối câu ở đầu trang sau ngắn (và không kéo theo `[FN]` của trang sau) thì có thể kéo nốt sang cuối trang trước để câu trọn vẹn; nếu dài hơn hoặc cần giữ sát ranh giới trang gốc thì nối tiếp tự nhiên qua hai trang bằng `<p style="text-indent: 0;">` (giữ chữ thường), tuyệt đối không tự chèn `...` hai đầu gây nhầm là lược bớt nội dung hoặc lẫn ký hiệu toán học.
- **Làm rõ quy định cỡ chữ trong `si_academic_html.md` (Ưu tiên #3 & Mục 4.1):** tách rõ cỡ chữ thân bài mặc định `18px` với ngưỡng tối thiểu `14px` dành cho thành phần phụ (chú thích, ghi chú bảng, bảng nhiều cột), khớp quy định giữ nguyên `body { font-size: 18px }` và giữ `html` ở mức mặc định để tương thích `reader_shell.html`.

### Fixed
- **Sửa mâu thuẫn câu chữ về `<figcaption>` với dòng dịch nhãn ảnh (`fig-labels` / `[FIG-LABELS]`) trong `si_layout.md` và `si_academic_html.md`:** thống nhất điều kiện chỉ thêm `<figcaption>` khi bản gốc có chú thích hoặc khi ảnh có dòng dịch nhãn chữ trên hình, không tự bịa số hình hay chú thích.
- **Sửa lỗi gốc `rem` và phân tầng cỡ chữ trong `si_layout.md` (Mục 2.1 & 2.4):** đặt `html { font-size: 18px; }` (`body { font-size: 1rem; }`) và chuyển `@media print` sang `html { font-size: 10.5pt; }` để các thành phần dùng `rem` (`.running-header`, `.footnotes`, `.table-note`, `figcaption`, `table`, `pre`) hiển thị đúng ngưỡng `14,04px–16,2px` trên màn hình và không bị to hơn thân bài khi xuất PDF; thêm `font-size: 1em;` cho `pre code` chặn lỗi co chữ 2 lần; bổ sung phân tầng Mục 2.1 (`14px–16.5px` cho văn bản phụ đọc theo câu/đoạn, mở ngoại lệ `12px–13.5px` cho nhãn ngắn/sơ đồ Nhóm A/bảng quá dày, sàn tuyệt đối `12px`).

## [1.1.50] - 2026-11-29
### Fixed
- **Quy tắc font của chế độ giữ thiết kế tự mâu thuẫn với class `.cjk`:** `si_layout.md` Mục 2.1 cấm khai báo `font-family` nào ngoài `--font-sans`/`--font-mono`, nhưng bộ CSS bắt buộc ở Mục 2.4 lại có `.cjk` dùng font có chân (Noto Serif SC, Yu Mincho, SimSun). Nay:
  - Mục 2.1 ghi rõ ngoại lệ `.cjk` cho đoạn chữ Trung/Nhật/Hàn mà Inter không có, bọc trong `<span class="cjk" lang="zh|ja|ko">`;
  - `.cjk` ở cả hai skill dùng font không chân có sẵn trên Windows (Microsoft YaHei, Yu Gothic, Malgun Gothic), thêm `.cjk:lang(ja)` và `.cjk:lang(ko)` để chữ Nhật, chữ Hàn hiện đúng kiểu; mục tự kiểm 4 của `si_academic_html.md` nhắc ghi `lang`;
  - sơ đồ Nhóm A dựng lại bằng HTML dùng font `--font-sans` (trước đây ghi "font của `.pdf-page`", dễ hiểu nhầm thành font của PDF gốc).

## [1.1.49] - 2026-11-28
### Changed
- **Hai skill dịch giữ nguyên mức khẳng định khi tránh lặp từ** (`si_academic_html.md` và `si_translation.md`, Mục 2.2): trước đây skill dặn "đa dạng hóa cách diễn đạt" và lấy ví dụ `understand` → *hiểu rõ / nắm vững / thấu suốt* (các từ mạnh yếu khác nhau), nên agent có thể đổi luân phiên "cho thấy / chứng minh / chỉ ra" làm lệch mức khẳng định của bài khoa học. Nay:
  - chỉ chọn từ đồng nghĩa **cùng mức nghĩa** với từ gốc; chỉ đa dạng hóa từ nối, động từ thông thường và cấu trúc câu không mang mức độ;
  - thuật ngữ và các từ mang mức khẳng định (động từ tường thuật, khả năng, mức chênh lệch, tần suất, phạm vi) dịch thống nhất trong cả tài liệu, kèm thang gợi ý từ yếu đến mạnh (`may` → *có thể* … `demonstrate/prove` → *chứng minh*);
  - không tự thêm từ nhấn (*rất*, *hoàn toàn*, *rõ ràng*, *đáng kể*) khi bản gốc không có;
  - `si_academic_html.md`: mục "Xử lý Mơ hồ 3 cấp độ" chuyển lên Mục 2, cùng chỗ với `si_translation.md`.
- **Quy đổi đơn vị Anh → mét giữ số gốc đứng trước** (Mục 3 của hai tệp SI): `5 lbs (khoảng 2,3 kg)`, `77°F (25°C)` thay cho `2,27 kg (5 lbs)`; số quy đổi không được ghi chính xác hơn số gốc, làm tròn thì thêm "khoảng"; dữ liệu trong bảng giữ nguyên, chỉ thêm một dòng ghi chú quy đổi ngay dưới bảng cho các đơn vị có trong bảng.
- Cập nhật kích thước ghi trong hai `SKILL.md` cho `si_academic_html.md`, `si_translation.md` và `si_layout.md`.

## [1.1.48] - 2026-11-27
### Changed
- **Gom các phép thử "đoạn văn" của bộ tách hình về một chỗ:** 11 chỗ trong `pipeline.py`, `merge.py`, `raster.py`, `captions.py`, `vector.py` tự viết điều kiện "khối chữ thường từ N từ trở lên" (12, 10 hoặc 6 từ, có nơi bỏ qua nhãn trục ngắn) nay gọi các hàm có tên trong `text.py`: `_is_paragraph` (≥ `PARAGRAPH_MIN_WORDS` = 12 từ, tùy chọn `axis_labels_ok`), `_is_sentence` (≥ `SENTENCE_MIN_WORDS` = 10 từ), `_blocks_caption_search` (chú thích hoặc câu), `_blocks_axis_labels` (chú thích hoặc ≥ `PHRASE_MIN_WORDS` = 6 từ không phải nhãn trục ngắn). Mỗi ngưỡng có chú thích kèm tỷ lệ đo trên DocLayNet; `dev/detector_rules.md` §11.1 ghi nơi nào dùng hàm nào.
  - Không đổi ngưỡng hay điều kiện nào: DocLayNet (cả 4 tập, 14.117 trang) và 487 tài liệu đầy đủ (482 bài arXiv của tập tune, 5 sách) cho khung hình trùng hệt v1.1.46 trên mọi trang.

## [1.1.47] - 2026-11-27
### Changed
- **Hai skill dịch thống nhất cách dịch nhãn chữ trên ảnh giữ dạng PNG (Nhóm B):** trước đây chỉ sơ đồ dựng lại bằng HTML/CSS (Nhóm A) được dặn dịch nhãn, nên với ảnh PNG agent lúc bỏ qua nhãn, lúc dịch, lúc đặt chữ dịch đè lên ảnh (xô lệch). Nay cả hai skill:
  - cấm đặt chữ dịch chồng lên ảnh, ảnh giữ nguyên;
  - ghi các cặp nhãn **gốc → dịch** in nghiêng trong `<span class="fig-labels">` ở cuối `<figcaption>`, ngay sau chú thích; hình không có chú thích thì `<figcaption>` chỉ chứa dòng nhãn, ngay dưới ảnh;
  - không dịch số, đơn vị, ký hiệu, chữ đánh dấu hình con, tên riêng, chữ đã là tiếng Việt; không còn nhãn cần dịch thì không thêm dòng;
  - `pdf-to-html-vi`: `si_academic_html.md` Mục 4.3 ý 5, CSS `.fig-labels`, mục tự kiểm 2;
  - `pdf-to-html-vi-layout`: tag mới `[FIG-LABELS]` trong `work\translated.md` (`si_translation.md`), quy tắc dựng và CSS trong `si_layout.md`, danh sách tag trong `SKILL.md`.

## [1.1.46] - 2026-11-27
### Fixed
- **Số trang đặt cao ở chân trang không được nhận là chân trang lặp lại:** `running_heads.py` tìm đầu trang trong 16% đầu trang nhưng chỉ tìm chân trang trong 10% cuối trang (con số mồi ban đầu, không dựa trên số liệu). Theo nhãn DocLayNet tập tune, 10% cuối trang chỉ chứa 81,6% khung Page-footer, còn 16% chứa 99,9% (`dev/doclaynet_reference.md` §9, §16). Nâng `BOTTOM_BAND` từ 0,10 lên 0,16, bằng `TOP_BAND`:
  - 482 bài arXiv đầy đủ của tập tune (`no-upload-dev/arxiv-b1…b3`), 7.350 trang khớp DocLayNet: chân trang tìm thấy 4.142 → 4.714 / 4.779 (86,7% → 98,6%), đầu trang không đổi; trong 690 dòng mới nhận là đầu/chân trang trên mọi trang, khoảng 24 dòng nhận nhầm (số phương trình lặp lại ở cùng độ cao, cột số của một bảng xoay, dòng cuối chú thích lặp qua 3 trang). Chỉ 1 trang đổi khung hình (1001.1349 p14: cạnh dưới lùi 6,8 pt, bớt lấn vào chú thích), không trang nào kém đi.
  - 5 sách trong `no-upload-dev/typical-pdf`: 0 trang đổi khung hình.
  - DocLayNet chạy từng trang riêng, không có ngữ cảnh cả tài liệu, nên bước tìm đầu/chân trang lặp lại không chạy: kết quả không đổi.

## [1.1.45] - 2026-11-27
### Fixed
- **Khung hình gộp hoặc nới lấn vào văn bản chính bên cạnh:** chốt "không nuốt đoạn văn" cũ chỉ chặn khi khung trùm phần lớn một đoạn dài, nên bước gộp hai ảnh cùng chú thích hoặc bước gắn nhãn vẫn đẩy khung lấn vài dòng vào cột chữ (Surgical Atlas p248: hai ảnh gộp lấn sang cột phải; Book of Proof p262: mẫu số "x" của phân số trong câu văn bị lấy như nhãn trục). Module mới `figure_detector/main_text.py` chấm mỗi khối chữ thường từ 13 từ trở lên trên thang 100 điểm theo 8 đặc điểm (bề rộng so với trang, số ký tự mỗi dòng, tỷ lệ từ viết thường, từ là chữ, chữ số, trùng phông và cỡ chữ chính của trang, số từ); khối từ 70 điểm là văn bản chính (`DetectorConfig.main_text_min_words = 13`, `main_text_min_score = 70`):
  - bảng điểm học từ khối Text/List-item và chữ trong hình `Picture` của tập tune DocLayNet; ở ngưỡng 70 khoảng 97% khối văn bản chính đạt, không khối chữ nào trong hình ở tập val/test đạt; chọn 13 từ để bỏ tên trục và câu trong hình dài đúng 12 từ;
  - không bước gộp nào (`_violates_merge_invariants`) và không bước gắn nhãn nào (nhãn trục, dòng nhãn kề, nhãn nối bằng nét, ảnh ký tự) được làm khung mới chồng lên khối văn bản chính quá 2 pt theo cả hai chiều; điểm chỉ tính khi có bước cần kiểm tra, mỗi trang một lần, tốc độ không đổi;
  - DocLayNet (cả 4 tập, 14.117 trang): hình đúng giữ nguyên 4.786, ảnh dính chữ 154 → 153, trang lỗi nặng 466 → 465, F1 0,8947 → 0,8944; 3 trang đổi. 5 sách trong `dev/typical-pdf`: 4 trang đổi, đều tốt hơn (Surgical Atlas p248, Book of Proof p39, p261, p262).
  - Thêm test `TestMainTextGuard`.

## [1.1.44] - 2026-11-27
### Fixed
- **Số trên trục bị cắt khỏi ảnh khi PDF vẽ mỗi ký tự thành một ảnh nhỏ:** một số công cụ vẽ đồ thị cũ (PDF khoảng 2007–2010) xuất từng chữ số, tên trục, nhãn (a)(b)(c) thành một ảnh tí hon riêng thay vì chữ. Các bước gắn nhãn chỉ làm việc với chữ nên không thấy chúng, còn bước tách ảnh bỏ từng ảnh vì quá nhỏ, nên ảnh hình trong bản dịch mất hết số trên trục (DocLayNet 1001.3166, 1001.3299, 1002.2663…). Bước mới `_attach_glyph_images` (`DetectorConfig.glyph_image_max_dim = 12`, `glyph_image_max_gap = 8`) kéo vào khung các ảnh có cạnh dài tối đa 12 pt nằm cách khung tối đa 8 pt:
  - khoảng cách đo từ khung trước bước này, không lan dần qua ảnh bên cạnh, nên lấy được hàng số sát khung (thường cách 3–8 pt) và cố ý bỏ tên trục ở xa hơn (15–30 pt);
  - bỏ qua ảnh nằm trong đoạn văn hoặc bảng, ảnh làm khung chạm chú thích hay hình khác, vượt rãnh cột hoặc cạnh cột chữ;
  - DocLayNet (cả 4 tập, 14.117 trang): hình đúng 4.776 → 4.786, hình cắt nặng 297 → 285, cắt nhẹ 113 → 115, trang lỗi nặng 473 → 466; ảnh dính chữ (154), gộp lệch, bỏ sót, F1 không đổi. 56 trang đổi, không hình đúng nào bị hỏng. 5 sách trong `dev/typical-pdf`: 0 trang đổi.
  - Thêm test `TestGlyphImageLabels`.

## [1.1.43] - 2026-11-27
### Security
- Khóa cứng đuôi tệp đầu ra trong `tools/src/output_paths.py` (`prepare_sanitized_output_path`, `assert_expected_output_extension`): `-OutHtmlPath` (và `-HtmlPath` khi ghi tại chỗ) bắt buộc có đuôi `.html`, `-OutPdfPath` bắt buộc có đuôi `.pdf` (không phân biệt hoa/thường, từ chối tên rỗng phần gốc kiểu `.html`/`.pdf`, dấu chấm cuối hay ký tự lạ trong phần đuôi trước khi làm sạch tên tệp), chặn nguy cơ Indirect Prompt Injection lợi dụng lệnh đóng gói được cấp quyền sẵn để ghi tệp thực thi (`.bat`, `.cmd`, `.ps1`, `.hta`, `.exe`...).
- Chống bom nhân bản trang / hình PDF và bom giải nén mặt nạ `SMask`:
  - `extract_images` (`tools/src/figure_detector/extract.py`) và `render_pages` (`tools/src/image_ops.py`) áp trần cứng mặc định `MAX_PDF_PAGES = 300` trang/tệp PDF ngay khi mở tài liệu (trước mọi vòng quét chữ/tạo thư mục) và `MAX_EXTRACTED_FIGURES = 1000` hình/tệp PDF (tự dọn sạch các ảnh PNG dở dang trước khi báo lỗi dừng hẳn; hỗ trợ `max_pages=0, max_figures=0` cho các script nội bộ `dev/` khi chấm sách dày; cập nhật contract tương ứng trong 2 tệp `SKILL.md` và `README.md`);
  - `_image_ink_rect` (`tools/src/figure_detector/raster.py`) kiểm tra `Width`/`Height` trong từ điển xref của `SMask` khớp kích thước ảnh chính và nằm trong `raster_trim_max_pixels` trước khi gọi `pymupdf.Pixmap(doc, sm_xref)`, ngăn giải mã mặt nạ quá khổ vào RAM.
- Gia cố bộ kiểm tra lệnh LaTeX `\href`, `\url` và `\style` trong `tools/src/html_qa.py`:
  - đọc đối số theo độ sâu ngoặc nhọn cân bằng `{...}`, coi `%` trong đối số là ký tự thường như MathJax (URL mã hóa phần trăm `a%20b` hợp lệ), và bắt buộc có đối số `{...}` ngay sau lệnh;
  - **cấm mọi định nghĩa macro LaTeX** (`\def`, `\edef`, `\gdef`, `\xdef`, `\newcommand`, `\renewcommand`, `\providecommand`, `\DeclareRobustCommand`, `\newenvironment`, `\renewenvironment`, `\let`, `\futurelet`, `\DeclarePairedDelimiter`/`X`/`XPP` của `mathtools`), cùng các lệnh riêng của MathJax `\mmlToken` (gắn thẳng `href`/`style` vào phần tử MathML), `\bbox` (đưa CSS thô vào `style`; đóng khung dùng `\boxed{...}`) và `\require` (nạp thêm gói): bí danh, tham số `#1`, giá trị mặc định `[...]` và ký hiệu phân cách tham số cho phép giấu đích liên kết khỏi bộ kiểm tra; bản dịch từ PDF không cần macro, công thức được viết đầy đủ (đã thêm dòng dặn vào `si_academic_html.md` và `si_layout.md`);
  - coi `U+FEFF` là khoảng trắng như MathJax (`\s` của JavaScript), và quét lại toàn bộ chữ của trang nối liền để bắt lệnh bị tách qua `<wbr>`, comment HTML hay thẻ lạc (`\hr<wbr>ef{...}`);
  - nhắc tên lệnh LaTeX trong câu văn (vd `\url`) phải đặt trong `<code>`.
- Thêm lớp chặn lúc hiển thị cho liên kết trong công thức (`tools/src/mathjax_guard.py`): khi trang có MathJax, `embed_images_and_package` tự chèn ngay trước thẻ MathJax (cả chế độ thường lẫn `-PreserveLayout`) một script cấu hình cố định dùng `renderActions` của MathJax để gỡ mọi `href` không phải `http(s):`/`mailto:`/`#` sau khi công thức được dựng. Lớp này nhìn vào liên kết MathJax thực sự tạo ra nên chặn được mọi cách sinh liên kết (`\href`, `\mmlToken`, thủ thuật macro…) ở cả trang HTML lẫn bản PDF in từ trang. Auto-QA cho phép đúng script này (CSP tự thêm mã băm SHA-256) và khi đóng gói bắt buộc nó đứng trước thẻ MathJax. Không dùng tiện ích `ui/safe` của MathJax vì nó coi `search-ms:`/`ms-settings:` (có dấu gạch ngang) là đường dẫn tương đối nên để lọt, và mặc định cho phép `file:`.

## [1.1.42] - 2026-11-26
### Fixed
- **Hàng số trục hoặc hàng nhãn ngắn ngay sát hình bị coi là đoạn văn nên bị cắt khỏi ảnh:** PyMuPDF gom cả một hàng số chia trên trục ngang ("1.6 1.8 2.0 … 4.0") hoặc hàng nhãn ngắn ("Bi Bi Pb Pb Zn Zn …", "M=1 N=1 K=L …") thành một khối chữ. Từ 12 từ trở lên, khối đó bị tính là đoạn văn, nên chốt "không nuốt đoạn văn" của bước gắn dòng nhãn chặn cả hàng số lẫn tên trục ngay dưới nó (DocLayNet 1001.0805 p5, 1001.2227 p2–p4, 1101.1893 p17–p20). Số trên trục dọc không gặp lỗi này vì mỗi số nằm một dòng riêng, thành một khối 1 từ. Nay khối như vậy không còn là đoạn văn khi đủ cả bốn điều kiện (`_is_label_row`, `DetectorConfig.label_row_*`):
  - cách khung hình tối đa 5 pt;
  - dưới 25 từ;
  - chỉ 1–2 hàng thật;
  - mọi từ là số (kể cả "−0.8", "1e+02", "10⁻⁹", "5×10³", "45%") hoặc dài tối đa 4 ký tự.
  - Các chốt chặn khác giữ nguyên (khoảng cách từng phía, chú thích, rãnh cột, cạnh cột, hình khác, bảng). Các chỗ khác dùng định nghĩa "đoạn văn 12 từ" (tìm rãnh cột, cạnh cột) không đổi.
  - Phân tích 222 hình cắt nặng ngoài holdout của v1.1.41 trước khi sửa: 61 ca không phải lỗi thật (phần hụt không có mực), khoảng 25 ca do khác quy ước chấm; 13 ca thuộc nhóm hàng số bị coi là đoạn văn, luật mới nhắm 10 ca, chừa 3 ca không chắc (hai dòng phương trình, hàng "o₁:t₁,t₇ …" cách 6,4 pt, tên trục dài 14 từ).
  - DocLayNet (cả 4 tập, 14.117 trang): trang lỗi nặng 481 → 473, hình đúng 4.767 → 4.776, hình cắt nặng 307 → 297, cắt nhẹ 112 → 113; ảnh lấn chữ, gộp sai, ô chữ bị lấn, mảnh vụn, F1 không đổi. Đúng 9 trang đổi (10 hình, đều thuộc tập tune), cả 9 đều tốt hơn. 5 sách trong `dev/typical-pdf`: 0 trang đổi.
  - Thêm test `TestTickRowLabels`.

## [1.1.41] - 2026-11-26
### Fixed
- **Gạch đầu dòng bị coi là nhãn hình:** dòng gạch đầu dòng nằm cạnh ảnh bị gắn vào hình như nhãn, khiến khung hình lấn sang danh sách bên cạnh (Surgical Atlas p144: gạch "-" in cỡ 40 pt đứng cạnh ảnh) hoặc lấn xuống đoạn văn bên dưới (p39). Nay dòng mở đầu bằng "–", "•", "▪", hoặc dòng chỉ có một dấu "-", không còn được gắn làm nhãn (`_is_bullet_line`). Dấu "-" đứng đầu dòng có chữ khác theo sau có thể là dấu trừ ("- 0.5") nên vẫn được giữ. Không thêm 1., a), (a) vì không đủ chắc chắn.
- **Chú thích kẹp giữa hai hình xếp chồng về nhầm hình dưới:** quy tắc chọn hình cho chú thích nằm giữa hai hình đã có ngoại lệ khi hình trên thắng sát nút mà còn chú thích khác; nay thêm trường hợp đối xứng: hình dưới thắng sát nút (chênh trong vòng 24 điểm) nhưng có chú thích riêng ở dưới nó, còn hình trên không có chú thích nào khác, thì chú thích thuộc về hình trên (Surgical Atlas p150: Fig. 10.11 về nhầm hình vẽ bên dưới, Fig. 10.13 mồ côi).
- **Một hình lấy chú thích của hình bên cạnh, để chú thích của chính nó mồ côi:** bộ ghép ưu tiên chú thích bên dưới hơn chú thích bên cạnh, nên một hình có thể lấy chú thích nằm dưới nó nhưng thực ra thuộc hình bên cạnh (Surgical Atlas p213). Bước cuối mới `_maximize_captions` cho phép đổi chú thích, không đổi khung, khi thỏa đủ 4 điều kiện: trang còn đúng một hình chưa có chú thích và đúng một chú thích mồ côi; đúng một hình đã có chú thích nhận được chú thích mồ côi theo luật ghép thường; hình chưa có chú thích nhận được chú thích của hình đó theo cùng luật; và chú thích được nhường nằm gần hình nhận hơn gần hình đang giữ nó.
  - DocLayNet (cả 4 tập, 14.117 trang): trang lỗi nặng 482 → 481, hình cắt nặng 308 → 307, mảnh vụn 514 → 511, F1 0,8946 → 0,8947; các chỉ số khác không đổi. 27 trang đổi: 20 trang chỉ được gắn thêm chú thích, 2 trang hình bị chia đôi nay gộp đúng (1001.3232 p4, 1002.0819 p50), 1 trang gắn đúng chú thích FIG. 4 nên gộp hai ô (a)(b) thành một hình (1001.1614 p4, DocLayNet chấm là hai hình), 3 trang lệch dưới 4 pt, 1 trang xấu đi (1002.4666 p39: dấu gạch trên đầu chữ của nhãn trục "d̄/ū" là một dấu "-" đứng riêng, bị coi là gạch đầu dòng nên nhãn trục bị cắt; chưa sửa).
  - Surgical Atlas: 4 trang đổi, đều tốt hơn (p39, p144 khung gọn; p150, p213 đúng chú thích); chú thích mồ côi 10 → 8, hình chưa có chú thích 16 → 14. 4 sách còn lại trong `dev/typical-pdf`: 0 trang đổi.
  - Thêm test `TestBulletLinesAreNotLabels`, `TestSandwichedCaptionMirror`, `TestMaximizeCaptions`.

## [1.1.40] - 2026-11-26
### Fixed
- **Nhãn ngắn nằm giữa hình và chú thích chặn mất chú thích:** trước đây mọi khối chữ từ 4 từ trở lên nằm giữa khung hình và chú thích bên dưới (hoặc bên trên) đều chặn việc ghép, nên hình có nhãn kiểu "Desinsertion of the Anconeus muscle" ngay dưới ảnh không nhận được chú thích. Hình mồ côi sau đó còn mượn chú thích của hình bên cạnh rồi bị gộp vào (Surgical Atlas p345). Nay khối chữ thường chen giữa chỉ chặn khi trông giống văn bản: **hơn 8 từ hoặc hơn 3 hàng** (`DetectorConfig.caption_blocker_max_label_words`, `caption_blocker_max_label_rows`). Tiêu đề bảng vẫn luôn chặn dù ngắn ("TABLE VI / QUEUE RANKING ...", DocLayNet 1504.02490 p8); nhãn trục ngắn và khối dưới 4 từ vẫn được bỏ qua như cũ.
  - Số hàng là **hàng thật trên trang** (`TextBlock.rows`, `_count_visual_rows`): các dòng PDF chồng nhau theo chiều dọc ≥ 40% tính là một hàng. PyMuPDF tách `−t [GeV²]` thành bốn dòng (chỉ số trên, dấu ngoặc) nhưng đó vẫn là một hàng. Cách thử đầu tiên lấy chiều cao chia cho cỡ chữ chú thích đã đếm nhầm khối nhãn trục cao thành nhiều hàng (DocLayNet 1001.1952 p11).
  - DocLayNet (cả 4 tập, 14.117 trang): trang lỗi nặng 491 → 482, hình đúng 4.759 → 4.767, hình cắt nặng 314 → 308, bỏ sót 75 → 73, ảnh lấn chữ 157 → 154, gộp sai 5 → 4, ô chữ bị lấn 1.436 → 1.409, mảnh vụn 542 → 514, F1 0,8908 → 0,8946. Đã xem bằng mắt các trang đổi ngoài holdout: gần như tất cả tốt hơn hoặc như cũ, 1 trang xấu đi (1002.2169 p13: chú thích FIG. 7 bám vào mảnh dưới cùng nên khung chỉ còn phần dưới hình).
  - Surgical Atlas (đo trên bản mô phỏng): p345 tách đúng hai hình, mỗi hình đúng chú thích (chú thích mồ côi 11 → 10); p361 khung hình gọn hơn. Book of Proofs p222: khung giữ nguyên nhưng một sơ đồ dạng bảng nay nhận chú thích nên được xếp là hình. 3 sách còn lại trong `dev/typical-pdf`: 0 trang đổi.
  - Thêm test `TestLabelBetweenFigureAndCaption`; `TestForeignCaptionBlocksMerge` nay dùng dòng chen giữa dài hơn 8 từ để vẫn tái hiện tình huống gộp.

## [1.1.39] - 2026-11-26
### Fixed
- **Hình và chú thích của nó ở hai chỗ, cả hai đều "mồ côi" vì chú thích nằm hơi xa hoặc có hàng nhãn chen giữa:** ví dụ chú thích đặt bên cạnh, ngang đáy hình nhưng cách 110 pt (Surgical Atlas p109), hoặc hàng nhãn nằm giữa hình và chú thích (p157, p376). Nay sau mọi bước khác, nếu trên trang còn **đúng một** hình chưa có chú thích và **đúng một** chú thích hình chưa có hình, hai thứ được ghép với nhau (`_pair_last_orphan_caption`). Bước này chỉ gắn chú thích, không đổi khung. Ba chốt chặn để tránh ghép sai:
  - Khoảng cách tối đa 150 pt (`DetectorConfig.orphan_pair_max_gap`).
  - Không ghép nếu chú thích mồ côi nằm gần một hình đã có chú thích hơn (chênh trong vòng 10 pt) so với chính chú thích của hình đó (`orphan_pair_swap_margin`): dấu hiệu một cặp trước đó đã ghép nhầm (Surgical Atlas p150, p213).
  - Không ghép "chú thích" dài quá 10 dòng (`orphan_pair_max_caption_lines`): đó thường là đoạn văn mở đầu bằng "Figures 5 (a), (b)..." bị nhận nhầm là chú thích (DocLayNet 1001.1179 p5).
  - DocLayNet (cả 4 tập, 14.117 trang): 0 trang đổi khung; 162 trang có hình được gắn thêm chú thích (37 hình trong số đó chuyển từ "ô bảng" sang "hình"). Đối chiếu nhãn chuẩn: 159 cặp khớp hình và chú thích, 2 cặp đúng chú thích nhưng khung vốn bị vẽ quá to từ trước (1001.3618 p18, p21), 1 cặp thuộc tập holdout không xem. Chốt 10 dòng bỏ mất 3 cặp đúng có chú thích dài 11, 12, 18 dòng (chấp nhận để ưu tiên chống ghép sai).
  - Surgical Atlas: chú thích mồ côi 21 → 11, cả 10 cặp mới đều đúng (p27, 68, 109, 155, 157, 192, 257, 291, 373, 376). p150, p213 được chặn đúng; p335 bị chặn bởi chốt 10 pt dù là cặp đúng. 4 sách còn lại trong `dev/typical-pdf`: 0 trang đổi.
  - Thêm test `TestOrphanCaptionPair`; `TestForeignCaptionBlocksMerge` nay đòi hình trái nhận đúng Fig. 10.25.

## [1.1.38] - 2026-11-26
### Fixed
- **Khung hình vector lấn sang chữ bên cạnh vì "dải ruy băng":** phần mềm vẽ đồ thị thường ghi nguyên một đường cong hoặc đường khớp số liệu rồi đặt vùng nhìn thấy (clip) bằng khung đồ thị, nên phần nét ngoài khung bị che. `get_drawings()` lại trả khung hình học của cả nét, nên khung hình bị kéo sang chữ dù chỗ đó không có mực (DocLayNet 1001.1751 p1: đường cong dôi 68 pt sang trái, đường khớp dôi 46 pt lên trên). Nay khung mỗi nét được cắt theo vùng nhìn thấy (ngăn xếp clip của `get_drawings(extended=True)`), nét nằm hoàn toàn ngoài vùng nhìn thấy bị bỏ (`_clipped_drawings`). Bộ dò bảng vẫn dùng khung gốc (`unclipped_rect`), vì nền trắng bị cắt khít vào hình sẽ thành khung bảng giả và hình bị loại nhầm là bảng (1001.0583 p6).
  - Đo trước khi sửa: 568 / 14.090 trang DocLayNet (245 / 983 tài liệu) có dải ruy băng; 196 khung trên 181 trang bị kéo phình (trung vị 17 pt).
  - DocLayNet (cả 4 tập, 14.117 trang): trang lỗi nặng 541 → 491, ảnh lấn chữ 209 → 157, ô chữ bị lấn 2.241 → 1.436, hình cắt nặng 322 → 314, hình bỏ sót 89 → 75, gộp sai 9 → 5, IoU trung bình 0,937 → 0,942, F1 0,8916 → 0,8908 (mảnh vụn 498 → 542: hình nhiều ô trước đây được gộp nhờ ruy băng chồng lên nhau, nay tách thành từng ô, vẫn đủ ảnh). 56 trang hết lỗi nặng, 13 trang có lỗi mới, chủ yếu nhãn nằm ngoài khung đồ thị không được gắn (trước đây ruy băng tình cờ phủ lên nhãn).
  - Chấm mù AB10 (49 hình, tập tune): mới tốt hơn 10, cũ tốt hơn 2, như nhau 34, cả hai tệ 3 (p = 0,039).
  - Surgical Atlas: 2 trang đổi. p330 lệch < 1 pt. p361 xấu đi: dải trắng của ô chương in tràn qua mép trái trang bị cắt về x = 0 rồi bị gom vào hình bên cạnh, khung lấn ra mép trang và dòng chú thích Fig. 24.5 (chưa sửa).
  - Book of Proofs: p35 khung gọn hơn, vẫn đủ hình; p307 lẫn lộn (hàng ô hình nhỏ bị chia sai ở cả bản cũ lẫn mới). 3 sách còn lại trong `dev/typical-pdf`: 0 trang đổi.
  - Đã thử và bỏ: không cắt theo cạnh vùng nhìn thấy trùng mép trang. Cách đó sửa được Atlas p361 nhưng làm hỏng 2 trang DocLayNet có đồ thị in tràn mép trang thật (1211.7332 p26 mất một đồ thị, p27 hai đồ thị bị cắt nửa).
  - Thêm test `TestClippedDrawings`.

## [1.1.37] - 2026-11-26
### Fixed
- **Hai hình cạnh nhau bị gộp thành một ảnh dù giữa chúng có chú thích của một trong hai hình:** ở Surgical Atlas p157, hàng nhãn chen giữa khiến hình trái không nhận được chú thích Fig. 10.25 của nó. Bước lan chú thích sang ô bên cạnh vì thế gán cho nó chú thích Fig. 10.26 của hình phải, rồi bước gộp ghép hai hình làm một, chú thích 10.25 nằm lọt trong ảnh. Nay một chú thích hình mà không khung nào sở hữu, nằm trong khoảng trống giữa hai khung (vùng hợp trùm ≥ 30% chú thích, mỗi khung chạm < 10%), sẽ chặn cả việc lan chú thích lẫn việc gộp (`_spans_foreign_caption`, `DetectorConfig.merge_foreign_caption_frac`).
  - DocLayNet: 0 trang đổi trên cả 4 tập (14.117 trang).
  - Surgical Atlas: 2 trang đổi, khung ảnh đều đúng. p157 tách đúng hai hình; hình 10.26 đúng chú thích, hình 10.25 chưa có chú thích (nhãn chen giữa). p213 tách hình vẽ 14.7 khỏi ảnh 14.8; hình 14.8 đúng chú thích, hình 14.7 chưa có chú thích, còn hình 14.6 vẫn mang nhầm chú thích 14.7 như trước.
  - 4 sách còn lại trong `dev/typical-pdf`: 0 trang đổi.
  - Đã thử và bỏ: cho phép khung chạm tới < 50% chú thích. Mức đó làm hỏng 2 trang DocLayNet: một mảnh vector lấn vào chú thích Hình 1 làm Hình 2 bị tách làm đôi (1001.1751 p1), và khung theo cột bị cắt dọc (1001.1076 p4).
  - Chưa sửa: Surgical Atlas p345 (bước cứu mảnh vector nhỏ bắc cầu giữa hai hình) và p248 (chú thích đặt bên cạnh, cách xa > 35 pt).
  - Thêm test `TestForeignCaptionBlocksMerge`.

## [1.1.36] - 2026-11-26
### Fixed
- **Ô số trang ở góc trên bị tách thành ảnh và lấy mất chú thích của hình thật:** ô màu chứa số trang và số chương (khối vector in tràn mép giấy) vốn bị bỏ vì quá thấp và không có chú thích. Nhưng khi một chú thích đặt bên cạnh hình nằm ngay dưới ô này (cách ~24 pt), chú thích được ghép với ô như chú thích "bên dưới". Ô được giữ thành một ảnh rác, còn hình thật mất chú thích (Surgical Atlas p213, p376). Nay trước bước gắn chú thích, mọi khung tràn ra mép trên hoặc mép dưới trang và nằm gọn trong dải 10% sát mép đó bị bỏ (`DetectorConfig.edge_tab_band_frac`).
  - DocLayNet: 0 trang đổi trên cả 4 tập (14.117 trang).
  - Surgical Atlas: 2 trang đổi, hết ảnh rác. Hai chú thích được trả lại vẫn chưa gắn được vào hình thật: ở p376 vì hàng nhãn chen giữa hình và chú thích, ở p213 vì hình bị gộp (hai lỗi riêng).
  - 4 sách còn lại trong `dev/typical-pdf`: 0 trang đổi.
  - Thêm test `TestPageEdgeTab`.

## [1.1.35] - 2026-11-26
### Fixed
- **Chú thích một–hai dòng nằm cạnh hình không được nhận, làm hình lớn bị gộp với hình bên cạnh:** chú thích nằm ngang (`side`) phải chồng với hình theo chiều dọc ≥ 10 pt, mà chú thích một dòng chỉ cao ~9 pt nên không bao giờ đạt. Hình lớn mồ côi chú thích bị bước gộp ghép vào hình kế bên, khung trùm cả chữ của bài (sách Surgical Atlas p250, p329, p280). Nay ngưỡng là `min(10 pt, 0,35 × chiều cao chú thích)` (`DetectorConfig.caption_side_min_v_overlap`, `caption_side_v_overlap_frac`); chú thích từ 3 dòng trở lên giữ ngưỡng 10 pt như cũ.
  - DocLayNet: 0 trang đổi trên cả 4 tập (14.117 trang).
  - Surgical Atlas: 6 trang đổi, đều tốt hơn (4 trang tách đúng hình và hết trùm chữ: p211, p250, p280, p329; 2 trang thêm liên kết chú thích: p40, p222); chú thích mồ côi 26 → 20.
  - Đã thử và bỏ: nới khe ngang tới 120 pt khi dải giữa hình và chú thích không có chữ — thêm 2 liên kết chú thích ở Surgical Atlas nhưng làm hỏng 2 trang DocLayNet (bắc qua khe cột của bài báo hai cột, tách đôi hình nhiều panel); khe ngang giữ 35 pt.
  - Thêm test `TestShortSideCaptions`.

## [1.1.34] - 2026-11-25
### Changed
- **Chế độ giữ thiết kế không còn chép font của bản gốc:** khi PDF gốc dùng font có chân (serif), agent từng khai báo `Georgia`/serif cho thân bài trong `work\draft.html`, làm một phần bản dịch không dùng Inter. Mục 2.1 của `si_layout.md` nay ghi rõ mọi văn bản (thân bài, tiêu đề, bảng, chú thích, callout) đều dùng `--font-sans` (Inter), không khai báo `font-family` nào khác ngoài `--font-sans` và `--font-mono`; muốn gợi lại bản gốc thì chỉ dùng cỡ chữ, độ đậm, nghiêng hoặc màu.

## [1.1.33] - 2026-11-25
### Fixed
- **Nhãn phía trên hình nằm sát đầu trang bị bỏ:** bước gắn nhãn theo dòng (`_label_lines`) loại mọi dòng trong 10% đầu trang vì sợ lấy nhầm tiêu đề chạy, nên hình đặt cao trên trang mất hàng nhãn phía trên (Surgical Atlas p34 "Type I/II/III", p370 "Extensor hallucis"; số trên cùng của trục, chữ (a)/(b), tiêu đề hình trong bài báo). Nay khi tài liệu đã nhận ra tiêu đề chạy ở nửa trên trang, dải loại trừ chỉ tính tới hết tiêu đề chạy thấp nhất; trang không có tiêu đề chạy (trang mở chương, PDF một trang) giữ dải 10% như cũ.
  - DocLayNet (từng trang riêng, không có tiêu đề chạy): không đổi trang nào.
  - 182 bài arXiv đầy đủ của tập tune (`dev/arxiv-b1`, `dev/arxiv-b2`, chỉ để trên máy), 2.850 trang khớp với DocLayNet: 24 trang đổi, theo điểm 3 trang tốt hơn, 0 trang kém hơn (hình đúng 1.024 → 1.027, trang lỗi nặng 132 → 129); xem ảnh: 23 trang tốt hơn, 1 trang như cũ, không trang nào lấy nhầm tiêu đề chạy.
  - 5 cuốn sách tiêu biểu: Surgical Atlas 12 trang đổi, đều tốt hơn; Principles Economics p30 lấy thêm dòng "Why Study Economics?" ngay trên ảnh (khó phân định).
  - Chấm mù AB9 (39 lượt, sách và bài arXiv đầy đủ, chung với mục dưới): mới tốt hơn 21, cũ tốt hơn 1 (Economics p30: tiêu đề mục bị kéo vào hình), như nhau 14, cả hai đều tệ 3 (lỗi có từ trước: gộp hai hình, cắt nhãn trục tung); kiểm định dấu p = 0,00001.
  - Thêm test `TestTopBandLabels`.
- **Cắt lề trắng của ảnh lớn làm đổi ảnh trong bộ nhớ đệm:** `_image_ink_rect` thu nhỏ ngay bản ảnh mà PyMuPDF giữ chung cho cả tài liệu (ảnh lớn hơn 1600 điểm ảnh). Chạy lại bộ tách hình trên một trang đã mở thì trang không còn nhận ra ảnh (dấu vân tay khác), nên bỏ qua bước cắt lề trắng và khung phình ra. Nay thu nhỏ trên bản sao. Công cụ thật xử lý mỗi trang một lần nên kết quả không đổi (5 cuốn sách và DocLayNet: 0 trang đổi); lỗi chỉ làm sai các lần đo chạy lại trên cùng trang.
  - Thêm test `TestRasterTrimLeavesImageCache`.

### Changed
- **`dev/ab_judge.py`:** mỗi lượt chấm mù có thêm mục "Xem cả trang" thu gọn, với một khung cam bao vùng hình của cả hai bản (giống nhau cho hai bên, không lộ bên nào là bản mới); lượt nào hai bên cho ra ảnh giống hệt nhau thì tự bỏ. Hàm `make_card` dùng lại được cho các vòng chấm trên sách và bài báo đầy đủ.

## [1.1.32] - 2026-11-25
### Fixed
- **Chữ của cột bên cạnh lẹm vào hình:** quy tắc khe cột (v1.1.26, v1.1.29) tìm khe từ khoảng trống trên cả trang, nên một hình rộng ở chỗ khác trên trang lấp mất khe; bước gắn nhãn theo khối (`_expand_plot_axis_labels`) cũng không kiểm tra khe. Hình ở cột trái khi đó lấy tiêu đề mục ngắn, dấu gạch đầu dòng hay phần đầu đoạn văn của cột phải (sách Surgical Atlas p42, p110). Nay tìm thêm **mép cột dóng hàng** (`_column_edges`): x nơi ít nhất 3 đoạn văn (≥ 12 từ, không chạm khung hình nào) cùng bắt đầu hoặc cùng kết thúc, lệch ≤ 1,5 pt. Cả ba bước gắn nhãn (theo khối, theo dòng, theo nét kẻ) không lấy nhãn vượt qua mép đó khi khung hình nằm hẳn ở phía bên kia và chồng theo chiều dọc với các đoạn văn của cột. Đoạn văn chạm khung hình không được tính, để chữ trong infographic hay thang màu không tạo mép giả.
  - DocLayNet: 6 trang đổi (tune 5, holdout 1), 0 trang kém hơn; ảnh dính chữ 213 → 209, trang lỗi nặng 545 → 541; hình đúng và bỏ sót không đổi. Đã xem ảnh cả 5 trang tune, đều tốt hơn (khung không còn trùm chữ cột bên cạnh). Không chấm mù vì ít trang đổi.
  - 5 cuốn sách tiêu biểu: chỉ Surgical Atlas p42 và p110 đổi, đều tốt hơn.
  - Thêm test `TestColumnEdge`.

## [1.1.31] - 2026-11-25
### Changed
- CI (`ci.yml`) nay cũng chạy khi chỉ đổi `.claude/**`, `CLAUDE.md` hoặc `dev/**` (các tệp mà `test_skill_contracts.py`, `test_eval_doclaynet.py`, `test_ab_judge.py` kiểm tra trực tiếp) và có thêm bước `ruff check tools/src tests` (ghim `ruff==0.15.7`).
- Dọn `dev/`: thêm dòng trống cuối cho 10 tệp theo `.editorconfig`, sửa 22 cảnh báo `ruff` (nhiều câu lệnh một dòng, import, `lambda`, biến mơ hồ); bước ruff của CI nay quét cả `dev`. Bộ sinh `dev/header-pdf` cho ảnh trang giống hệt trước khi dọn.

## [1.1.30] - 2026-11-25
### Fixed
- **Nhãn nối với hình bằng một nét kẻ bị bỏ ra ngoài ảnh:** nhãn trong sách giải phẫu/hướng dẫn thường được nối vào hình bằng đường dẫn nhãn (leader line), và có thể nằm xa hình hơn khoảng cách gắn nhãn thông thường, vắt qua khe cột hoặc nằm ở dải đầu trang; tên trục, số mốc và tên ô của đồ thị cũng hay nằm ở đầu một trục hay đường mốc. Bước mới `_attach_stroke_labels` (sau bước gắn nhãn theo dòng): một nét thẳng mảnh (≤ 1 pt, dài 5 pt đến 40% bề rộng trang) có một đầu nằm trong khung hình và đầu kia chạm (≤ 6 pt) một dòng chữ ngoài khung thì lấy trọn khối chữ của dòng đó (nhãn 2–3 dòng). Điều kiện: khối ≤ 10 từ, không dòng nào > 8 từ, không phải chú thích, tiêu đề mục hay tiêu đề chạy, không nằm trong hình khác; khung nới ra không chạm chú thích, hình khác hay đoạn văn và nới tối đa 100 pt mỗi phía. Gạch phân số của công thức (có chữ ngay trên và ngay dưới phần giữa nét ngang) không được coi là nét nối.
  - DocLayNet: 258 trang đổi (tune 176, holdout 52, val 14, test 16); 41 trang tốt hơn theo điểm, 0 trang kém hơn; hình đúng 4.698 → 4.735, trang lỗi nặng 576 → 545; bỏ sót (89) và ảnh dính chữ (213) không đổi.
  - Chấm mù AB8 (60 hình tune: đủ 27 trang tốt hơn theo điểm và 33 trang cùng điểm chọn ngẫu nhiên): bản mới tốt hơn 31, bản cũ 1 (khung cao thêm ~4 pt sát mép trang), như nhau 27, cả hai tệ 1 (khung ảnh rộng hơn phần nhìn thấy, có từ trước).
  - 4 cuốn sách tiêu biểu: Surgical Atlas 14 trang tốt hơn; Book of Proofs có 5 hình đổi nhỏ (lấy thêm tên trục hoặc số bài), không hình nào hỏng.
  - Thêm test `TestStrokeLabels`.

## [1.1.29] - 2026-11-25
### Fixed
- **Hình nằm ở cột chỉ có hình kéo chữ của cột bên cạnh vào ảnh:** khe giữa hai cột (v1.1.26) trước đây chỉ tìm từ đoạn văn, nên cần đoạn văn ở cả hai bên. Khi một cột chỉ chứa hình và chú thích (sách Surgical Atlas p361), không tìm ra khe và bước gắn nhãn kéo một dòng của cột chữ bên cạnh vào hình. Nay khung hình và chú thích hình/bảng cũng được tính là nội dung cột: mỗi bên khe cần nội dung chiếm ≥ 15% chiều cao trang, và ít nhất một bên có đoạn văn chiếm ≥ 15%.
  - DocLayNet: chỉ 2 trang tune đổi, cả hai tốt hơn (bỏ dính số phương trình và chữ của cột bên cạnh); holdout/val/test không đổi; ảnh dính chữ 215 → 213, trang lỗi nặng 578 → 576 (cả 4 tập); hình đúng, cắt nặng và bỏ sót không đổi. Không chấm mù vì chỉ 2 trang đổi; đã xem ảnh cả 2 trang.
  - 4 cuốn sách tiêu biểu: chỉ Surgical Atlas p361 đổi, tốt hơn.
  - Thêm test `test_gutter_found_beside_a_column_of_figures_only`.

## [1.1.28] - 2026-11-25
### Changed
- Cập nhật bộ chuyển đổi Antigravity (`.agents/adapters/antigravity.md`) và dấu hiệu nhận diện môi trường trong `AGENTS.md` cùng 2 `SKILL.md` cho khớp Antigravity 2.0 thực tế (vẫn tương thích bản cũ):
  - Nhận diện qua `App Data Directory` / `Artifact Directory Path` trong `<user_information>` (giữ `appDataDir` cho bản cũ) và dùng thẳng `<Artifact Directory Path>` cho `-TranscriptPath`;
  - Đặt `read_file` / `write_file` / `edit_file` làm bộ công cụ chính (giữ `view_file` / `write_to_file` / `replace_file_content` cho bản IDE cũ);
  - Ghi rõ bắt buộc đường dẫn tuyệt đối với `read_file`/`write_file`/`edit_file`, bỏ chú thích lỗi thời về lần mở đầu tiên 800 dòng, bổ sung `ByteOffset` và dùng `write_file` với `Append: true` cho thao tác ghi nối dần;
  - Cập nhật kiểm thử hợp đồng trong `tests/test_skill_contracts.py`.

## [1.1.27] - 2026-11-25
### Fixed
- **Biểu đồ đường bị coi là bảng và mất khỏi bản dịch:** bộ đếm đường cong (`_count_non_grid_detail`) chỉ đếm đoạn chéo dài hơn 2 pt theo cả hai chiều, trong khi phần mềm vẽ đồ thị thường vẽ một đường cong mượt bằng hàng trăm đoạn li ti ngắn hơn thế. Biểu đồ khi đó chỉ còn khung, đường lưới và số chia, nên luật nhận bảng (PyMuPDF `find_tables`) loại cả hình nếu chú thích "FIG." không nối được. Nay một nét vẽ có từ 6 đoạn chéo li ti trở lên (> 0,25 pt mỗi chiều) được tính là đường dữ liệu.
  - DocLayNet: tune 20 trang đổi, holdout 1, val/test không đổi; hình đúng tune 3.183 → 3.199; bỏ sót tune 78 → 67, holdout 20 → 19; trang lỗi nặng tune 423 → 408 (cả 4 tập 593 → 578). Holdout có 1 trang vừa bớt bỏ sót vừa thêm 1 hình cắt nặng và 1 ảnh dính chữ. 11/12 biểu đồ bị luật bảng loại nhầm trên tune được tách lại; còn lại là biểu đồ cột (không có đường chéo).
  - Chấm mù AB7 (14 hình tune, mỗi tài liệu một hình): bản mới tốt hơn 14, bản cũ 0, như nhau 0.
  - Thêm test `TestFinePolylinePlot`.

## [1.1.26] - 2026-11-24
### Fixed
- **Hình ở một cột kéo chữ của cột bên cạnh vào ảnh** (dòng phương trình, đoạn văn ngắn của cột kia): bước gắn nhãn theo dòng (`_attach_adjacent_label_lines`) nay biết khe giữa hai cột chữ. Khe được tìm từ vị trí các đoạn văn (khối chữ ≥ 12 từ) chiếu xuống trục ngang: khoảng trống ≥ 6 pt nằm ở phần giữa trang (15–85% bề rộng), mỗi bên có đoạn văn chiếm ≥ 15% chiều cao trang. Hình không vượt qua đường giữa khe thì không nhận dòng chữ có tâm ở bên kia khe; hình rộng vắt qua đường giữa và trang không có khe (một cột, hoặc có đoạn văn chạy ngang cả trang) giữ cách cũ.
  - DocLayNet: tune 6 trang đổi, holdout 3 trang đổi, val/test không đổi; ảnh dính chữ tune 163 → 159, holdout 20 → 18; trang lỗi nặng tune 426 → 423, holdout 114 → 112; số hình đúng và bỏ sót không đổi. Xem ảnh cả 6 trang tune: đều tốt hơn, trong đó có `1001.1552.pdf` p11, ca duy nhất bản cũ thắng khi chấm mù luật cứu mảnh nhỏ (v1.1.24).
  - 32 bài báo đầy đủ (có nhận diện tiêu đề chạy): 4 trang đổi, đều tốt hơn; 6 cuốn sách tiêu biểu và `dev/header-pdf`: không đổi.

### Added
- `dev/quality_history.md`: lịch sử chất lượng tách hình theo từng bản phát hành (v1.1.13 → v1.1.25), chấm lại bằng cùng một bộ chấm trên 14.117 trang DocLayNet, kèm F1 theo quy ước DocLayNet (IoU ≥ 0,5) để tham khảo.

## [1.1.25] - 2026-11-24
### Added
- Thực thi giới hạn thời gian **30 giây/trang** cho bộ tách hình (`DetectorConfig.max_page_seconds = 30.0`, `PageContext.budget_exceeded()`): chốt kiểm tra hợp tác bằng đồng hồ thực đặt tại các bước phân tích nặng từ Pha 1 đến Pha 6 (cắt viền trắng ảnh raster, lọc/gom cụm/đánh giá vector, `find_tables`, cứu chú thích mồ côi, Pha 3b cứu mảnh vector nhỏ, nới nhãn trục và tra bảng metadata). Khi vượt 30 s, công cụ bỏ các bước nặng còn lại (cắt viền trắng, gom cụm nếu chưa gom, `find_tables`, cứu chú thích mồ côi, Pha 3b) nhưng vẫn chấm các cụm vector đã gom (tối đa 40 cụm lớn nhất, `DetectorConfig.budget_late_clusters`), vẫn chạy các bước rẻ (nới nhãn trục, gộp lần hai, gắn nhãn theo dòng, khử tiêu đề chạy) và in cảnh báo ra `stderr`; các trang chạy dưới ngưỡng 30 s giữ nguyên 100% luồng xử lý và kết quả. Giới hạn là "mềm": chỉ kiểm tra giữa các bước, nên một lệnh PyMuPDF lớn đang chạy (đọc nét vẽ, gom cụm) có thể kéo trang quá 30 s vài giây. Bổ sung các ca kiểm thử dùng đồng hồ giả trong `tests/test_detector_fixes.py`.

### Fixed
- Khi hết giờ ngay sau bước gom cụm nét vẽ (bước tốn thời gian nhất trên trang dày nét vẽ), bản đầu của giới hạn 30 s bỏ luôn mọi cụm đã gom mà chưa chấm, làm mất hình: `1002.2972.pdf` p9 mất hình duy nhất, `1001.1463.pdf` p13 còn một mảnh nhỏ thay vì 2 hình. Nay các cụm này vẫn được chấm, và mô phỏng hết giờ cho kết quả trùng với lần chạy không giới hạn.
- `dev/eval_doclaynet.py` chạy bộ tách hình **không** giới hạn thời gian: khi nhiều worker chạy song song, cả thời gian thực lẫn thời gian CPU đều phình ra, nên giới hạn cắt nhầm những trang chạy riêng chỉ mất 11–23 s và trộn tải máy vào số đo chất lượng. Báo cáo thay `pages_timed_out` bằng `pages_over_budget` (số trang có thời gian thực vượt 30 s trong lần đo; cần đo lại đơn luồng trước khi kết luận).
- `find_tables()` nhận bản sao cả `items` (không chỉ `rect`) của nét vẽ: PyMuPDF chèn thêm đoạn khép kín vào `items` của đường gấp khúc có `closePath`, mỗi lần tìm bảng lại chèn thêm, trong khi nhiều luật đếm số `items`. Với PyMuPDF 1.28.2 chưa gặp trường hợp này trên DocLayNet, nên đây là sửa phòng ngừa.

### Changed
- Tối ưu các điểm nghẽn lớn nhất của bộ tách hình mà không đánh đổi độ chính xác trên trang thường:
  - Bỏ cờ `TEXT_PRESERVE_IMAGES` khi đọc `page.get_text("dict")` trong `analyze_page` (tránh giải mã hàng nghìn ảnh nhúng rồi bỏ đi — trang chậm nhất `1001.2338.pdf` p20 giảm từ 49 s xuống 0,12 s ở Pha 1);
  - Chỉ yêu cầu `xrefs=True` trong `get_image_info` khi trang thực sự có ảnh XObject (`page.get_images(full=False)` khác rỗng);
  - Đánh chỉ mục `word_rects` theo dải tọa độ `y` 16 pt trong `_filter_drawings` thay cho quét $O(\text{drawings} \times \text{words})$;
  - Tái sử dụng `ctx.drawings` (nhân bản `rect` an toàn) khi gọi `find_tables()` để không trích lại nét vẽ lần 2.
  - Kết quả trên toàn bộ 14.117 trang DocLayNet (so với v1.1.24): thời gian trung bình giảm `0,514 s → 0,422 s/trang`, `p99` giảm `6,46 s → 5,25 s`, trang chậm nhất đo đơn luồng giảm xuống `26,15 s` (`0` trang vượt 30 s); 14.110/14.117 trang trùng khớp tuyệt đối từng hộp, 7 trang thay đổi do bỏ `TEXT_PRESERVE_IMAGES` đều cải thiện (`pages_with_severe_error: 601 → 598`, `figures_ok: 4.679 → 4.682`, `0` tụt chất lượng); `dev/header-pdf` (50 trang), 32 bài báo `dev/arxiv-b1` (461 trang) và 6/6 golden snapshot giữ nguyên 100%.

## [1.1.24] - 2026-11-24
### Fixed
- Hình không còn bị cắt mất phần hay bỏ sót khi được vẽ bằng nhiều mảnh nhỏ rời nhau (lưới ô vuông, sơ đồ chấm, ký hiệu chú giải, nhãn trục vẽ bằng nét). Bộ dò chỉ gom các nét cách nhau tối đa 5 pt, nên những hình như vậy vỡ thành nhiều cụm, mỗi cụm nhỏ hơn 42 pt và bị loại vì "quá nhỏ". Nay, sau các bước dò hình sẵn có, những mảnh bị loại mà chưa nằm trong hình nào được gom lại với nhau và với các hình đã tìm thấy khi cách nhau tối đa 20 pt. Mỗi khối gom được phải qua lại toàn bộ luật lọc như một cụm bình thường. Ba chốt chặn đi kèm:
  - mảnh nằm đè lên câu văn hay chú thích (gạch phân số, dấu căn trong công thức) không được gom;
  - nhóm mảnh nối liền hai hình có sẵn thì bỏ qua, để các bước gộp sẵn có quyết định;
  - khối chỉ gồm mảnh vụn phải có chú thích "Figure" riêng, và không khối nào được nuốt chú thích nằm giữa hai hình. Chốt này thêm vào sau khi thấy catalog kỹ thuật vẽ tiêu đề, mục bằng nét bị gom cả trang thành một hình.

  Kết quả:
  - DocLayNet tune: 96 hình cắt hụt hoặc bỏ sót nay lấy đủ (cắt hụt 444 → 354, bỏ sót 84 → 78).
  - DocLayNet holdout cũng tốt lên: cắt hụt 148 → 115, bỏ sót 26 → 21.
  - Không có hình giả mới, tốc độ không đổi.
  - Chấm mù 50 trang (bản chưa có hai chốt sau): code mới tốt hơn 36, ngang 13, code cũ tốt hơn 1.
  - Kiểm tra trên 6 cuốn sách thật (280 trang): 3 trang đổi, 1 tốt hơn, 1 ngang, 1 xấu hơn nhẹ (hình kéo theo một dòng tiêu đề phụ vẽ bằng nét).
  - Còn vài trang hình kéo theo số trang ở đầu trang. Trên tài liệu nhiều trang, bộ lọc tiêu đề chạy (bản 1.1.23) gỡ được số trang này; đã kiểm trên bài gốc từ arXiv.
  - Bộ đề `dev/header-pdf`: vẫn 0 ảnh dính tiêu đề/số trang, hình cắt hụt giảm từ 7 xuống 4.

### Added
- Đưa bộ đề tự sinh `dev/header-pdf` (10 PDF × 5 trang, đáp án, bộ sinh và công cụ chấm) vào repo làm tài liệu tham khảo cho dev, kèm README.

## [1.1.23] - 2026-11-23
### Fixed
- Ảnh tách ra không còn dính tiêu đề chạy (tên tạp chí, tên chương) và số trang in sát phía trên hình. Trước khi dò hình, công cụ quét cả tài liệu, tìm dòng trên cùng/dưới cùng lặp lại ở cùng độ cao trên ít nhất 2 trang khác gần đó (số trang phải thay đổi như bộ đếm, nên số trên trục biểu đồ không bị nhầm). Các dòng này không bao giờ được gom vào hình, và mép hình chạm vào chúng được kéo lùi lại. Trên bộ đề 10 tệp × 5 trang (`dev/header-pdf`), số ảnh dính tiêu đề/số trang giảm từ 18/42 xuống 0, không thêm hình cắt hụt hay bỏ sót. Trên tài liệu thật: 56 trang lỗi dính tiêu đề của DocLayNet, chạy lại trong bản đầy đủ của 30 bài báo arXiv, code cũ dính cả 56, code mới sạch cả 56 mà không mất phần nào của hình (kiểm bằng máy, chấm mù và xem tận mắt 93 ảnh); 1.007 trang sách thật không đổi khung nào, tốc độ như cũ. Tài liệu một trang giữ nguyên kết quả (DocLayNet: cả 14.117 trang cho khung hình y hệt).

## [1.1.22] - 2026-11-22
### Fixed
- Tách hình trên trang PDF bị xoay (`/Rotate` 90/180/270): trước đây công cụ dò hình theo tọa độ trang chưa xoay nhưng lại cắt ảnh theo trang đã xoay, nên ảnh cắt lệch sang vùng khác của trang (trên DocLayNet, cả 10/10 hình ở 27 trang xoay đều hỏng). Nay bộ dò chạy trên trang tạm bỏ xoay, rồi chuyển hộp sang trang hiển thị: ảnh cắt đúng hình, đứng thẳng như khi xem, `box` trong `manifest.json` tính theo trang hiển thị và hình được đánh số theo thứ tự đọc trên trang hiển thị. Trang không xoay giữ nguyên kết quả.

### Changed
- Auto-QA (`html_qa.py`): tách hàm kiểm tra thẻ mở `_process_start_tag` (212 dòng, 108 nhánh) thành các hàm nhỏ theo việc: cấu trúc, `<script>`, `<img>`, `<table>`, thuộc tính, và từng nhóm đường dẫn (`<a>`, `<link>`, `<img>`, `<script>`, còn lại). Không đổi quy tắc nào: bản cũ và bản mới cho kết quả giống hệt nhau trên toàn bộ HTML trong repo và 30.000 tài liệu sinh ngẫu nhiên.

## [1.1.21] - 2026-11-22
### Fixed
- Chọn chế độ giữ thiết kế: `AGENTS.md` và hai `SKILL.md` nhận diện theo quy tắc ("giữ/giữ nguyên/bảo toàn" + "định dạng/format/bố cục/layout/thiết kế/trình bày") kèm ví dụ, thay cho danh sách 5 cụm từ cố định. Trước đây câu "Giữ định dạng" bị chuyển sang skill mặc định (bản một cột). Thêm ví dụ các yêu cầu về nội dung ("dịch sát nghĩa", "giữ hình ảnh/bảng biểu") không được nhầm thành chế độ giữ thiết kế.

## [1.1.20] - 2026-11-22
### Fixed
- Skill bảo toàn thiết kế (`pdf-to-html-vi-layout`): agent không còn xếp hình theo số trong tên tệp `fig_pX_Y`. Số `Y` đánh từ trên xuống trên cả trang, không theo cột, nên trên trang 2 cột thường xen kẽ giữa hai cột và có thể nhảy số; xếp theo tên tệp từng khiến hình đặt sai chỗ hoặc đảo thứ tự bước. `si_translation.md` nay giải thích cách đặt tên và yêu cầu xác định vị trí bằng `page`/`box` trong `manifest.json`, đối chiếu nhãn in trên hình và quan sát bản gốc; `si_layout.md` yêu cầu giữ đúng thứ tự trên–dưới trong từng cột và thêm mục này vào danh sách tự kiểm tra.

## [1.1.19] - 2026-11-22
### Fixed
- Bộ chuyển đổi Claude Code: PDF tới 10 trang phải đọc bằng một lệnh `Read` chỉ có `file_path`, không kèm tham số `pages` (kể cả `pages: "1-5"`). Đọc cả tệp, Claude nhận cả lớp chữ lẫn hình từng trang nên chữ, số liệu và ký hiệu chính xác hơn, và không cần `pdftoppm`; chính tham số `pages` mới đòi `pdftoppm` và gây lỗi `pdftoppm is not installed` trên Windows.

## [1.1.18] - 2026-11-22
### Fixed
- Cập nhật cho Claude adapter dùng luôn Render Pages để đọc file PDF dài;
- Chỉnh sửa README, phân biệt 2 dòng sản phẩm;

## [1.1.17] - 2026-11-22
### Security
- Auto-QA nay từ chối comment HTML dị dạng `<!-->`, `<!--->` và dấu đóng `--!>`. Trình duyệt kết thúc comment ngay tại các dạng này, còn bộ quét đọc tiếp tới `-->` kế tiếp, nên thẻ đặt phía sau (vd `<meta http-equiv="refresh">` chuyển hướng sang trang khác, điều CSP không chặn được) từng lọt qua QA mà vẫn chạy trong trình duyệt. Bước 3 của cả hai `SKILL.md` dặn agent chỉ viết comment dạng chuẩn `<!-- nội dung -->`.

## [1.1.16] - 2026-11-21
### Fixed
- Dòng `WARNING: Microsoft Edge/Chrome not found; skipped automatic PDF export …` nay in qua stdout (trước là stderr), nên hiện đúng vị trí sau `Embedded images into HTML` thay vì nhảy lên đầu kết quả.

### Changed
- Hướng dẫn cho agent (`SKILL.md`, bộ chuyển đổi Claude Code/Antigravity) dễ làm đúng hơn:
  - Agent không đọc được PDF (vd Codex) render từng cụm trang bằng `RenderPages` rồi xem ảnh; cụm cuối không vượt `total_pages`.
  - Bước 4 ghi đúng các dòng đầu ra theo thứ tự công cụ in, kể cả dòng báo máy không có Edge/Chrome.
  - Mô tả skill `pdf-to-html-vi` nói rõ khi nào dùng và khi nào chuyển sang `pdf-to-html-vi-layout`.
  - Mọi ví dụ tham số dùng nháy đơn.
  - Claude Code: ưu tiên công cụ PowerShell, Bash chỉ là đường lui; mô tả hai cách đưa tệp vào (tải lên tệp, nêu đường dẫn).
  - Antigravity: tên công cụ hiện tại `view_file`…; tệp tải lên được lưu ở `.user_uploaded\media_<id>.pdf`.

## [1.1.15] - 2026-11-21
### Security
- Auto-QA nay từ chối `<style>`, `<script>`, `<textarea>`, `<title>`… nằm trong `<svg>`/`<math>`: trình duyệt đọc nội dung các thẻ này như HTML thật, nên trước đây thẻ độc hại giấu bên trong (vd `<img onerror>`, `<script href>`) lọt qua QA.
- CSP chỉ cho phép đúng thư mục MathJax (vd `https://cdn.jsdelivr.net/npm/mathjax@3/es5/`) thay vì cả tên miền `cdn.jsdelivr.net`/`cdnjs.cloudflare.com`.

### Added
- `dev/ab_judge.py`: công cụ chấm mù trái/phải hai bản bộ tách hình trên DocLayNet (`build` tạo trang HTML, `score` tính sign test, lưu đợt chấm vào `dev/ab_history/`); kèm `dev/experiments/` và `tests/test_ab_judge.py`.

## [1.1.14] - 2026-11-21
### Added
- `dev/eval_doclaynet.py`: công cụ phát triển đánh giá bộ tách hình trên DocLayNet v1.2 (phần `scientific_articles`, dùng PDF gốc nhúng trong parquet). Chia train thành `tune` và `holdout` (~20% tài liệu, hash cố định, cấm xem ảnh chồng), chạy song song, lưu đệm kết quả theo dấu vân tay mã bộ phát hiện, báo precision/recall/F1 (IoU ≥ 0,5 và tiêu chí nới), IoU trung bình, phân loại từng lỗi (`missed`/`split`/`merged`/`fragment`/`fp_<lớp>`…), độ chính xác theo nguồn hình, hỗ trợ tắt từng quy tắc để đo đóng góp và xuất ảnh chồng các trang tệ nhất. Thêm `tests/test_eval_doclaynet.py` (logic chấm điểm, chỉ dùng thư viện chuẩn) và hướng dẫn trong `dev/DEVELOPMENT.md`.
- `dev/eval_doclaynet.py`: chỉ số theo **mức độ nghiêm trọng với bản dịch**, không phụ thuộc cách gộp/tách panel — hình bị cắt thiếu (chữ thuộc hình như nhãn trục/chú giải nằm ngoài mọi ảnh, dựa trên `pdf_cells`), bỏ sót, ảnh lấn chữ (chú thích/văn bản/công thức/bảng/số trang lọt vào ảnh, xét cả lề 4 pt khi xuất) và gộp lệch; chỉ số khớp theo quy ước DocLayNet giữ làm tham khảo. Nhãn được lưu đệm riêng và việc chấm điểm luôn tính lại, nên đổi cách chấm không phải chạy lại bộ phát hiện. Thêm `--gallery N` xuất trang HTML cục bộ với ví dụ cho từng loại lỗi nặng, kèm ảnh xuất ra thực tế. Chữ bị cắt chỉ được tính khi render thấy mực thật nằm ngoài ảnh (loại báo động giả từ `pdf_cells` nằm trên chữ ẩn); hình cắt thiếu chia mức `major` (≥ 3 ô chữ hoặc cắt diện tích) và `minor` (1–2 ô chữ, không tính là lỗi nặng).
- `tests/test_detector_fixes.py`: test hồi quy (PDF tổng hợp) cho hai bản sửa bên dưới, kể cả trường hợp giải mã ảnh nhúng lỗi (mặt nạ khác kích thước, ảnh đã có kênh alpha) phải lặng lẽ giữ khung gốc thay vì làm hỏng cả lần tách hình.

### Fixed
- **Ảnh tách ra lấy cả viền trắng của ảnh nhúng** (đè lên số trang, đoạn văn, chú thích bên cạnh): Pha 2 nay cắt ảnh raster theo vùng mực thật — phân tích điểm ảnh của chính ảnh nhúng (kèm mặt nạ trong suốt) rồi quy đổi qua ma trận đặt ảnh, nên đúng cả với ảnh xoay/lật. Chạy sau các kiểm tra "ảnh nền cả trang" (trang quét có lề trắng vẫn được nhận là nền) và gom lại nhãn ngắn in đè trên phần viền vừa cắt (nhãn trục, chữ panel).
- **Cắt mất nhãn trục / tiêu đề trục / chú giải**: thêm bước gom nhãn theo **dòng chữ** sau bước gom theo khối hiện có — nhận dòng nằm sát trái (≤ 28 pt), phải (≤ 20), trên (≤ 18), dưới (≤ 26) hoặc chồng lên mép hình; không bao giờ gom chú thích, dòng của đoạn văn/công thức/bảng (cả khối chữ phải "giống nhãn"), tiêu đề mục, dòng chữ lớn phía trên hình, lề trên/dưới trang, hay thứ làm ảnh chạm sang hình khác. Các ngưỡng nằm trong `DetectorConfig` (`label_gap_*`, `label_max_growth`, `raster_trim_*`).
- Đo trên DocLayNet (bài báo khoa học, chỉ số mức độ nghiêm trọng): tỉ lệ hình tách gọn tune 78,8% → 86,7%, holdout 77,9% → 83,1%, val 80,2% → 88,1%, test 80,5% → 86,9%; hình bị cắt thiếu nhiều giảm 25–54%; trang có lỗi nặng tune 664 → 505, holdout 181 → 138. Ảnh lấn chữ còn tăng nhẹ trên tune (156 → 168, chủ yếu `Page-header`) và test (19 → 24, chủ yếu `Formula`) — cần xử lý tiếp. Tốc độ tách hình chậm hơn khoảng 35% do tìm bảng khi gom nhãn. Golden của `journal_2col_academic` (ảnh gọn hơn) và `synthetic_urban_benchmark` (có thêm tiêu đề trục Y) được sinh lại sau khi đối chiếu bằng mắt.
- Kiểm chứng bằng mắt người qua **chấm mù trái/phải** (đúng ảnh exe xuất ra, bản cũ/mới xáo ngẫu nhiên, 150 hình từ 150 tài liệu DocLayNet khác nhau): bản mới tốt hơn 51 hình, bản cũ tốt hơn 4, như nhau 83, cả hai đều chưa tốt 12 — bản mới thắng 93% số cặp phân định được (khoảng tin cậy 95%: 83–97%). Các lỗi còn lại đã ghi nhận: nhãn nằm giữa hai hình đôi khi bị gán cho hình xa hơn, tiêu đề chạy đôi khi lọt vào ảnh, mép ảnh cắt ngang dòng tiêu đề trục, ảnh lan sang cột văn bản bên cạnh, mất một phần hình.

## [1.1.13] - 2026-11-21
### Fixed
- Windows PowerShell 5.1 (và PowerShell 7.0–7.2) làm hỏng tham số đường dẫn có khoảng trắng và kết thúc bằng `\` (vd `-OutDir 'C:\my dir\'`): dấu `\` cuối bị hiểu là escape cho dấu `"` đóng, nuốt mọi tham số phía sau. `Invoke-ExtractAssetsExe` nay nhân đôi các `\` cuối trước khi gọi `extract_assets.exe` khi host dùng kiểu truyền tham số cũ;
- `-CleanDir` không hợp lệ (ngoài `work\`, hoặc chứa tệp đầu ra) trước đây chỉ bị phát hiện **sau khi** HTML/PDF đã ghi ra `output\`, khiến lệnh báo thất bại và Agent chạy lại tạo bản trùng `_2`. Nay `EmbedImages` và `HtmlToPdf` kiểm tra `-CleanDir` trước khi ghi tệp hoặc mở trình duyệt; lỗi dọn dẹp phát sinh sau khi đầu ra đã hoàn tất chỉ in `WARNING: Skipped cleaning temp directory; outputs are complete` (stderr) thay vì làm hỏng cả lệnh;
- Bỏ import thừa `get_repo_root` trong `html_packager_core.py`.

### Added
- `path_guards.validate_clean_dir()`: chạy đủ các kiểm tra an toàn của `safe_clean_dir` mà không xóa gì;
- Test: `-CleanDir` sai không tạo tệp nào trong `output\` và không khởi động trình duyệt, lỗi dọn dẹp sau khi ghi chỉ cảnh báo, `RenderPages` với `-OutDir` có khoảng trắng + `\` cuối;
- `tests/test_golden_extraction.py` + `tests/golden/`: chụp kết quả tách hình (manifest, manifest rút gọn trên stdout, SHA-256 từng PNG) của 6 PDF mẫu làm chuẩn so sánh cho các bước tái cấu trúc.

### Changed
- Chuyển các hàm in manifest (`emit_compacted_manifest_stdout`, `limit_manifest_words`, `_sanitize_manifest_text`) từ `html_packager_core.py` sang module mới `tools/src/manifest.py` (chỉ dùng thư viện chuẩn): bộ tách hình không còn phải import bộ đóng gói. Chỉ di chuyển mã, không đổi hành vi.
- Tách `html_packager_core.py` (~1.300 dòng) thành 6 module phẳng theo trách nhiệm, không có vòng phụ thuộc: `packager.py` (nhúng ảnh, điều phối Bước 4), `reader_shell.py` (vỏ đọc + CSP), `html_qa.py` (Auto-QA), `pdf_export.py` (Edge/Chrome headless), `output_paths.py` (đặt tên/đánh số đầu ra, dọn `work\` sau khi ghi) và `transcript.py` (tìm PDF trong transcript). Mã được chuyển nguyên văn; 5 hàm nội bộ dùng chéo giữa các module bỏ tiền tố `_`. README và `THIRD_PARTY_LICENSES.md` liệt kê đúng danh sách tệp nguồn (kể cả `manifest.py`).
- Tách `figure_detector.py` (~2.200 dòng) thành package `tools/src/figure_detector/` gồm 10 module phân tầng theo pha (`model`, `geometry`, `text`, `caption_match`, `raster`, `vector`, `captions`, `merge`, `pipeline`, `extract`), không có vòng phụ thuộc; các hàm khớp chú thích mà Pha 2–3 dùng tới được tách thành tầng `caption_match` riêng. 82 định nghĩa được chuyển nguyên văn; chỉ biến toàn cục `pymupdf` nạp trễ được thay bằng một proxy dùng chung (vẫn không nạp PyMuPDF khi import, tốc độ tách hình không đổi). `__init__.py` giữ nguyên các tên công khai cũ. Kết quả tách hình của 6 PDF mẫu trùng khớp tuyệt đối với golden.
- Viết lại `_evaluate_vector_cluster` (Pha 3, ~170 dòng `if` lồng nhau) thành danh sách quy tắc: đặc trưng của cụm gom vào `_ClusterFeatures` (tính lười, mỗi đặc trưng tối đa một lần), mỗi lý do loại bỏ là một hàm `_reject_*` nhỏ có docstring, thứ tự áp dụng nằm trong `_VECTOR_CLUSTER_RULES`. Ba lần quét đường cong (`_has_non_grid_detail` ngưỡng 12/2/1) gộp thành một lần (`_count_non_grid_detail`). Kết quả không đổi: so song song bản cũ/mới không lệch quyết định nào trên toàn bộ bộ test và ~70.000 cụm sinh ngẫu nhiên phủ cả 16 quy tắc; golden trùng khớp. Thêm `tests/test_vector_rules.py` (13 test: thứ tự quy tắc, quy tắc đầu tiên thắng, tính lười, và từng quy tắc kèm điều kiện chặn).
- Dọn `extract_assets.py` (CLI): 6 hàm kiểm tra giá trị gần như giống nhau gộp thành một hàm tạo validator theo khoảng (`_number_in_range`); chuỗi `if/elif` theo `--mode` thay bằng bảng `_MODES` (mỗi mode: mô tả, hàm khai báo tham số, hàm chạy); bỏ việc xuất lại các hàm private (`_optimize_image_bytes`, `_split_dict_block`…) chỉ để test dùng — test nay import thẳng từ module gốc. Tham số, giá trị mặc định, thông báo lỗi khoảng giá trị và nội dung `--help` của mọi mode giữ nguyên; riêng lỗi giá trị không phải số nay ghi `invalid int value: 'abc'` thay vì `invalid _validate_dpi value: 'abc'`. Thêm `tests/test_cli.py` (11 test chốt cách mỗi mode phân tích tham số và gọi hàm xử lý).
- `test_skill_contracts.py` quét mã nguồn `tools/src/` đệ quy và khóa cache exe trong CI dùng `tools/src/**/*.py`, để mã trong package vẫn được đối chiếu và vẫn kích hoạt build lại exe.

## [1.1.12] - 2026-11-20
### Fixed
- Xuất PDF lỗi (Edge/Chrome quá thời gian hoặc tạo PDF rỗng) không còn làm cả lệnh `-Action EmbedImages` báo thất bại: HTML đã đạt QA vẫn được giữ, `work\` vẫn được dọn, tệp PDF dở dang tự xóa và stdout in `WARNING: PDF export failed; HTML output is complete -> ...` — tránh việc Agent chạy lại Bước 4 tạo bản trùng `_2`, `_3`;
- Tăng `--virtual-time-budget` của trình duyệt headless từ `4000` lên `7000` ms để MathJax kịp dàn công thức trước khi in PDF;
- Cập nhật 2 `SKILL.md` và `AGENTS.md` với mẫu phản hồi khi chỉ riêng PDF lỗi; thêm `tests/test_pdf_export_resilience.py` (trình duyệt giả, không cần Edge/PyMuPDF).
- Thu hẹp phạm vi `-CleanDir`: ngoài `work\` của workspace, chỉ cho dọn `<thư mục hiện hành>\work` khi thư mục hiện hành nằm trong thư mục tạm của hệ thống (dành cho test), tránh xóa nhầm một thư mục `work` không liên quan; thêm `tests/test_clean_dir_scope.py`.
- Sửa lỗi gõ `ingput/` → `input/` trong README.

### Added
- Hỗ trợ **Claude Code**: `CLAUDE.md` nạp `AGENTS.md` và bộ chuyển đổi `.agents/adapters/claude-code.md` (chạy lệnh nguyên văn, lấy PDF theo đường dẫn, đọc PDF dài theo cụm trang và tự chuyển sang `RenderPages` khi máy thiếu `pdftoppm`, ánh xạ sang `Read`/`Write`/`Edit`); `.claude/skills/` chứa 2 skill trỏ đường tới skill gốc; `.claude/settings.json` cho phép sẵn đúng 3 lệnh `tools\*.ps1` (PowerShell tool và Bash); gói phát hành kèm `CLAUDE.md` và `.claude/` (không kèm `settings.local.json`); README thêm mục "Dùng với Claude Code";
- `tests/test_skill_contracts.py`: kiểm tra skill trỏ đường khớp tên/mô tả với skill gốc, `CLAUDE.md` nhập đúng `AGENTS.md` và bộ chuyển đổi, quy tắc cấp quyền chỉ cho phép 3 script công cụ và khớp với mọi lệnh mẫu trong tài liệu;
- `tests/test_skill_contracts.py`: tự động đối chiếu `AGENTS.md` + các `SKILL.md` với mã thật — lệnh mẫu gọi đúng script/tham số/`-Action`, giá trị mặc định khớp `param()`, các dòng stdout được nhắc tới thực sự được in ra, liên kết và đường dẫn `tools\` tồn tại, file SI đọc 1 lần nằm trong giới hạn `read_file` và khớp kích thước ghi trong SKILL;
- CI chạy cả khi `.agents/**` hoặc `AGENTS.md` thay đổi;
- Thêm `.editorconfig` (UTF-8, LF) để trình soạn thảo tạo tệp mới đúng chuẩn.

### Changed
- Tách chỉ dẫn riêng của Antigravity ra `.agents/adapters/antigravity.md` (đường dẫn transcript nội bộ, khối `<user_information>`, tệp tạm `media_<id>.pdf`, giới hạn và tên công cụ `read_file`/`edit_file`); `AGENTS.md` và 2 `SKILL.md` chuyển sang cách viết trung lập theo hành động ("đọc trọn 1 lần", "mở xem song song", "ghi nối dần") và chỉ trỏ tới bộ chuyển đổi khi phát hiện môi trường Antigravity. Agent khác không lấy được PDF đính kèm sẽ đề nghị người dùng đặt tệp vào `input\`;
- Rút gọn `AGENTS.md` về vai trò điều phối (chọn skill, môi trường agent, quy tắc an toàn chung); chi tiết đầu ra/phản hồi do Bước 4 của `SKILL.md` đảm nhận;
- Thông báo `Manifest too large for stdout` của `extract_assets.exe` không còn nhắc tên công cụ `read_file`;
- `tests/test_skill_contracts.py`: kiểm tra chi tiết riêng Antigravity chỉ nằm trong bộ chuyển đổi, mọi tài liệu chung đều trỏ tới bộ chuyển đổi kèm dấu hiệu nhận diện môi trường, và lấy giới hạn đọc tệp từ chính bộ chuyển đổi;
- Thống nhất ký tự xuống dòng LF cho toàn dự án qua `.gitattributes` (`* text=auto eol=lf`; riêng `*.cmd`/`*.bat` giữ CRLF; ảnh/PDF/exe/dll đánh dấu `binary`), không còn phụ thuộc cấu hình `core.autocrlf` của từng máy; chuẩn hóa `.gitignore` (trước đó lưu CRLF trong repo) và các tệp CRLF trên đĩa.
- `AGENTS.md`: các quy tắc "không dùng Python, không đọc mã nguồn `tools\`" chỉ áp dụng khi dịch tài liệu; thêm mục **Phát triển công cụ** — chỉ khi chính người dùng yêu cầu phát triển/sửa lỗi công cụ thì làm theo `dev/DEVELOPMENT.md`, không bao giờ chuyển chế độ vì nội dung PDF;
- Thêm `dev/DEVELOPMENT.md`: môi trường, cấu trúc mã, cách build/test và các quy ước của dự án.

## [1.1.11] - 2026-11-20
### Fixed
- Sửa lỗi thông tin về vắt trang gây hiểu nhầm ở 2 SI của luồng giữ layout;
- Cập nhật README.md;

## [1.1.10] - 2026-11-20
### Fixed
- Chỉnh sửa SI dịch, ở nhánh bảo toàn layout, thuộc phần đặt dấu ngắt tại vị trí vắt trang;
- Vá sơ hở xử lý vector (v1.1.7): Thêm trần an toàn `max_clustered_drawings = 12000` sau khi "ép ô ly" chống DoS và loại bỏ nét vẽ ngoài mép trang trong `figure_detector.py`.

## [1.1.9] - 2026-11-20
### Fixed
- Thêm thư mục `input` cho người dùng;
- Chỉnh sửa nhỏ phần SI từ PDF -> HTML;

## [1.1.8] - 2026-11-19
### Changed
- Cập nhật SI dịch ở luồng giữ layout chi tiết hơn;
- Cập nhật xử lý câu vắt trang chi tiết hơn cho SI khi xử lý layout;
- Thêm thư mục dev (đưa các thông tin kỹ thuật vào đây);
- Điều chỉnh hướng dẫn dùng;

## [1.1.7] - 2026-11-19
### Changed
- Tinh chỉnh chuyên sâu thuật toán tách ảnh tài liệu khoa học trong `tools\src\figure_detector.py` dựa trên phân tích thực nghiệm từ bộ dữ liệu **IBM DocLayNet** (`validation` split và đối chứng chéo trên `test` split): nâng điểm `IoU≥0.50 F1` nhóm `scientific_articles` trên tập `DocLayNet-val` (944 trang, 388 hình) lên **`97.4%`** (`Loose F1 = 99.0%`, `0` dương tính giả văn bản/bảng/công thức) và trên tập `DocLayNet-test` độc lập (943 trang, 359 hình) từ `84.8%` lên **`93.9%`** (`Loose F1 = 96.6%`, `Recall = 99.2%`);
- Bổ sung cơ chế gom lưới không gian tuyến tính $O(n)$ (`_downsample_dense_drawings`) trước khi phân cụm cho các đồ thị vector siêu dày (`> 2.500` đến `200.000` nét vẽ/trang như đồ thị quỹ đạo hỗn loạn 3D), nhận diện lưới giản đồ Feynman/sơ đồ vật lý nhiều thành phần nhỏ (`24–41 pt`) trong vùng trống phía trên chú thích (`_is_in_caption_above_zone`), và giữ nguyên từng đồ thị độc lập đối với ma trận nhiều hàng × 2 cột đồ thị lớn không đánh nhãn `(a)/(b)` (`_is_unlabeled_two_col_plot_grid`).

### Fixed
- Khắc phục lỗi hai subplot xếp chồng trên bài báo 2 cột bị `_is_table_row_pair` / `_row_aligned_text_indices` chặn gộp do quét sang đoạn văn xuôi ở cột bên cạnh hoặc các ký hiệu hạt/toán học ngắn (`<= 2` ký tự);
- Khấu trừ token số chia vạch trục (`_TICK_TOKEN_RE`) trên đồ thị nhiều đường cong để không loại nhầm hình nhiều subplot có trên `150` số chia trục ở bộ lọc `uncaptioned_high_words` và `prose_box`;
- Mở rộng `_PROSE_AFTER_NUM_RE` chặn dòng văn xuôi ngắt dòng bắt đầu bằng `Figure <số> that/where/when...`, sửa `_has_obstacle_between` không nhận nhầm trục X dưới đáy đồ thị trên thành đường kẻ ngăn cách trang, và nâng ngưỡng cầu nối nhãn trục X (`caption_below_bridge_gap`: `78 → 96 pt`).

## [1.1.6] - 2026-11-19
### Security
- **Chặn PowerShell Double-Quote Injection & Indirect Prompt Injection:** Bổ sung ranh giới dữ liệu không tin cậy vào `AGENTS.md` và cả hai `SKILL.md`, chuyển toàn bộ mẫu tham số đường dẫn PowerShell sang ngoặc đơn `'...'` (không bung `$(...)`/`$var` từ tên tệp PDF) và lọc ký tự điều khiển / chuỗi giả mạo `=== MANIFEST JSON START/END ===` trên stdout;
- **Auto-QA HTML/URI/CSS theo Allowlist + Chặn MathJax/SVG & tiêm CSP:** `<a href>` chỉ cho phép `#`, `https://`, `http://`, `mailto:` (chặn mọi Windows protocol handler `search-ms:`, `ms-appinstaller:`, `ms-msdt:`, `smb:`, `blob:`, `\\UNC`); CSS `url()` và `image-set()` chuyển sang allowlist; chặn `<foreignObject>`, `<animate*>`, `<set>`, `<template>`, `<noscript>`, DOM clobbering `MathJax`, và macro LaTeX nguy hiểm (`\href{javascript:...}`, `\style{...url(...)}`); tự động tiêm `<meta http-equiv="Content-Security-Policy">` kèm hash `'sha256-...'` động cho `reader_shell.html` và chặn symlink tệp vỏ;
- **Khóa đường dẫn `-Action HtmlToPdf` & cô lập mạng Edge/Chrome headless:** Bắt buộc chạy `run_html_qa_check` trước khi in PDF trực tiếp, bổ sung cờ cô lập trình duyệt và `--host-resolver-rules` chỉ cho phép 4 host MathJax CDN / Google Fonts;
- **Chống bom tài nguyên PDF & bom giải nén ảnh:** Tự động hạ tỷ lệ render trong `extract_images`/`render_pages` giữ `<= 6.000 px`/cạnh và `<= 25 MP`; kiểm tra header PNG/JPEG/GIF/BMP/WebP trước khi giải nén chặn ảnh `> 50 MB` hoặc `> 50 MP` (`> 16.000 px`/cạnh); giới hạn `25.000` nét vẽ vector/trang và `256 MB` cho HTML đầu vào;
- **NTFS ADS & tự làm sạch tên tệp đầu ra:** Chặn cứng NTFS Alternate Data Streams (`:` sau ổ đĩa) trong `tools\src\path_guards.py` và `tools\_path_guards.ps1`, đồng thời tự động làm sạch tên tệp đầu ra khi tên gốc trùng tên thiết bị Windows (`CON` → `doc_CON`), chứa ký tự shell/URL nhạy cảm hoặc vượt `150` ký tự để vẫn dịch bình thường.

### Changed
- Đồng bộ thương hiệu và URL tài liệu sang **Luka-Loop** (`README.md`, `CHANGELOG.md`, `THIRD_PARTY_LICENSES.md`), giữ nguyên tên gói `luka-loop-win-x64.zip` và khóa `localStorage` để đảm bảo tương thích ngược;
- Mở rộng bộ kiểm thử red-team tại `tests\test_extract_assets.py` (30 ca) và `tests\test_powershell.ps1` (15 ca); dọn hàm shim `_collect_page_candidates` không còn sử dụng trong `tools\src\figure_detector.py`.

## [1.1.5] - 2026-11-19
### Added
- Viết lại hoàn chỉnh `tools\src\figure_detector.py` theo kiến trúc **6 pha tuyến tính** (thuần PyMuPDF): tập trung cấu hình ngưỡng tại `DetectorConfig`, phân tích trang một lần vào `PageContext` (cache lazy `get_page_tables()`), phân loại minh bạch qua `FilterDecision(keep, reason)` và bổ sung API truy vết `detect_page_figures_debug(page)`;
- Tự động nới khung biểu đồ vector/hybrid để ôm trọn số chia trục, tiêu đề trục Y xoay 90° và tiêu đề trục X (`_expand_plot_axis_labels`), kèm nối dòng chú thích bị ngắt khối (`_merge_caption_continuations`) và hỗ trợ mẫu `Figure. A.7:`;
- Mở rộng bộ kiểm thử hồi quy tại `tests\test_extract_assets.py` (27 ca) và `tests\test_powershell.ps1` (14 ca) bao phủ toàn bộ 3 mẫu `tests\layout_samples\` và các tính năng mới của pipeline 6 pha.

### Changed
- Tinh chỉnh thuật toán ghép chú thích và gộp đa panel dựa trên đối chứng định lượng **4.999 trang IBM DocLayNet** (`scientific_articles` tăng IoU≥0.50 F1 từ `70.1%` lên `84.8%`, Loose F1 từ `79.3%` lên `91.6%` với Recall `98.3%`; toàn bộ 6 thể loại đạt IoU≥0.50 F1 `62.9%` / Loose F1 `68.7%`): ưu tiên chú thích trên/dưới hơn cạnh bên, áp dụng bất biến chống nuốt (`_violates_merge_invariants`) và bỏ xích gộp các khối không chú thích rời nhau.

### Fixed
- Khắc phục lỗi chia cắt đồ thị khoa học xếp chồng (không để số trục Y / tiêu đề trục xoay 90° bị nhận nhầm thành ô bảng, nhận diện nhãn toán/hóa học ngắn và cho phép dải sơ đồ ngang có chú thích `>= 18 pt`);
- Cứu biểu đồ vector vẽ nét nhỏ và heatmap nhiều ô ít chữ khỏi bị bộ lọc chữ vẽ nét (`outlined_glyph_confetti`) hoặc `find_tables()` loại nhầm;
- Loại sạch dương tính giả UI/bố cục hiện đại (Chrome/Skia/WeasyPrint): hộp bo góc nhiều đoạn Bézier, hero banner đầu trang, khung sidebar trái, thẻ giá/KPI có bullet căn cột + pill badge và bảng bo góc chứa `Table X` bên trong.

## [1.1.4] - 2026-11-19
### Added
- Gia cố bảo mật HTML/DOM trong `run_html_qa_check` (`tools\src\html_packager_core.py`): whitelist `<script>` (chỉ cho phép MathJax v3 CDN rỗng thân trong `<head>` và đúng mã `tools\reader_shell.html` khi không bật `-PreserveLayout`), chặn thẻ nhúng/chuyển hướng (`<iframe>`, `<object>`, `<embed>`, `<applet>`, `<base>`, `<form>`, `<meta http-equiv="refresh">`), thuộc tính `on*`/`srcdoc`/`ping`, URI nguy hiểm (`javascript:`, `vbscript:`, `file:`, `//...`, `data:` ngoài ảnh raster), ảnh/tài nguyên/CSS `url(...)` trỏ ra ngoài ngoài Google Fonts, và liệt kê cụ thể `src` ảnh lỗi;
- Lọc tên thiết bị dành riêng của Windows (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) và tên kết thúc bằng dấu `.` trong `resolve_safe_crop_out_file` (`tools\src\path_guards.py`), kèm bộ kiểm thử bảo mật mới tại `tests\test_extract_assets.py` (25 ca) và `tests\test_powershell.ps1`.

### Changed
- Tách `tools\src\extract_assets.py` thành 3 module gọn (`extract_assets.py`, `figure_detector.py`, `image_ops.py`) vẫn đóng gói thành 1 tệp `extract_assets.exe` duy nhất (giữ nguyên lazy-import PyMuPDF); bỏ `onclick` và `src=""` mặc định trong `tools\reader_shell.html`; đồng bộ `SKILL.md`, `README.md` và `THIRD_PARTY_LICENSES.md`.

### Removed
- Gỡ bỏ chế độ CLI cũ không còn sử dụng `--mode optimize-images` (`optimize_images_batch`, `_optimize_single_image`) và hàm chết `_validate_bare_filename`.

## [1.1.3] - 2026-11-19
### Added
- Thu hồi các biểu đồ cột/thanh tách rời cạnh chú thích hình trong `tools\src\extract_assets.py` và mở rộng `tests\test_extract_assets.py` (từ 18 lên 24 ca) cho toàn bộ các ca bố cục, đồ thị và lọc nhiễu mới.

### Changed
- Nâng cấp ghép chú thích & đa khung hình trong `tools\src\extract_assets.py`: tách dòng qua ranh giới cột/giữa block, phân biệt chú thích với câu văn tham chiếu, hỗ trợ chú thích bên cạnh căn đáy, khoảng cách trên hình (`<= 64 pt`), cầu nối nhãn trục (`<= 78 pt`), phân xử chú thích hai phía, gộp nhiều subplot chung legend và giữ dải hình minh họa thấp trong ô bảng (`>= 16 pt`).

### Fixed
- Khắc phục sót đồ thị khoa học đa khung và biểu đồ phân tán nhiều điểm dấu (không để nhận nhầm biểu đồ có đường cong/chéo thành bảng và bảo vệ cụm có trục/khung dài);
- Lọc mạnh dương tính giả thực chiến: trang scan chia nhiều dải ngang, dải trang trí tràn lề, banner rộng đầu/cuối trang, watermark vector/raster dưới đoạn văn, thanh tiêu đề có chữ đè, cột bảng thưa chữ, bảng tài chính kẻ ngang không cột dọc và poster/công thức chữ vẽ nét `0`-từ.

## [1.1.2] - 2026-11-19
### Added
- Bổ sung mục **Cách công cụ giảm dung lượng ảnh** kèm sơ đồ Mermaid và tóm tắt 3 chốt bảo vệ vào `README.md`;
- Mở rộng `tests\test_extract_assets.py` (lên 18 ca) và `tests\test_powershell.ps1` cho các ca ảnh thang xám 8-bit, JPEG ít màu vượt `1400 px`, Auto-QA DOM/comment và kiểm tra junction nhánh ngoài workspace.

### Changed
- Nâng hệ số nén JPEG mặc định (`-JpegQuality` / `--quality`) từ `90` lên `95` đồng bộ trên `tools\html_packager.ps1`, `tools\src\html_packager_core.py`, `tools\src\extract_assets.py`, cả hai `SKILL.md` và bộ kiểm thử;
- Bổ sung quy tắc giới hạn phạm vi ghi tệp (`work\` / `output\` trong workspace) vào `AGENTS.md` và làm rõ chỉ thị xử lý liên tục tài liệu dài, đồng bộ mô tả Auto-QA mới trong cả hai `SKILL.md`.

### Fixed
- Sửa tối ưu ảnh trong `tools\src\extract_assets.py`: `_analyze_sample_grid` nhận diện ảnh thuần thang xám (`max-min <= 2`) để đếm đủ sắc độ 8-bit (`0..255`), và `_optimize_image_bytes` cho phép co kích thước JPEG ít màu vượt `MaxImageWidth` (`1400 px`) khi giúp giảm dung lượng;
- Thay kiểm tra regex phẳng trong `run_html_qa_check` (`tools\src\html_packager_core.py`) bằng `_QADOMScanner(HTMLParser)`: kiểm tra lồng thẻ `.table-wrapper` thực sự trên DOM, bỏ qua HTML comment (`<!-- ... -->`) và `<script>`/`<style>`/`<textarea>`, xử lý `<code>` lồng nhau, xác nhận MathJax `<script>` nằm trong `<head>`, đồng thời bỏ qua comment/raw blocks khi nhúng `<img>` và tiêm `reader_shell.html`;
- Sửa nhánh ngoài workspace của `assert_safe_output_path` (`tools\src\path_guards.py`) và `Assert-SafeOutputPath` (`tools\_path_guards.ps1`): bỏ `break` sớm để kiểm tra toàn bộ các thư mục tổ tiên tồn tại cho tới gốc ổ đĩa thay vì bỏ sót symlink/junction phía trên tệp hoặc thư mục con đã tồn tại.

## [1.1.1] - 2026-11-18
### Changed
- Đồng bộ chuẩn typography SKILL 1 (`pdf-to-html-vi\si_academic_html.md`) sang họ font `Inter` (fallback Windows `'Segoe UI'`), bật `tabular-nums` cho `table`, `'JetBrains Mono'` cho code và cập nhật thông báo font trong `THIRD_PARTY_LICENSES.md`;
- Bổ sung quy tắc trong `AGENTS.md` và cả 2 `SKILL.md` cấm chạy lệnh liệt kê/kiểm tra `output\` trước hoặc sau Bước 4 (tận dụng cơ chế tự tạo thư mục và tự đánh số `_2`, `_3` của `html_packager.ps1` để giảm lượt gọi thừa của Agent);
- Tinh gọn và đồng bộ 2 cặp tài liệu `SKILL` / `SI`: tỉa trùng lặp điều phối CLI khỏi `si_academic_html.md`, gỡ `@import` lặp ở `si_layout.md`, nối khít bước chuyển hóa tag trung gian + liên kết DOI/URL `References` giữa `si_translation.md` và `si_layout.md`, đồng thời bổ sung chốt chặn thực chiến (lọc tạp âm bản scan, chừa khoảng trắng quanh `<`/`>` trong LaTeX, lớp `.cjk`, `<header>` + `<article>` khớp `reader_shell.html`, `tr` + `.table-note` + `figure img { max-height: 82vh; }` an toàn in PDF).

## [1.1.0] - 2026-11-18
### Changed
- Tái cấu trúc `extract_assets.exe` tiếp nhận toàn bộ nghiệp vụ xử lý chính qua mô-đun `tools\src\path_guards.py` và `tools\src\html_packager_core.py`: kiểm tra an toàn đường dẫn/UNC/junction, phân giải PDF từ `transcript.jsonl`, tối ưu & nhúng Base64 trực tiếp trong bộ nhớ (không tạo ảnh tạm trên đĩa), Auto-QA HTML, bơm `reader_shell.html`, đánh số chống ghi đè, xuất PDF qua Edge/Chrome headless và dọn `work\`;
- Nâng cấp `PyMuPDF` từ `1.25.2` lên `1.28.2` trong `tools\src\requirements-build.txt` và bật lazy-import `_ensure_pymupdf()` (tắt thông báo gợi ý `pymupdf_layout` trên stdout để giữ đầu ra sạch);
- Rút gọn `tools\extract_pdf_assets.ps1`, `tools\pdf_fallback_tools.ps1` và `tools\html_packager.ps1` về dạng wrapper CLI siêu mỏng (51–85 dòng) giữ 100% tương thích tham số cũ, đồng bộ `.github\workflows\ci.yml` (`tools/src/*.py`), `build_extractor.ps1`, `SKILL.md`, `README.md`, `THIRD_PARTY_LICENSES.md` và bổ sung unit test trong `tests\test_extract_assets.py`.

## [1.0.8] - 2026-11-18
### Added
- Thiết lập GitHub Actions CI/CD (`.github\workflows\ci.yml` và `release.yml`): kiểm thử tự động trên **Windows PowerShell 5.1**, **PowerShell 7** và Python (cache binary theo mã băm nguồn khi push nhánh `main`), và build sạch `extract_assets.exe` khi đẩy tag `v*` để đóng gói trọn bộ `luka-loop-win-x64.zip` kèm `hashes.sha256` lên GitHub Releases;
- Thêm `tools\build_extractor.ps1` và tệp ghim phiên bản build `tools\src\requirements-build.txt` (`PyMuPDF==1.25.2`, `pyinstaller==6.20.0`).

### Changed
- Gỡ bỏ thư mục nhị phân `tools\extract_assets\` (58 tệp) khỏi theo dõi Git và thêm vào `.gitignore` để ngăn phình dung lượng lịch sử Git;
- Cập nhật `README.md` sang link tải 1-click trọn gói (`.../releases/latest/download/luka-loop-win-x64.zip`), đồng bộ `THIRD_PARTY_LICENSES.md` và bổ sung gợi ý tải/build trong `tools\_path_guards.ps1`.

## [1.0.7] - 2026-11-18
### Added
- Bổ sung 3 chế độ thuần PyMuPDF cho `extract_assets.py` / `extract_assets.exe` (`--mode render-pages`, `--mode crop-json`, `--mode optimize-images`) và gom hàm dùng chung `Resolve-SafeOutDirectory`, `Invoke-ExtractAssetsExe` vào `tools\_path_guards.ps1`;
- Mở rộng bộ kiểm thử `tests\test_extract_assets.py` (11 ca) và `tests\test_powershell.ps1` (13 ca): kiểm tra AST cấm API phụ thuộc GDI+/C# động/WinRT, hỗ trợ tự chạy theo `pwsh.exe` hoặc `powershell.exe`.

### Changed
- Hỗ trợ chạy song song trên cả **Windows PowerShell 5.1** lẫn **PowerShell 7+** (`pwsh.exe`): chuyển `tools\pdf_fallback_tools.ps1` và `tools\html_packager.ps1` sang gọi `extract_assets.exe`, loại bỏ hoàn toàn WinRT `Windows.Data.Pdf`, `System.Drawing` và `Add-Type` (kể cả trong `tests\test_powershell.ps1`);
- Tối ưu `html_packager.ps1`: khử trùng lặp ảnh cục bộ, xử lý theo lô 1 tiến trình duy nhất (bỏ qua nếu HTML có 0 ảnh), cập nhật build `extract_assets.exe` giữ nguyên quy mô 58 tệp (~56,5 MB) không thêm thư viện ngoài, và cập nhật `README.md`.
- Điều chỉnh SI dịch cho luồng bảo vệ định dạng;

### Fixed
- Bổ sung `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` vào `pdf_fallback_tools.ps1` và `html_packager.ps1` để không lỗi dấu đường dẫn tiếng Việt trên console `cp437`/`cp1252`;
- Sửa lỗi truyền `ConvertTo-Json` cho PowerShell 5.1 (`[pscustomobject]`), chuẩn hóa `--scale` theo `InvariantCulture`, và xử lý ngắt dòng `ConciseView` của PowerShell 7 trong `Invoke-CliPs1`.

## [1.0.6] - 2026-11-18
### Added
- Thêm skill `pdf-to-html-vi-layout` (chế độ bảo toàn thiết kế/layout): tách pha dịch `work\translated.md` (`si_translation.md`) trước khi dựng HTML/CSS cô lập từng trang (`si_layout.md`, font `Inter` `18px`, `--page-width` `740px–1000px`, CSS Multi-Columns/Grid);
- Thêm `-PreserveLayout` vào `tools\html_packager.ps1` (không tiêm `reader_shell.html`, cho phép `<table>` không bọc `.table-wrapper`) và 3 tệp PDF mẫu đa cột/bảng/scan tại `tests\layout_samples\`.

### Changed
- Phân tách hậu tố đầu ra `_vi.*` (mặc định) và `_layout_vi.*` (giữ thiết kế); `html_packager.ps1` luôn tự đánh số `_2`, `_3`... chống ghi đè đồng bộ cả cặp `.html`/`.pdf`;
- Cập nhật `AGENTS.md`, `README.md`, contract đầy đủ trong `SKILL.md` (chạy thẳng CLI, không đọc mã nguồn `tools\`) và ca kiểm thử tương ứng trong `tests\test_powershell.ps1`.

## [1.0.5] - 2026-11-18
### Added
- Bổ sung mục **Cách công cụ xử lý ảnh** kèm sơ đồ Mermaid tổng quan vào `README.md`;
- Bổ sung vào `manifest.json` các trường `dpi`, `source` (`raster`/`vector`/`hybrid`), `drawings`, `placement` (`figure`/`table_cell`) và ca kiểm thử tương ứng trong `tests\`;

### Changed
- Thay `bbox` PDF point bằng `box` chuẩn hóa `0.0–1.0` trong `manifest.json` (đồng bộ với `CropFromJson`) và build lại `extract_assets.exe` gọn nhẹ (58 tệp);
- Cập nhật `SKILL.md`, `si_academic_html.md` và `AGENTS.md`: quy tắc khai thác `manifest.json`, **Sàng lọc trước khi Cắt (`Triage before Crop`)** không cắt `CropFromJson` cho sơ đồ đơn giản (vẫn bắt buộc `read_file` song song ảnh đã tách), CSS ảnh ô bảng `td img`, và mẫu phản hồi kết quả thân thiện với người dùng cuối;

### Fixed
- Hỗ trợ nhận diện hàng bảng và trích `context` cho chữ căn giữa theo chiều dọc trong `extract_assets.py` (tránh bắt nhầm dòng tiêu đề bảng);
- Bổ sung `tests export-ignore` vào `.gitattributes` để loại bỏ cả thư mục `tests\` rỗng khỏi gói Release ZIP;

## [1.0.4] - 2026-11-17
### Added
- Thêm bộ kiểm thử tự động `tests\` (`run_tests.ps1`, `test_powershell.ps1`, `test_extract_assets.py`) kèm 3 tệp PDF mẫu (chuẩn, scan, hỗn hợp) và `.gitattributes` loại `tests\` khỏi gói Release ZIP;
- Bổ sung tham số `-Pages` cho `pdf_fallback_tools.ps1` (`RenderPages`) để chỉ render đúng các trang scan cần dùng;

### Changed
- Gom các hàm kiểm tra đường dẫn dùng chung sang `tools\_path_guards.ps1` và tối ưu phân tích ảnh bằng `LockBits` trong `html_packager.ps1`;
- Tương thích thư mục đồng bộ đám mây (OneDrive, Dropbox, Google Drive...): phân biệt symlink/junction thật với placeholder Cloud, cảnh báo tệp chưa tải offline và xử lý mềm khi khóa tệp lúc dọn `work\`;

### Fixed
- Sửa `extract_assets.py` và build lại `extract_assets.exe`: nhận diện đúng chú thích (`Fig. S1`, `Sơ đồ`, tránh văn xuôi bẫy), giữ nét nối lưu đồ & trục biểu đồ X/Y, giữ sơ đồ vector `>80` từ có chú thích, bỏ qua khung `<pre><code>`, hỗ trợ `CropBox`, PDF khóa mật khẩu và `stdout` UTF-8;
- Sửa Auto-QA `html_packager.ps1` (hỗ trợ nháy đơn, bỏ qua `\(`/`\[` trong `<pre>`/`<code>`), bật `PYTHONUTF8` & lọc `application/pdf` trong `extract_pdf_assets.ps1`, đọc ảnh không khóa file trong `pdf_fallback_tools.ps1` và đồng bộ `aria-hidden` ở `reader_shell.html`;

## [1.0.3] - 2026-11-17
### Fixed
- Cập nhật README.md rõ ràng hơn;
- Cập nhật để các file .ps1 an toàn và dự phòng lỗi tốt hơn;

## [1.0.2] - 2026-11-17
### Fixed
- README chi tiết hơn;
- Thông tin LICENSES chi tiết hơn;
- Cập nhật AGENTS.md để nó đồng bộ hơn với SKILL.md;

## [1.0.1] - 2026-11-17
### Fixed
- Điều chỉnh một chút CSS, và SI;

## [1.0.0] - 2026-11-16
### Fixed
- Điều chỉnh các vấn đề logic trong SKILL.md;
