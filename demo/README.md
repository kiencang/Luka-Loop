# Tài liệu Demo & Kiểm chứng Thủ công (`demo/`)

> [!NOTE]
> **Lưu ý về nguồn gốc tài liệu:** Các tệp PDF trong thư mục này (`Floral_Morphology_Demo.pdf`, `SI_Benchmark_Paper_Demo.pdf`, `Thermal_Battery_MPC_Paper_10p_Demo.pdf` và 4 tệp trong `demo/layout_benchmark/`) là **tài liệu demo mô phỏng do công nghệ AI lắp ráp** nhằm minh họa hình thức sách giáo trình, bài báo khoa học, báo cáo chính sách và slide kỹ thuật thực tế — **không phải ấn phẩm xuất bản gốc**. Riêng `Thermal_Battery_MPC_Paper_10p_Demo.pdf` và bộ 4 tệp trong `demo/layout_benchmark/` sử dụng các định luật, công thức giải tích, hằng số vật lý và trích dẫn kinh điển có thật trong sách giáo khoa và văn liệu bình duyệt để mô phỏng sát tài liệu kỹ thuật thực.
>
> Thư mục `demo/` dùng để **kiểm chứng thủ công với AI Agent** và **giới thiệu năng lực dịch thuật / bảo toàn thiết kế** của Luka-Loop, tách biệt hoàn toàn với bộ kiểm thử tự động trong [`tests/`](../tests/).

## Danh sách tệp trong thư mục

| Tệp | Mô tả |
| :--- | :--- |
| `Floral_Morphology_Demo.pdf` | Tài liệu mẫu 1 trang do AI tạo mô phỏng trang giáo trình thực vật học (*Floral Morphology, Symmetry Patterns, Pollination Mechanics, and Reproductive Anatomy*) kèm hình giải phẫu có chú thích nhãn. |
| `floral_morphology_symmetry_layout_vi.html` | Bản dịch HTML tiếng Việt mẫu (chế độ bảo toàn thiết kế `pdf-to-html-vi-layout`) xuất từ `Floral_Morphology_Demo.pdf`. |
| `demo-2.png` | Ảnh chụp đối chiếu bản gốc tiếng Anh và bản dịch tiếng Việt giữ bố cục dùng cho `README.md` ở gốc dự án. |
| `SI_Benchmark_Paper_Demo.pdf` | Bài báo khoa học giả lập 3 trang A4 do AI tạo (font serif, bố cục 2 cột, 3 hình — mỗi trang 1 hình) nhằm thử thách thủ công các quy tắc trong bộ System Instructions (`pdf-to-html-vi` và `pdf-to-html-vi-layout`). |
| `build_si_benchmark_pdf.py` | Script Python tạo lại `SI_Benchmark_Paper_Demo.pdf` (dùng khi cần tinh chỉnh hoặc bổ sung tình huống thử thách mới). |
| `Thermal_Battery_MPC_Paper_10p_Demo.pdf` | Bài báo khoa học mô phỏng 10 trang A4 (2 cột chuẩn IEEE, 6 tác giả Nhật–Trung–Hàn kèm chữ gốc CJK, 5 hình gồm 2 `vector` + 2 `raster` + 1 `hybrid`, 3 bảng gộp ô `rowspan`/`colspan` tới 10 cột, 14 phương trình đánh số, `Algorithm 1`, `Theorem 1`) dùng để kiểm chứng dịch tài liệu dài kết hợp bảng thuật ngữ lũy tiến `work\glossary.md`. |
| `build_thermal_battery_10p_demo.py` | Script Python tạo lại `Thermal_Battery_MPC_Paper_10p_Demo.pdf`. |
| `layout_benchmark/` | Bộ 4 tệp PDF chuẩn (born-digital, 17 trang tổng cộng) chuyên kiểm chứng thủ công năng lực **bảo toàn thiết kế & bố cục** của chế độ `pdf-to-html-vi-layout` (xem chi tiết bên dưới). |
| `layout_benchmark/src/` | Bộ script Python (`build_all.py`, `common.py`, `doc01_ieee.py`–`doc04_landscape.py`) tạo lại đồng loạt 4 tệp PDF trong `layout_benchmark/`. |

## Các tình huống kiểm chứng trong `SI_Benchmark_Paper_Demo.pdf`

- **Hình ảnh & `<figcaption>` (1 hình/trang, phủ đủ cả 3 loại `source`):**
  - *Trang 1:* Biểu đồ 2 đường cong + vùng 95% CI (Nhóm B — `raster`), có chú thích đầy đủ (> 50 từ) và nhãn tiếng Anh để kiểm tra lấy toàn văn chú thích + dòng `fig-labels`.
  - *Trang 2:* Sơ đồ luồng 4 khối (Nhóm A — `vector`, `7` nét) có số thập phân (`α = 0.05`, `λ = 0.025`, `1.25 s`, `0.8 ms`) để kiểm tra dựng lại bằng HTML/CSS và đổi dấu `,` thập phân.
  - *Trang 3:* Bản đồ nhiệt sai số dư có khung/mũi tên chú thích vector đè lên ảnh bitmap (Nhóm B — `hybrid`, `7` nét) và **không có chú thích gốc** để kiểm tra giữ nguyên PNG Nhóm B, vẫn thêm `<figcaption>` chỉ chứa `fig-labels` mà không tự bịa số hình/chú thích.
- **Dịch thuật học thuật & định dạng số liệu:** thang mức khẳng định, rào đón (*hedging*), tương quan vs nhân quả, ý nghĩa thống kê vs độ lớn thực tế, điểm phần trăm vs `%`, biên logic (`no evidence of`, `not all`, `if and only if`, `necessary` vs `sufficient`); quy đổi đơn vị Imperial → Metric chuẩn độ chi tiết (`5 lbs`, `5.25 lbs`, `10 inches`, `1.250 inches`, `77°F`, `68.5°F`), ngoại lệ thương mại (`27-inch monitor`), khoảng tin cậy `[0,42; 0,89]` và tọa độ `(1,5; 2,8)`.
- **Bố cục, công thức, bảng & in PDF:** 2 cột liên tục, câu vắt trang Trang 1 → 2 (đuôi ngắn) và Trang 2 → 3 (đuôi dài, không chèn `...`), hộp định lý (`Theorem 1` + `■`), công thức toán (`0 < α < 0.05`, ma trận, `\mathbb{R}`, `\boxed{...}`, `\text{...}`), tên lệnh `\url` trong văn xuôi, khối code Python (`pre code`), bảng học thuật 8 cột hẹp có đơn vị Imperial và chú thích quy đổi dưới bảng, tên tiếng Nhật (`.cjk` kèm `lang="ja"`), `running header`, `footnotes` và mục `References` kèm DOI/URL.

## Tạo lại các tệp PDF demo khi cần tinh chỉnh

Yêu cầu Python 3.12+ (đã cài `matplotlib`, `numpy`, `pymupdf`) cùng Chrome hoặc Edge trên máy:

```powershell
# Tạo lại bài báo kiểm chứng SI 3 trang
python demo/build_si_benchmark_pdf.py

# Tạo lại bài báo khoa học mô phỏng 10 trang (2 cột, 5 hình, CJK, bảng 10 cột)
python demo/build_thermal_battery_10p_demo.py

# Tạo lại đồng loạt 4 tệp PDF đánh giá bố cục trong demo/layout_benchmark/
python demo/layout_benchmark/src/build_all.py
```

## Bộ 4 tệp kiểm chứng bố cục (`demo/layout_benchmark/`)

Bộ kiểm chứng này tập trung đánh giá **khả năng tái tạo bố cục, đồ họa và typographic hierarchy** trên các mẫu tài liệu phổ biến trong thực tế (không kiểm tra trang scan). Cả 4 tệp đều đi qua `tools\extract_pdf_assets.ps1` sạch (không trích xuất nhầm nền/thẻ KPI) và phủ đủ cả 4 loại tài sản đồ họa (`raster`, `vector`, `hybrid`, `table_cell`):

| Tệp PDF | Khổ / Số trang | Hình ảnh (`manifest.json`) | Thử thách thiết kế trọng tâm |
| :--- | :--- | :--- | :--- |
| `01_ieee_2col_signal_processing_5p.pdf` | A4 dọc · 5 trang | 3 hình: Tr.2 `raster` (3-panel a/b/c), Tr.3 `vector` (sơ đồ DF-II-T, 10 nét), Tr.4 `hybrid` (mặt biên độ `z`-plane + vòng tròn đơn vị/chú thích vector, 7 nét) | Bài báo IEEE 2 cột chuẩn: tiêu đề/abstract toàn trang xen kẽ 2 cột, công thức đánh số `(1)`–`(7)`, hộp `Algorithm 1` đánh số dòng nằm gọn 1 cột, hình vắt toàn chiều ngang, bảng **Table I** 9 cột gộp ô (`rowspan`/`colspan`) tách vắt sang Trang 4 (`TABLE I (continued)`), bảng ký hiệu 2 cột và `References` 2 cột. |
| `02_textbook_margin_heat_transfer_4p.pdf` | A4 dọc · 4 trang | 7 hình: Tr.1 `vector` (mạch nhiệt lề phải, 4 nét), Tr.2 `hybrid` (đồ thị dẫn nhiệt quá độ + callout vector, 5 nét), Tr.3 4 ảnh `raster` (`table_cell` trong Table 4.1) + 1 `raster` (Fig. 4.3) | Chương sách giáo khoa bố cục **lề bất đối xứng 66/30** (cột chính + chú thích lề phải), khung `Learning Objectives`, 4 hộp sư phạm phân mã màu (`Definition`, `Worked Example`, `Engineering Caution`, `Key Takeaway`), bảng có ảnh minh họa nhỏ (`table_cell`) kèm công thức, khối tóm tắt 2 cột và bài tập lồng danh sách `1. / a. b. c.`. |
| `03_policy_report_energy_storage_4p.pdf` | A4 dọc · 4 trang | 3 hình: Tr.1 `vector` (biểu đồ dải hiệu suất AC, 10 nét), Tr.2 `hybrid` (miền công suất–thời lượng log-log + đường phân vùng vector, 4 nét), Tr.4 `raster` (biểu đồ cột chồng tổn thất nạp) | Báo cáo kỹ thuật–chính sách hiện đại: banner tối màu có `pill` nhãn, dải **4 thẻ KPI** ngang hàng, bố cục 60/36 kèm hộp `Technical Spotlight` nền tối và `pull-quote` serif nghiêng, dải 3 thẻ kịch bản, ma trận so sánh có huy hiệu trạng thái (`High`/`Medium`/`Low`), lưới 4 trụ cột đánh số `01–04`. |
| `04_landscape_deck_ml_inference_4p.pdf` | **A4 ngang** · 4 trang | 5 hình: Slide 1 `vector` (cấu trúc bit IEEE-754, 18 nét), Slide 2 `vector` (luồng decode Transformer, 11 nét), Slide 4: 2 `raster` + 1 `hybrid` (Roofline, 7 nét) xếp 3 cột ngang | Bộ slide kỹ thuật **khổ ngang (`297mm × 210mm`)**: kiểm tra giữ đúng `@page { size: A4 landscape; }` và tỷ lệ ngang, Slide 1 chia đôi 60/40 nền tối–sáng, Slide 2 chia 54/43 sơ đồ–thẻ takeaway, Slide 3 bảng 9 cột dày có ô tô màu `best`/`warn`, Slide 4 dàn **3 thẻ biểu đồ bằng chiều cao** trên 1 hàng kèm dải tóm tắt nền tối 3 cột. |
