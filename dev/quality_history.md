# Lịch sử chất lượng tách hình

Chất lượng của bộ tách hình (`extract_assets.exe`) qua từng bản phát hành, đo trên **14.117 trang khoa học của DocLayNet** (tune 9.881 · holdout 2.349 · val 944 · test 943; 5.259 hình có nhãn) bằng `dev/eval_doclaynet.py`. Mọi dòng được chấm lại bằng **cùng một bộ chấm** (bản hiện tại), nên các dòng so sánh trực tiếp được với nhau. Cách chạy và chi tiết bộ chấm: mục *Đánh giá bộ tách hình trên DocLayNet* trong [DEVELOPMENT.md](DEVELOPMENT.md).

## Cách tính

Mỗi hình có nhãn `Picture` của DocLayNet được so với các ảnh công cụ xuất ra (đã nới lề 4 pt, đúng như ảnh thật):

- **Bỏ sót:** các ảnh xuất ra phủ dưới 50% diện tích hình.
- **Bị cắt nặng:** từ 3 ô chữ của hình trở lên (nhãn trục, số chia, chú giải) nằm ngoài ảnh và có mực thật ở chỗ đó, hoặc hình bị cắt mất hơn 10% diện tích.
- **Bị cắt nhẹ:** chỉ 1–2 ô chữ nằm ngoài ảnh, thường là nhãn panel kiểu "(a)". Không tính là lỗi nặng.
- **Hình đúng:** hình không bị bỏ sót và không bị cắt, kể cả cắt nhẹ; nghĩa là ảnh xuất ra chứa trọn hình và đủ chữ của hình. Bốn cột *hình đúng + cắt nặng + cắt nhẹ + bỏ sót* cộng lại đúng 5.259 hình (vd v1.1.25: 4.682 + 362 + 114 + 101).
- **Ảnh dính chữ:** số ảnh xuất ra có chữ của nội dung khác (chú thích, đoạn văn, công thức, bảng, tiêu đề trang…) lọt vào. Đếm theo ảnh xuất ra, không theo hình có nhãn, nên không cộng vào 5.259.
- **Gộp lệch:** ảnh vừa bao nhiều hình vừa dính chữ (đã nằm trong cột *ảnh dính chữ*). Ảnh bao nhiều hình mà không dính chữ thì chấp nhận được.
- **Trang lỗi nặng:** trang có ít nhất một hình bị bỏ sót hoặc cắt nặng, hoặc một ảnh dính chữ.

Trang scan: cả tập chỉ có **1 trang** bị công cụ nhận là trang scan (thuộc tune, có 1 hình). Với trang scan, công cụ không tách hình mà để agent render cả trang, nên hình đó luôn bị tính là *bỏ sót* ở mọi bản; mức ảnh hưởng 1/5.259 hình, như nhau giữa các dòng.

Mỗi lần phát hành thêm một dòng. Các bản cùng mã tách hình (chỉ khác tài liệu, skill hay đóng gói) gộp chung một dòng. Bản trước v1.1.13 không được đo (cấu trúc mã cũ, công cụ đo chưa có).

## Tổng hợp 4 tập

| Bản | Hình đúng | Bị cắt nặng | Bị cắt nhẹ | Bỏ sót | Ảnh dính chữ | Gộp lệch | Trang lỗi nặng | F1 (IoU ≥ 0,5) ² | Giây/trang ¹ |
|---|---|---|---|---|---|---|---|---|---|
| v1.1.13 | 4.146 (78,8%) | 733 | 245 | 135 | 206 | 11 | 948 | 88,1% | 0,32 |
| v1.1.14 – v1.1.21 | 4.530 (86,1%) | 484 | 123 | 122 | 218 | 9 | 711 | 88,5% | 0,43 |
| v1.1.22 | 4.533 (86,2%) | 488 | 125 | 113 | 214 | 9 | 706 | 88,6% | 0,43 |
| v1.1.23 | 4.533 (86,2%) | 488 | 125 | 113 | 214 | 9 | 706 | 88,6% | 0,49 |
| v1.1.24 | 4.679 (89,0%) | 364 | 114 | 102 | 220 | 9 | 601 | 88,9% | 0,51 |
| v1.1.25 | 4.682 (89,0%) | 362 | 114 | 101 | 220 | 9 | 598 | 89,0% | 0,35 |
| v1.1.26 | 4.682 (89,0%) | 362 | 114 | 101 | 214 | 9 | 593 | 89,0% | 0,35 |
| v1.1.27 – v1.1.28 | 4.698 (89,3%) | 357 | 115 | 89 | 215 | 9 | 578 | 89,1% | 0,36 |
| v1.1.29 | 4.698 (89,3%) | 357 | 115 | 89 | 213 | 9 | 576 | 89,1% | 0,36 |
| v1.1.30 | 4.735 (90,0%) | 322 | 113 | 89 | 213 | 9 | 545 | 89,2% | 0,39 |
| v1.1.32 | 4.735 (90,0%) | 322 | 113 | 89 | 209 | 9 | 541 | 89,2% | 0,38 |
| v1.1.33 | 4.735 (90,0%) | 322 | 113 | 89 | 209 | 9 | 541 | 89,2% | 0,38 |
| v1.1.35 | 4.735 (90,0%) | 322 | 113 | 89 | 209 | 9 | 541 | 89,2% | 0,35 |
| v1.1.36 | 4.735 (90,0%) | 322 | 113 | 89 | 209 | 9 | 541 | 89,2% | 0,33 |
| v1.1.37 | 4.735 (90,0%) | 322 | 113 | 89 | 209 | 9 | 541 | 89,2% | 0,33 |
| v1.1.38 | 4.759 (90,5%) | 314 | 111 | 75 | 157 | 5 | 491 | 89,1% | 0,34 |
| v1.1.39 | 4.759 (90,5%) | 314 | 111 | 75 | 157 | 5 | 491 | 89,1% | 0,37 |
| v1.1.40 | 4.767 (90,6%) | 308 | 111 | 73 | 154 | 4 | 482 | 89,5% | 0,37 |
| v1.1.41 | 4.767 (90,6%) | 307 | 112 | 73 | 154 | 4 | 481 | 89,5% | 0,38 |
| v1.1.42 | 4.776 (90,8%) | 297 | 113 | 73 | 154 | 4 | 473 | 89,5% | 0,36 |
| v1.1.43 | 4.776 (90,8%) | 297 | 113 | 73 | 154 | 4 | 473 | 89,5% | 0,35 |
| v1.1.44 | 4.786 (91,0%) | 285 | 115 | 73 | 154 | 4 | 466 | 89,5% | 0,40 |
| v1.1.45 | 4.786 (91,0%) | 285 | 115 | 73 | 153 | 4 | 465 | 89,4% | 0,37 |
| v1.1.46 – v1.1.74 | 4.786 (91,0%) | 285 | 115 | 73 | 153 | 4 | 465 | 89,4% | 0,35 |

¹ **Tốc độ chỉ mang tính tương đối:** phụ thuộc cấu hình máy và điều kiện lúc đo (số tiến trình song song, máy có đang chạy việc khác không). Các lần đo v1.1.23 và v1.1.24 chạy khi máy đang bận việc khác. Đừng so tốc độ giữa các dòng như số liệu chính xác.

² **F1 theo quy ước so khớp của DocLayNet**, chỉ để tham khảo: một khung tách ra được tính là trúng khi trùng ít nhất 50% (IoU ≥ 0,5) với khung hình có nhãn, mỗi khung có nhãn chỉ ghép với một khung tách ra. Chỉ số chuẩn của DocLayNet là mAP, cần điểm tin cậy cho từng khung, mà công cụ không có, nên dùng F1 thay thế. Cột này không phân biệt hình bị cắt mất chữ hay không (IoU vẫn cao khi chỉ hụt một dòng nhãn), vì thế tăng chậm hơn nhiều so với *Hình đúng*.

## Theo từng tập (hình đúng · trang lỗi nặng)

| Bản | tune | holdout | val | test |
|---|---|---|---|---|
| v1.1.13 | 2.802 · 664 | 744 · 181 | 311 · 52 | 289 · 51 |
| v1.1.14 – v1.1.21 | 3.082 · 505 | 794 · 138 | 342 · 24 | 312 · 44 |
| v1.1.22 | 3.085 · 502 | 794 · 138 | 342 · 24 | 312 · 42 |
| v1.1.23 | 3.085 · 502 | 794 · 138 | 342 · 24 | 312 · 42 |
| v1.1.24 | 3.183 · 426 | 832 · 117 | 348 · 22 | 316 · 36 |
| v1.1.25 | 3.183 · 426 | 835 · 114 | 348 · 22 | 316 · 36 |
| v1.1.26 | 3.183 · 423 | 835 · 112 | 348 · 22 | 316 · 36 |
| v1.1.27 – v1.1.28 | 3.199 · 408 | 835 · 112 | 348 · 22 | 316 · 36 |
| v1.1.29 | 3.199 · 406 | 835 · 112 | 348 · 22 | 316 · 36 |
| v1.1.30 | 3.223 · 385 | 841 · 108 | 350 · 19 | 321 · 33 |
| v1.1.32 | 3.223 · 382 | 841 · 107 | 350 · 19 | 321 · 33 |
| v1.1.33 | 3.223 · 382 | 841 · 107 | 350 · 19 | 321 · 33 |
| v1.1.35 | 3.223 · 382 | 841 · 107 | 350 · 19 | 321 · 33 |
| v1.1.36 | 3.223 · 382 | 841 · 107 | 350 · 19 | 321 · 33 |
| v1.1.37 | 3.223 · 382 | 841 · 107 | 350 · 19 | 321 · 33 |
| v1.1.38 | 3.246 · 339 | 838 · 104 | 351 · 18 | 324 · 30 |
| v1.1.39 | 3.246 · 339 | 838 · 104 | 351 · 18 | 324 · 30 |
| v1.1.40 | 3.252 · 332 | 839 · 103 | 352 · 17 | 324 · 30 |
| v1.1.41 | 3.253 · 331 | 839 · 103 | 351 · 17 | 324 · 30 |
| v1.1.42 | 3.262 · 323 | 839 · 103 | 351 · 17 | 324 · 30 |
| v1.1.43 | 3.262 · 323 | 839 · 103 | 351 · 17 | 324 · 30 |
| v1.1.44 | 3.269 · 317 | 842 · 102 | 351 · 17 | 324 · 30 |
| v1.1.45 | 3.269 · 316 | 842 · 102 | 351 · 17 | 324 · 30 |
| v1.1.46 – v1.1.74 | 3.269 · 316 | 842 · 102 | 351 · 17 | 324 · 30 |

## Nguồn số liệu

| Bản | Commit | Ngày | Dấu vân tay bộ tách hình |
|---|---|---|---|
| v1.1.13 | `75ed129` | 2026-11-21 | `98b5395668dac5a6` |
| v1.1.14 – v1.1.21 | `f9f6a64 … cce9a53` | 2026-11-21 → 22 | `37db5525b514bdce` |
| v1.1.22 | `9dfd3d9` | 2026-11-22 | `6db9a28ce1f91666` |
| v1.1.23 | `7313092` | 2026-11-23 | `13561b2b28e39bf7` |
| v1.1.24 | `f2883a9` | 2026-11-24 | `42d47d183f852106` |
| v1.1.25 | `61c61d4` | 2026-11-24 | `e05cece7d0df4c2c` |
| v1.1.26 | `8d92c1a` | 2026-11-24 | `172519787d7789f6` |
| v1.1.27 – v1.1.28 | `b3b1347` | 2026-11-25 | `c412ca96d270a58f` |
| v1.1.29 | `a2d634e` | 2026-11-25 | `4e80451c3f26ec75` |
| v1.1.30 | `fc13ee4` | 2026-11-25 | `03569fac1d52d2c8` |
| v1.1.32 | `8eaf219` | 2026-11-25 | `f93752d20e01c2e5` |
| v1.1.33 | `e76e629` | 2026-11-25 | `c014588549449dac` |
| v1.1.35 | `10733f0` | 2026-11-26 | `7c6942f87111617c` |
| v1.1.36 | `06e2b2c` | 2026-11-26 | `c158fcf431179be1` |
| v1.1.37 | `3a54eca` | 2026-11-26 | `0db0eae46f031cda` |
| v1.1.38 | `672ca56` | 2026-11-26 | `dcbce6653ee25559` ³ |
| v1.1.39 | `00faebc` | 2026-11-26 | `71bd5b2cfc25a2c3` |
| v1.1.40 | `89d2bac` | 2026-11-26 | `0f52aa309044de46` |
| v1.1.41 | `224a08c` | 2026-11-26 | `f52e937b1caec27e` |
| v1.1.42 | `65c5bb1` | 2026-11-26 | `a8fb6141c044bba3` |
| v1.1.43 | `8f335cc` | 2026-11-27 | `2ca55b4ef382906f` |
| v1.1.44 | `f850900` | 2026-11-27 | `261b5e0bcbcb1575` |
| v1.1.45 | `9f8b26e` | 2026-11-27 | `002a3a9249299789` |
| v1.1.46 – v1.1.74 | `8361847` | 2026-11-27 | `71af53003726c4c8` |

Dấu vân tay là mã băm của `tools/src/figure_detector/*.py` và `tools/src/image_ops.py`; kết quả từng trang nằm trong `%TEMP%\luka_doclaynet_eval\pages\<dấu vân tay>.jsonl` (bộ đệm cục bộ, có thể bị xóa).

³ Số liệu v1.1.38 đo trên bản `cfcf1873e8b78184`: mã giống hệt từng ký tự với commit `672ca56`, chỉ khác ký tự xuống dòng (CRLF → LF trước khi commit), nên kết quả tách hình không đổi.

## Ghi chú theo bản

- **v1.1.14:** nhảy vọt so với v1.1.13 (+384 hình đúng, trang lỗi nặng 948 → 711). Đây không phải lần đầu dùng luật riêng (bộ tách đã có luật riêng từ v1.0.0, viết lại 6 pha ở v1.1.5, tinh chỉnh theo DocLayNet ở v1.1.7), mà là lần đầu có bộ chấm mức độ lỗi, nhờ đó sửa trúng hai lỗi phổ biến nhất: gắn nhãn trục theo từng dòng và cắt lề trắng của ảnh raster.
- **v1.1.23:** giống hệt v1.1.22 trên cả 14.117 trang. Bản này sửa lỗi dính tiêu đề chạy, mà mỗi trang DocLayNet là một tệp PDF một trang riêng, nên không có nhiều trang để nhận ra tiêu đề lặp lại; cải tiến được đo bằng `dev/header-pdf` (dính tiêu đề 18 → 0).
- **v1.1.24:** luật cứu mảnh vector quá nhỏ (+146 hình đúng).
- **v1.1.25:** giới hạn 30 giây/trang và tăng tốc các trang chậm; 7 trang đổi, đều tốt hơn. Đo không bật giới hạn thời gian.
- **v1.1.26:** bước gắn nhãn không vượt khe giữa hai cột chữ; 9 trang đổi (tune 6, holdout 3), đều tốt hơn: ảnh dính chữ 220 → 214, trang lỗi nặng 598 → 593.
- **v1.1.27:** bộ đếm đường cong tính cả đường gấp khúc gồm nhiều đoạn chéo li ti, nên biểu đồ đường không còn bị luật nhận bảng loại; 21 trang đổi (tune 20, holdout 1), bỏ sót 101 → 89; chấm mù AB7 bản mới thắng 14/14.
- **v1.1.29:** khe giữa hai cột tính cả khung hình và chú thích, nên tìm được khe bên cạnh cột chỉ có hình; 2 trang tune đổi, đều tốt hơn: ảnh dính chữ 215 → 213, trang lỗi nặng 578 → 576. (v1.1.28 chỉ đổi tài liệu, gộp vào dòng v1.1.27.)
- **v1.1.30:** nhãn nối với hình bằng một nét kẻ mảnh (đường dẫn nhãn, trục, đường mốc) được lấy trọn vào ảnh; 258 trang đổi, 41 trang tốt hơn theo điểm, 0 trang kém hơn: hình đúng 4.698 → 4.735, trang lỗi nặng 576 → 545; chấm mù AB8 bản mới thắng 31/32 cặp phân định. Chậm hơn khoảng 8% (0,36 → 0,39 giây/trang) vì dò nét kẻ trên mỗi trang.
- **v1.1.32:** bước gắn nhãn dừng ở mép cột chữ dóng hàng (≥ 3 đoạn văn cùng bắt đầu hoặc cùng kết thúc tại một x), nên hình ở một cột không lấy chữ của cột bên cạnh; 6 trang đổi (tune 5, holdout 1), 0 trang kém hơn: ảnh dính chữ 213 → 209, trang lỗi nặng 545 → 541. (v1.1.31 chỉ đổi CI, tài liệu và chú thích mã, không đổi kết quả tách hình.)
- **v1.1.33:** dải loại trừ nhãn ở đầu trang dừng ở tiêu đề chạy thấp nhất (khi tài liệu có tiêu đề chạy), và bản sửa lỗi thu nhỏ ảnh trong bộ nhớ đệm. DocLayNet chấm từng trang riêng, không có tiêu đề chạy, nên khung hình giống hệt v1.1.32 và số liệu không đổi. Hiệu quả đo trên 182 bài arXiv đầy đủ (trang lỗi nặng 132 → 129) và chấm mù AB9 (mới tốt hơn 21, cũ tốt hơn 1).
- **v1.1.35:** chú thích một–hai dòng nằm cạnh hình được nhận (ngưỡng chồng dọc `min(10 pt, 0,35 × chiều cao chú thích)`). DocLayNet không đổi trang nào nên số liệu giống hệt v1.1.33; hiệu quả đo trên sách Surgical Atlas: 6 trang tốt hơn, chú thích mồ côi 26 → 20. (v1.1.34 chỉ đổi tài liệu, không đổi kết quả tách hình.)
- **v1.1.36:** bỏ khung tràn mép trên/dưới trang nằm gọn trong dải 10% (ô số trang) trước bước gắn chú thích. DocLayNet không đổi trang nào nên số liệu giống hệt v1.1.35; trên sách Surgical Atlas hết 2 ảnh rác ô số trang (p213, p376).
- **v1.1.37:** chú thích của hình khác nằm trong khoảng trống giữa hai khung chặn việc gộp và việc lan chú thích. DocLayNet không đổi trang nào nên số liệu giống hệt v1.1.36; trên sách Surgical Atlas tách đúng 2 trang bị gộp hình (p157, p213).
- **v1.1.38:** khung mỗi nét vẽ vector được cắt theo vùng nhìn thấy (clip) của nó, nên phần nét bị che ("dải ruy băng") không còn kéo khung hình lấn sang chữ; bộ dò bảng vẫn dùng khung gốc. Trang lỗi nặng 541 → 491, ảnh dính chữ 209 → 157, bỏ sót 89 → 75; F1 giảm nhẹ vì hình nhiều ô trước đây gộp nhờ ruy băng nay tách thành từng ô (vẫn đủ ảnh). Chấm mù AB10: mới tốt hơn 10, cũ tốt hơn 2.
- **v1.1.39:** trang còn đúng một hình chưa có chú thích và đúng một chú thích chưa có hình thì ghép hai thứ với nhau (cách tối đa 150 pt, chú thích tối đa 10 dòng, không ghép khi chú thích nằm sát một hình đã có chú thích). Bước này chỉ gắn chú thích, không đổi khung, nên số liệu khung giống hệt v1.1.38. 162 trang có hình được gắn thêm chú thích (37 hình chuyển từ "ô bảng" sang "hình"); trong 162 ảnh mới có chú thích, 152 trùng khung một hình có nhãn. Trên sách Surgical Atlas chú thích mồ côi 21 → 11. Tốc độ đo khi máy đang chạy việc khác.
- **v1.1.40:** khối chữ thường nằm giữa hình và chú thích chỉ chặn việc ghép khi dài hơn 8 từ hoặc hơn 3 hàng thật (các dòng PDF chồng nhau theo chiều dọc tính là một hàng); tiêu đề bảng vẫn luôn chặn. Nhãn ngắn dưới ảnh không còn che chú thích, nên ít hình mồ côi mượn chú thích của hình bên cạnh rồi bị gộp. Mảnh vụn 542 → 514.
- **v1.1.41:** dòng gạch đầu dòng không còn bị gắn làm nhãn hình; chú thích kẹp giữa hai hình xếp chồng về hình trên khi hình dưới chỉ thắng sát nút và có chú thích riêng; bước cuối cho hình chưa có chú thích nhận chú thích của hình bên cạnh khi hình đó nhận được chú thích mồ côi còn lại. Trang lỗi nặng 482 → 481, mảnh vụn 514 → 511; 1 trang xấu đi vì dấu gạch trên đầu chữ trong nhãn trục bị coi là gạch đầu dòng. Trên sách Surgical Atlas chú thích mồ côi 10 → 8.
- **v1.1.42:** hàng số chia trên trục ngang hoặc hàng nhãn ngắn (số, hoặc từ tối đa 4 ký tự; dưới 25 từ; 1–2 hàng) nằm cách hình tối đa 5 pt không còn bị tính là đoạn văn, nên được gắn vào hình cùng tên trục bên dưới. Trang lỗi nặng 481 → 473, hình cắt nặng 307 → 297; 9 trang đổi, đều tốt hơn.
- **v1.1.43:** không đổi cách nhận hình. Mã tách hình chỉ thêm giới hạn an toàn (tối đa 300 trang và 1.000 hình mỗi PDF, kiểm tra kích thước mặt nạ `SMask` trước khi giải mã), nên mã nhận dạng đổi nhưng kết quả trùng khít v1.1.42 trên cả 14.117 trang.
- **v1.1.44:** lấy lại số trên trục được vẽ bằng ảnh nhỏ từng ký tự (PDF cũ): ảnh có cạnh dài tối đa 12 pt, cách khung hình tối đa 8 pt được kéo vào khung. 56 trang đổi; 10 hình chuyển từ bị cắt sang đúng, cắt nặng 297 → 285, không hình đúng nào bị hỏng; ảnh dính chữ giữ nguyên 154 (một ô chú thích thêm vào một ảnh vốn đã dính chữ ở tập holdout).
- **v1.1.45:** khung hình không được gộp hay nới lấn vào khối văn bản chính: khối chữ thường từ 13 từ trở lên đạt từ 70/100 điểm trên bảng 8 đặc điểm (bề rộng so với trang, số ký tự mỗi dòng, tỷ lệ từ viết thường, từ là chữ, chữ số, phông và cỡ chữ chính của trang, số từ; điểm học từ tập tune). 3 trang đổi: ảnh dính chữ 154 → 153, trang lỗi nặng 466 → 465; F1 giảm 0,0003 vì một hình bị gộp sai nay tách đôi. Trên sách: Surgical Atlas p248 hết gộp hai ảnh lấn cột chữ, Book of Proof 3 trang hết khung lấn chữ.
- **v1.1.46:** dải tìm chân trang lặp lại nới từ 10% lên 16% cuối trang (`BOTTOM_BAND`, bằng dải đầu trang). DocLayNet chạy từng trang riêng nên bước tìm đầu/chân trang lặp lại không chạy: cả 14.117 trang cho khung hình trùng hệt v1.1.45, mọi chỉ số không đổi (giây/trang chỉ khác do máy). Tác dụng đo trên 482 bài arXiv đầy đủ của tập tune: chân trang tìm thấy 86,7% → 98,6%, 1 trang đổi khung hình, không trang nào kém đi. (v1.1.47 và v1.1.49 – v1.1.74 chỉ đổi tài liệu/skill/demo, Auto-QA HTML, hạ tầng CI/kiểu tĩnh hoặc tính năng chia sách độc lập; v1.1.48 tái cấu trúc gom hàm kiểm tra đoạn văn trong bộ tách hình mà không đổi ngưỡng hay kết quả khung trên cả 14.117 trang DocLayNet.)
