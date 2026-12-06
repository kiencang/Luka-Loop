# Hướng dẫn phát triển Luka-Loop

Tệp này dành cho người và AI agent khi **phát triển, sửa lỗi hoặc kiểm thử chính công cụ**. Khi dịch tài liệu, làm theo `AGENTS.md` và `SKILL.md`, không làm theo tệp này. Ở chế độ phát triển được phép đọc mã nguồn `tools\` và dùng Python hệ thống để build/test.

## Môi trường

- Windows 10/11 x64, Windows PowerShell 5.1 (có sẵn) và nên có PowerShell 7 (`pwsh`) để chạy test trên cả hai phiên bản như CI.
- Python **3.12.7** (khớp CI) và các gói ghim phiên bản: `python -m pip install -r tools\src\requirements-build.txt` (PyMuPDF, PyInstaller).
- Microsoft Edge hoặc Google Chrome để chạy các test xuất PDF thật.

## Cấu trúc mã

- `tools\src\` — mã nguồn Python của `extract_assets.exe`:
  - `extract_assets.py`: điểm vào CLI, phân luồng theo `--mode` (`extract`, `render-pages`, `crop-json`, `embed-images`, `html-to-pdf`, `inspect-book`, `resolve-split`, `split-book`).
  - `figure_detector\` (package): tách hình/sơ đồ theo bố cục (pipeline 6 pha, ngưỡng gom trong `DetectorConfig`). Phân tầng — mỗi module chỉ import từ module đứng trước: `model` (proxy `pymupdf` nạp trễ, `DetectorConfig`, regex chú thích, dataclass) → `geometry`, `main_text` (chấm điểm khối văn bản chính, chỉ import `model`) → `text` (Pha 1) → `caption_match` (khớp chú thích, dùng chung cho Pha 2–6) → `raster` (Pha 2) → `vector` (Pha 3) → `captions` (Pha 4) → `merge` (Pha 5) → `running_heads` (tiêu đề chạy/số trang lặp lại trên cả tài liệu, chỉ import `model`) → `pipeline` (chạy Pha 1–5 cho một trang, nhận tiêu đề chạy của trang đó) → `extract` (Pha 6, `extract_images`). `__init__.py` giữ nguyên các tên công khai cũ.
    - **Quy tắc phân loại cụm vector (Pha 3, `vector.py`):** `_evaluate_vector_cluster` áp lần lượt các quy tắc trong `_VECTOR_CLUSTER_RULES`; quy tắc đầu tiên trả về `FilterDecision` thắng, không quy tắc nào loại thì giữ cụm. Mỗi quy tắc là một hàm `_reject_<lý_do>(f)` nhận `_ClusterFeatures` (các đặc trưng tính lười bằng `cached_property`, nên phần nặng như `get_text`/`find_tables` chỉ chạy khi có quy tắc cần) và tự nêu đủ điều kiện của mình (kể cả "không có raster", "không có chú thích hình"). Thêm quy tắc mới: viết hàm `_reject_...`, chèn vào đúng vị trí trong `_VECTOR_CLUSTER_RULES` (thứ tự quyết định lý do thắng), cập nhật `test_rule_order_is_unchanged` và thêm ca thử trong `tests\test_vector_rules.py`; nếu kết quả tách hình đổi có chủ đích, sinh lại golden và xem kỹ diff.
  - `image_ops.py`: render trang, cắt ảnh theo JSON, tối ưu ảnh, cùng các trần an toàn (`MAX_PDF_PAGES = 300`, `MAX_EXTRACTED_FIGURES = 1000`; các script `dev\` chấm sách dày truyền `max_pages=0, max_figures=0` vào `extract_images` / `render_pages` để bỏ giới hạn).
  - Bước 4 (đóng gói), tách theo trách nhiệm — `packager.py` → `reader_shell.py`, `html_qa.py`, `mathjax_guard.py`, `pdf_export.py`, `output_paths.py` (không có vòng phụ thuộc):
    - `packager.py`: điểm vào `embed-images` — nhúng ảnh Base64 rồi điều phối các module dưới.
    - `reader_shell.py`: gắn `tools\reader_shell.html` (CSS, thanh công cụ, script), lấy script tin cậy, tiêm CSP.
    - `html_qa.py`: Auto-QA — bộ quét DOM & bảo mật một lượt (`_QADOMScanner`, `run_html_qa_check`).
    - `mathjax_guard.py`: chốt chặn liên kết thời gian chạy cho MathJax (tiêm cấu hình `renderActions` và mã băm SHA-256 vào CSP để gỡ mọi `href` ngoài danh sách cho phép sau khi MathJax dựng công thức).
    - `pdf_export.py`: điểm vào `html-to-pdf` — xuất PDF bằng Edge/Chrome headless cô lập.
    - `output_paths.py`: làm sạch tên tệp đầu ra, đánh số `_2`/`_3`, dọn `work\` sau khi đã có đầu ra.
  - `transcript.py`: tìm PDF đính kèm mới nhất trong `transcript.jsonl` (Antigravity `-TranscriptPath`).
  - `manifest.py`: in bản rút gọn `manifest.json` ra stdout (chỉ dùng thư viện chuẩn, không import module nào khác của dự án — bộ tách hình không phụ thuộc bộ đóng gói).
  - `book_splitter\` (package): chia sách PDF tiêu chuẩn trong `input\` sang `book-split\<tên_sách>\` (3 tầng: Bookmark `get_toc()`, dò Mục lục in 1/2/3 cột & 2-up + căn chỉnh offset/tiêu đề DP, fallback tiêu đề; tự chia nhỏ chương `> 100` trang và kiểm tra bảo toàn 100% số trang). Phân tầng một chiều: `constants` (giới hạn an toàn, regex, chuẩn hóa chuỗi/La Mã) → `confinement` (khóa đường dẫn `input\`/`work\`/`book-split\`, `-PlanOut`, rút gọn stdout), `features` (phát hiện scan, `PageLabels`, đặc trưng trang), `bookmarks` (Tầng 0 lọc/làm phẳng cây Bookmark & nắn lệch trang), `printed_toc` (Tầng 1 dò mục lục in trực quan, liên kết `LINK_GOTO`, kiểm tra độ phủ/CMap) → `toc` (lớp tương thích re-export), `alignment` (offset từng đoạn + khớp mờ + DP 4 pha), `subsplit` (chia chương `> 100` trang) → `planner` (phân vùng đầu/cuối, gộp phần ngắn, kiểm tra 100% trang) → `actions` (`inspect_book`, `resolve_split`, `split_book`). `__init__.py` giữ nguyên các tên công khai cũ.
  - `path_guards.py`: kiểm tra an toàn đường dẫn (UNC, NTFS ADS, symlink/junction, tên thiết bị Windows), dọn `work\` an toàn.
- `tools\*.ps1` — wrapper PowerShell mỏng chuyển tiếp tham số vào exe; `tools\_path_guards.ps1` là tiện ích dùng chung.
- `tools\extract_assets\` — kết quả build (không đưa vào git; gói phát hành do CI build).
- Chỉ dẫn cho agent: `AGENTS.md`, `CLAUDE.md`, `.agents\skills\` (quy trình + SI dịch), `.agents\adapters\` (chi tiết riêng từng môi trường agent), `.claude\` (lối vào và quyền cho Claude Code).

## Build và test

```powershell
.\tools\build_extractor.ps1                 # build lại tools\extract_assets\extract_assets.exe
.\tests\run_tests.ps1 -IncludePython        # test PowerShell 5.1 + toàn bộ test Python
pwsh -NoProfile -File .\tests\run_tests.ps1 # test PowerShell 7
```

- **Build lại exe sau mọi thay đổi trong `tools\src\`** trước khi chạy test PowerShell: các wrapper và test PowerShell gọi exe, không gọi mã Python.
- Chạy nhanh riêng test Python: `$env:PYTHONUTF8='1'; python -m unittest discover -s tests -p "test_*.py"`.
- Các tệp test chỉ cần thư viện chuẩn (không cần PyMuPDF/Edge): `test_skill_contracts.py`, `test_pdf_export_resilience.py`, `test_clean_dir_scope.py`, `test_cli.py`, `test_eval_doclaynet.py`, `test_ab_judge.py`.
- Test chỉ ghi vào thư mục tạm của hệ thống, không ghi vào `work\` hay `output\` của dự án.
- CI (`.github\workflows\ci.yml`) chạy khi đổi `tools/**`, `tests/**`, `.agents/**` hoặc `AGENTS.md`; quy trình phát hành (`release.yml`) chạy khi đẩy tag `v*`.

## Đánh giá bộ tách hình trên DocLayNet

`dev\eval_doclaynet.py` chạy chính mã `figure_detector` (giống trong exe) trên PDF gốc nhúng trong **DocLayNet v1.2** (bản parquet trên Hugging Face, có cột `pdf`) và so với hộp `Picture` do người gán nhãn — chỉ lấy `doc_category = scientific_articles`. Cần Python hệ thống có thêm `pyarrow`; bộ dữ liệu (~37 GB) để ngoài repo, truyền đường dẫn qua `--data`.

```powershell
python -X utf8 dev\eval_doclaynet.py --data D:\PdfSamples --subset tune                       # đo trên tập hiệu chỉnh
python -X utf8 dev\eval_doclaynet.py --data D:\PdfSamples --subset tune --gallery 8              # + trang minh họa lỗi nặng
python -X utf8 dev\eval_doclaynet.py --data D:\PdfSamples --subset tune --limit 500 --overlays 20  # mẫu nhỏ + ảnh chồng trang lỗi
python -X utf8 dev\eval_doclaynet.py --data D:\PdfSamples --subset tune --disable-rule _reject_too_small  # đo đóng góp một quy tắc
```

- **Các tập:** `tune` = train trừ hold-out (xem lỗi, chỉnh quy tắc ở đây); `holdout` = ~20% **tài liệu** của train, chọn bằng hash cố định trong script — chỉ để đo, công cụ cấm `--overlays` trên tập này; `val`/`test` = bộ mà bộ phát hiện từng được hiệu chỉnh trước đây (không còn là thước đo khách quan).
- **Tọa độ:** hộp DocLayNet là `[x, y, w, h]` trên ảnh 1025×1025 bị kéo giãn → quy đổi riêng từng trục về kích thước trang thật.
- **Chỉ số chính — mức độ nghiêm trọng với bản dịch** (`severity`, không phụ thuộc cách gộp/tách panel; ảnh được xét đúng như khi xuất, tức đã nới lề 4 pt):
  - *Hình bị cắt thiếu* (`clipped`): chữ thuộc hình (nhãn trục, số chia, chú giải — lấy từ `pdf_cells` của hộp `Picture`) nằm ngoài mọi ảnh đã tách **và có mực thật ở đó** (render kiểm tra, vì `pdf_cells` đôi khi nằm trên chữ ẩn), hoặc > 10% diện tích hình bị cắt. Chia mức: `major` (≥ 3 ô chữ hoặc cắt diện tích) và `minor` (1–2 ô chữ, thường là nhãn panel); `minor` không tính là lỗi nặng. *Bỏ sót* (`missed`): phủ < 50%.
  - *Ảnh lấn chữ* (`intrusion`): ô chữ của nội dung được gán nhãn ngoài hình (Caption, Text, Formula, Table, Page-header…) lọt vào ảnh; *gộp lệch* (`bad_merge`): một ảnh bao nhiều hình **và** lấn chữ. Ảnh bao nhiều hình mà không lấn chữ là `merge_ok` — chấp nhận được.
- **Chỉ số phụ — khớp theo quy ước DocLayNet** (`matching`): khớp một-một; `strict` = IoU ≥ 0,5; `lenient` thêm trường hợp hộp phủ ≥ 90% hộp nhãn và không lớn quá 2 lần. Hộp không khớp được phân loại `missed`/`partial`/`split`/`merged`, `merge`/`fragment`/`fp_<lớp>`/`fp_unlabeled`. DocLayNet vẽ một `Picture` cho mỗi chú thích ở ~99% trường hợp, nên split/merge chủ yếu phản ánh cách gom panel — ít ảnh hưởng tới bản dịch.
- **Nhiễu nhãn:** DocLayNet có trang thiếu hoặc lệch nhãn; xem ảnh minh họa trước khi coi một nhóm lỗi là thật.
- **Đầu ra:** mặc định trong `%TEMP%\luka_doclaynet_eval\` — kết quả bộ phát hiện từng trang lưu đệm theo dấu vân tay mã nguồn (`pages\<fingerprint>.jsonl`, đổi mã là tự chạy lại); nhãn lưu đệm riêng (`ground_truth_v1.jsonl`) và việc chấm điểm luôn tính lại, nên đổi cách chấm không phải chạy lại bộ phát hiện. Mỗi lần chạy có `runs\<tên>\summary.json`, `worst_pages.json`, `overlays\` (`--overlays N`) và `gallery.html` (`--gallery N`: N ví dụ mỗi loại lỗi nặng, ảnh cắt sát vùng hình; chấm cam = chữ lọt vào ảnh, chấm xanh dương = chữ của hình bị cắt; kèm **ảnh xuất ra thực tế** để đối chiếu — ảnh chồng dễ gây hiểu lầm vì chữ bị cắt thường nằm sát ngay ngoài đường viền).
- **Quy trình cải tiến:** chọn một nhóm lỗi nặng trên `tune` → đọc mục liên quan trong `detector_rules.md` và số liệu DocLayNet (mục dưới) → sửa/thêm quy tắc → đo lại `tune` → kiểm tra `holdout` không tụt → chạy test, sinh lại golden nếu kết quả mẫu đổi có chủ đích và xem kỹ diff → **chấm mù trái/phải** (mục dưới) trước khi commit.
- **Giới hạn tốc độ:** ưu tiên chất lượng hơn tốc độ. Một thay đổi được chậm hơn nếu cho kết quả tốt hơn, miễn là bộ tách hình (đo bằng cột `seconds` của `pages\<fp>.jsonl`) vẫn nằm trong ba giới hạn:
  - trung bình ≤ 0,5 s/trang;
  - 99% số trang dưới 10 s;
  - không trang nào được phép chạy quá 30 s: quá ngưỡng thì bỏ các bước phân tích nặng và giữ kết quả đơn giản đã có.

  Mốc v1.1.14: trung bình 0,43 s, 99% dưới 5,4 s, trang chậm nhất 178 s. Mốc sau khi tối ưu các điểm nghẽn và thực thi giới hạn 30 s/trang (`DetectorConfig.max_page_seconds = 30.0`, đo bằng `time.monotonic`): trên toàn bộ 14.117 trang DocLayNet đạt trung bình ~0,42 s, 99% dưới 5,3 s, trang chậm nhất đo đơn luồng 26,15 s. `eval_doclaynet.py` chạy bộ tách hình **không** giới hạn thời gian, vì các worker song song làm chậm nhau (cả thời gian thực lẫn CPU) và giới hạn sẽ cắt nhầm trang; cột `pages_over_budget` trong báo cáo chỉ là cờ để đo lại đơn luồng.

### Số liệu thống kê DocLayNet dùng để chỉnh ngưỡng

Khi đặt hoặc đổi một ngưỡng của bộ tách hình (số từ, khoảng cách pt, độ rộng dòng…), tham khảo các số liệu thống kê dưới đây trước khi chọn con số. Đây là **tài liệu tham khảo quan trọng, không phải chân lý**: số liệu dựa trên các định nghĩa do chúng ta tự đặt (phần nhìn thấy, chuẩn nhãn…), một số bảng chỉ là xấp xỉ, và nhãn DocLayNet cũng có nhiễu. Một thay đổi **chỉ được thông qua** khi lượt kiểm tra cuối bằng `eval_doclaynet.py` trên toàn bộ DocLayNet (cả 4 tập, mọi trang, như mục trên) không tụt, kèm chấm mù A/B và kiểm tra trên sách — số liệu thống kê đẹp không thay được bước này. Tóm tắt có diễn giải ở [doclaynet_reference.md](doclaynet_reference.md); bảng đầy đủ ở `doclaynet\report_tune.md` (tập `tune`), `doclaynet\report_val_test.md`, các bản theo kiểu dàn trang `doclaynet\report_tune_*.md` và bản đọc trong cả bài gốc `doclaynet\report_tune_fulldoc.md`.

| Cần biết | `doclaynet_reference.md` | `report_tune.md` |
| :--- | :--- | :--- |
| Đặc điểm khối chữ theo loại: số từ, số dòng, độ rộng, cỡ chữ, tỷ lệ chữ thường/chữ số, khoảng trống giữa từ, điểm văn bản chính; các định nghĩa "đoạn văn" hiện có nhận đúng và nhầm bao nhiêu | §5 | §1 |
| Khung Picture so với khung gốc và phần nhìn thấy; lề trắng của ảnh raster và chữ đè lên lề | §2 | §2, §3 |
| Khoảng cách từ nhãn đến hình (trực tiếp và nối chuỗi), theo từng phía; chuẩn nhãn lọc chữ lạ đến đâu | §3, §4 | §2 |
| Chữ lạ đạt chuẩn nhãn ở gần hình và chốt nào chặn được | §14 | §12 |
| Khoảng cách chú thích trên/dưới hình; phân loại chú thích | §6, §12 | §5, §10 |
| Khe giữa các phần của một hình so với khe giữa hai hình | §7 | §6 |
| Dải ruy băng (nét bị clip cắt) | §8 | §4 |
| Đầu trang / chân trang | §9, §16 | §7, `fulldoc_heads.md` |
| Nhãn nằm giữa hình và chú thích; ảnh raster không chú thích | §10, §11 | §8, §9 |
| Vì sao dòng nhãn trượt `_label_lines` | §13 | §11 |
| Khác biệt theo kiểu dàn trang (hai cột, giãn dòng) | §15 | `report_tune_*.md` |

- Số liệu đo trên `tune`, đối chiếu trên `val`+`test`, không dùng `holdout`. Bài báo khoa học không đại diện cho mọi loại tài liệu: ngưỡng chọn từ DocLayNet vẫn phải kiểm tra trên sách trong `no-upload-dev\`.
- Trước khi sửa một luật, đọc mục tương ứng trong [detector_rules.md](detector_rules.md) để biết vì sao mã gốc làm như vậy; chỉnh dần từng luật, không viết lại. Sau khi sửa, cập nhật `detector_rules.md`; nếu số liệu đổi, chạy lại thống kê và cập nhật `doclaynet_reference.md`.
- Cách chạy lại các phép đo: §1 của `doclaynet_reference.md` (`doclaynet_facts.py` → `doclaynet_stats.py`; `doclaynet_fulldoc.py` cho các trang đọc trong cả bài gốc ở `no-upload-dev\arxiv-b*`). Chỉ công bố số liệu tổng hợp; dữ kiện thô (có chữ của trang) và ảnh cắt không đưa lên kho.

### Chấm mù trái/phải (A/B)

Chỉ số DocLayNet có thể đánh lừa: chẳng hạn `pdf_cells` nằm trên chữ ẩn, hay ảnh chồng che mất chữ bị cắt. Vì vậy mỗi thay đổi bộ tách hình còn được chấm bằng mắt. `dev\ab_judge.py` lấy các hình mà hai bản cho ảnh xuất ra khác nhau, xuất đúng ảnh exe sẽ ghi (lề 4 pt) và xáo ngẫu nhiên bên trái/phải. Kết quả là một trang HTML cục bộ. Người chấm chọn Trái/Phải/Như nhau/Cả hai tệ, rồi dán lại mã dạng `AB5:LREX…`.

```powershell
python -X utf8 dev\eval_doclaynet.py --data D:\PdfSamples --subset tune      # chạy cho cả bản cũ lẫn bản mới để có pages\<fp>.jsonl
python -X utf8 dev\ab_judge.py build --old <fp_cũ> --new <fp_mới> --n 50 --seed 5 --code AB5
python -X utf8 dev\ab_judge.py score AB5:LREX...
```

- Trang và khóa nằm ở `%TEMP%\luka_doclaynet_eval\ab\`. Chỉ lấy trang `tune`, **không bao giờ** lấy `holdout`. Trang chứa ảnh cắt từ bài báo của bên thứ ba, nên không đăng công khai.
- `score` giải mã bằng khóa, in số thắng/thua kèm sign test và khoảng tin cậy Wilson, liệt kê các hình "cũ tốt hơn"/"cả hai tệ" để xem lại. Lệnh cũng lưu đợt chấm (không kèm ảnh) vào `dev\ab_history\`. Đợt sau tự bỏ qua các tài liệu đã chấm (`--allow-repeat-docs` để tắt).
- Xem từng ca thua trước khi kết luận. Mỗi lần chỉ đổi một quy tắc: nhiều quy tắc cùng lúc dễ che lỗi của nhau (xem `dev\experiments\`).

## Đánh giá bộ chia sách (`book_splitter`)

`dev\eval_book_splitter.py` chấm trực tiếp `tools\src\book_splitter\` trên bộ sách PDF thật đặt cục bộ trong `no-upload-dev\book-pdf\` cùng nhãn Ground Truth Schema v1.1 (chuẩn NISO BITS + W3C EPUB 3 + ICDAR BSE, tách bạch hoàn toàn khỏi chính sách cắt của Luka-Loop qua lớp *Policy Projection*). Đặc tả đầy đủ ở [book_benchmark_spec.md](book_benchmark_spec.md), hướng dẫn trực quan ở [book_structure_guide.html](book_structure_guide.html), và số liệu tổng hợp theo mốc ở [book_splitter_quality_history.md](book_splitter_quality_history.md).

```powershell
python -X utf8 dev\lint_book_truth.py no-upload-dev\book-pdf\train\truth --pdf-dir no-upload-dev\book-pdf\train
python -X utf8 dev\eval_book_splitter.py --snapshot-out work-dev\book-pilot\train_snapshot.json
python -X utf8 dev\eval_book_splitter.py --compare work-dev\book-pilot\baseline.json
python -X utf8 dev\eval_book_splitter.py --truth-dir no-upload-dev\book-pdf\holdout\truth --pdf-dir no-upload-dev\book-pdf\holdout
```

- **Ba nhóm dữ liệu cục bộ:** `train\` (hiệu chỉnh và phân tích lỗi), `holdout\` (khóa cứng, chỉ chạy một lần sau khi chốt mã để đo khả năng tổng quát hóa — không soi chi tiết từng cuốn để tinh chỉnh ngược), và `exception-checking\` (mẫu vượt trần > 3.000 trang và mẫu đối kháng kiểm tra nhánh kích hoạt AI soi mục lục).
- **Quy tắc công bố:** PDF, nhãn JSON chi tiết và snapshot từng cuốn luôn nằm trong `no-upload-dev\` và `work-dev\`; khi cập nhật mã `book_splitter`, chỉ ghi số liệu tổng hợp vào [book_splitter_quality_history.md](book_splitter_quality_history.md).

## Quy ước

- **Xuống dòng & mã hóa:** LF và UTF-8 cho mọi tệp văn bản (`.gitattributes`, `.editorconfig`); riêng `.cmd`/`.bat` dùng CRLF. Khi sửa tệp, giữ nguyên kiểu xuống dòng của tệp.
- **Chỉ dẫn cho agent:**
  - `AGENTS.md` và `SKILL.md` viết trung lập theo hành động ("đọc trọn 1 lần", "mở xem song song", "ghi nối dần"), không ghi tên công cụ của một agent cụ thể.
  - Chi tiết riêng của Antigravity chỉ đặt trong `.agents\adapters\antigravity.md`; riêng Claude Code trong `.agents\adapters\claude-code.md`; riêng OpenCode trong `.agents\adapters\opencode.md`.
  - `.claude\skills\` chỉ là lối vào: phần frontmatter (`name`, `description`) phải giống hệt skill gốc trong `.agents\skills\`.
  - Lệnh mẫu trong tài liệu bắt đầu đúng dạng `powershell.exe -NoProfile -ExecutionPolicy Bypass -File 'tools\<script>.ps1'` để khớp quy tắc cho phép trong `.claude\settings.json`.
  - Sau mọi thay đổi ở các tệp này, chạy `test_skill_contracts.py`: test đối chiếu tham số, giá trị mặc định, dòng stdout, liên kết và kích thước tệp SI với mã thật.
- **Đổi dòng stdout của exe:** nếu `SKILL.md` dựa vào dòng đó, cập nhật `SKILL.md` cùng lúc (test đối chiếu sẽ báo nếu quên).
- **CHANGELOG:** ghi thay đổi vào mục `[Unreleased]`. Khi phát hành, đổi `[Unreleased]` thành số phiên bản, commit, rồi đẩy tag `vX.Y.Z` để CI build và đóng gói.
- **Lịch sử chất lượng:** bản phát hành nào đổi mã bộ tách hình (`tools/src/figure_detector/`, `tools/src/image_ops.py`) thì chạy `dev/eval_doclaynet.py` trên cả 4 tập và thêm một dòng vào [quality_history.md](quality_history.md) (cả hai bảng và bảng nguồn số liệu: commit, ngày, dấu vân tay). Bản đổi mã bộ chia sách (`tools/src/book_splitter/`) thì đo `dev/eval_book_splitter.py` trên `train` và `holdout` rồi cập nhật [book_splitter_quality_history.md](book_splitter_quality_history.md). Bản không đổi các mã trên thì gộp vào dòng của bản trước.
- **Commit:** tách theo chủ đề, tiêu đề tiếng Anh dạng `fix: …`, `feat: …`, `test: …`, `refactor: …`, `chore: …`, `docs: …`. Không commit `output\`, `work\`, `tools\extract_assets\`.
- **Ba thư mục phát triển:**
  - `dev\`: **chia sẻ công khai**, đưa lên GitHub toàn bộ, không thư mục con nào bị chặn. Chỉ đặt vào đây mã, tài liệu, bộ đề tự sinh và số liệu tổng hợp được phép công bố.
  - `work-dev\`: thư mục làm việc, chứa tệp tạm và kết quả chạy thử; không đưa lên GitHub.
  - `no-upload-dev\`: dữ liệu của bên thứ ba và tài liệu thương mại dùng để kiểm thử; **không bao giờ được đưa lên GitHub**, kể cả ảnh render, đoạn trích hay kết quả quét lấy từ chúng (những thứ đó để trong `work-dev\`; tài liệu công bố trong `dev\` chỉ ghi số liệu tổng hợp).

  `work-dev\` và `no-upload-dev\` được loại qua `.gitignore`; không dùng `git add -f` với chúng.
