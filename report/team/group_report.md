# Báo cáo nhóm Day 22 OMS — NhomABCDE (K5-L2A, ca sáng `class-a`)

## Seat map và bộ dữ liệu

- **Ca và gói dữ liệu**: Lớp `K5-L2A`, ca sáng (`class-a`), mã gói đề `class-a-student` (`class-a-student.zip`), kích thước ảnh chuẩn `960×640`. Manifest [qc/pack_manifest.jsonl](../../qc/pack_manifest.jsonl) xác nhận đúng 20 ảnh bài làm `d22_wa01.jpg`–`d22_wa20.jpg` (`split=work`, tiền tố `d22_wa`).
- **Seat map**: Áp dụng [config/seat_maps/zoe_rear.json](../../config/seat_maps/zoe_rear.json) (`seat_map_id=zoe_rear_v1`, camera hàng ghế sau Renault Zoe `sviro_zoe_rear`):
  - `S1` (ghế lái) và `S2` (ghế phụ hàng trước): `not_present` — tuyệt đối không gán.
  - `S3` (trái ảnh), `S4` (giữa băng sau), `S5` (phải ảnh): `observable` — gán dựa vào vị trí **hông** đặt trên bệ ghế (không suy theo đầu hoặc tay nghiêng). Trong tập 20 ảnh này ghế `S4` đều trống.
- **Phạm vi gán nhãn & kiểm chéo**:
  - `d22_wa01.jpg`–`d22_wa10.jpg` (`prelabel=none`): gán mới từ ảnh trống (Quý phụ trách `w01–w05`, Vinh phụ trách `w06–w10`).
  - `d22_wa11.jpg`–`d22_wa20.jpg` (`prelabel=noisy`): sửa toàn bộ box và thuộc tính từ `data/prelabels/work_noisy.xml` theo ảnh gốc (Tiến phụ trách).
  - **Pose 17 (8 ảnh `pose_required=true`)**: `d22_wa01`, `d22_wa03`, `d22_wa04`, `d22_wa05` (Job 1 — Quý) và `d22_wa08`, `d22_wa09`, `d22_wa13`, `d22_wa20` (Job 2 — Vinh), sử dụng quy ước ID 1–17 theo **phía ảnh 1-based** (1 = mũi, chẵn 2–16 = phải ảnh, lẻ 3–17 = trái ảnh).
  - **Gán độc lập lần 2 (Double-blind)**: Phong gán lại độc lập từ ảnh trên 5 ảnh OMS (`w08`, `w11`, `w13`, `w15`, `w17`) và 3 ảnh Pose 17 (`w08`, `w13`, `w20`) để Khoa đối chiếu review.
  - **Calibration CP1**: 4 ảnh `d22_c01.jpg`–`d22_c04.jpg` phục vụ thống nhất nhãn toàn nhóm và được giữ cục bộ, không đưa vào `exports/`.
- **Nguồn và giấy phép**: Dữ liệu SVIRO / DFKI (`capture_kind=synthetic`, ảnh RGB tổng hợp cabin Renault Zoe), giấy phép **CC BY-NC-SA 4.0** (chi tiết tại [data/licenses/SVIRO.md](../../data/licenses/SVIRO.md) và [docs/DATA_USAGE.md](../../docs/DATA_USAGE.md)). Nhóm ghi công SVIRO / DFKI, không sử dụng thương mại và giữ nguyên ảnh JPEG lớp, file ZIP CVAT và prelabel trên máy lab (không commit lên GitHub).

## Before/after và ca khó

### 1. Sửa lỗi Prelabel (`work_noisy.xml` → `exports/before/oms.xml`)

Chạy checker trên `data/prelabels/work_noisy.xml` (`w11`–`w20`) ghi nhận `10` ảnh, `19` box, **`3 ERROR`** và **`1 REVIEW`**; ngoài ra còn hàng loạt lỗi trực quan nguy hiểm nếu không sửa sẽ dẫn đến **Rework**:

| Ảnh | Lỗi trong `work_noisy.xml` | Cách đã sửa vào bản nhóm | Kiểm chứng |
|---|---|---|---|
| `d22_wa11.jpg` | `E_SEAT_LAYOUT` (`seat=S1` bên trái); thiếu `person` ở `S5`; `belt=unknown` | Đổi `S1→S3` (`865da63d190cf090-b1`), vẽ `person` `S5` (`865da63d190cf090-b2`), đặt `belt=not_fastened` | Khớp Phong IoU `0.9515` / `0.9894` |
| `d22_wa12.jpg` | `E_SCHEMA` thiếu `belt` ở `S3`; thùng carton `S5` gán nhầm thành `person` (`belt=fastened`) | Bổ sung `belt=unknown` cho `S3` (`aa8c7f45444d6f79-b2`, ngực tối); đổi `S5` sang `item` (`aa8c7f45444d6f79-b1`) | Tăng sáng xác nhận rõ thùng carton |
| `d22_wa13.jpg` | Thiếu hoàn toàn `person` (trẻ yếm xanh) trên `child_seat` `S3` | Vẽ `person` `S3` (`a227a59d85cedf62-b3`, `[118,384,321,639]`, `age=child`, `can_review=true`, `occ=1`) | Khớp Phong IoU `0.9891`, đồng bộ Pose `S3` |
| `d22_wa14.jpg` | `R_DUP_SEAT` 2 box `person` đè khít trên `S3`; `belt=unknown` | Xóa box trùng bên trong, giữ `16596c5ce08d9d01-b1` (`[0,81,424,639]`), `belt=not_fastened` | 0 `R_DUP_SEAT` |
| `d22_wa15.jpg` | Trẻ `S5` bị gán nhầm `age=adult` (`can_review=false`); thiếu `child_seat` `S5`; `S3` `belt=unknown` | Sửa `S5` (`74ee075b719f8332-b3`) sang `age=child`, `can_review=true`, `belt=not_fastened`; vẽ `child_seat` `S5` (`-b2`); `S3` `belt=not_fastened` | Tránh lỗi Rework gán nhầm tuổi trẻ; khớp Phong IoU `0.9863` / `0.9332` |
| `d22_wa16.jpg` | Túi xách đen vùng tối `S3` bị gán nhầm `person` (`belt=fastened`) | Đổi `S3` (`733b1d15820c5582-b2`) sang `item` `seat=S3`, giữ `child_seat` trống `S5` (`-b1`) | Shadow-lift thấy rõ 2 quai túi da |
| `d22_wa17.jpg` | Thiếu hoàn toàn `person` trẻ `S3` (chỉ có 2 `child_seat`) | Vẽ `person` `S3` (`1de5b86e08166adf-b3`, `age=child`, `belt=not_fastened`, `can_review=true`) | Reviewer nới `xtl: 123→114` ở bản `after` |
| `d22_wa18.jpg` | Thiếu hoàn toàn `person` trẻ sơ sinh `S3` trong vùng tối | Vẽ `person` `S3` (`a9386ad6dd959ee4-b2`, `age=child`, `belt=unknown`, `can_review=true`) | Vùng ngực tối & tay che → `unknown` |
| `d22_wa19.jpg` | `E_SCHEMA` thiếu `belt` ở `S5`; ba lô đỏ `S3` gán nhầm `person` (`belt=fastened`) | Đặt `S5` `belt=not_fastened` (`d040befb22eec86a-b2`, quai quần yếm xanh); đổi `S3` sang `item` (`-b1`) | Phân biệt rõ quần yếm vs dây an toàn |
| `d22_wa20.jpg` | Thiếu hoàn toàn `person` trẻ `S5` (chỉ có 2 `child_seat`) | Vẽ `person` `S5` (`693a2f20979fcd5f-b3`, `[606,229,859,553]`, `age=child`, `belt=not_fastened`, `can_review=true`) | Đồng bộ Pose `S5` |

### 2. Tổng hợp `exports/before` → `exports/after` (`reports/compare`)

Kết quả `oms_lab compare --before reports/before --after reports/after --out reports/compare` (`reports/compare/compare.json`):

| Chỉ số | `reports/before` | `reports/after` | Ghi chú |
|---|---:|---:|---|
| Số ảnh OMS / Pose | 20 / 8 | 20 / 8 | Khớp 100% `qc/pack_manifest.jsonl` |
| Tổng số box OMS | 41 | 41 | `20 person` (`12 adult`, `8 child`), `15 child_seat`, `6 item` |
| Tổng số skeleton Pose 17 | 9 | 9 | Khớp 100% `(image, seat)` với `person` trong OMS |
| `ERROR` | **0** | **0** | Sạch `E_SCHEMA`, `E_BBOX`, `E_SEAT_LAYOUT`, `E_POSE_IDS`, `E_POSE_GEOM` |
| `REVIEW` | **9** | **9** | `8 R_PENDING` (8 trẻ bật `can_review=true`) + `1 R_SCOPE` (`d22_wa03.jpg` `S3`) |

Mặc dù tổng số lượng `41` box và `9` skeleton giữ nguyên (do Job 1 của Quý đã qua 2 vòng kiểm mù đạt `mean IoU 0.9799`, và Job 3–4 của Tiến đã khử hết lỗi `work_noisy.xml`), quá trình review `before → after` đã xử lý các chỉnh sửa định lượng quan trọng ở cả OMS và Pose 17:
- **OMS (`exports/before/oms.xml` → `exports/after/oms.xml`)**:
  1. `d22_wa08.jpg` `person` `S3` (`2e0451039b057f52-b1`): đổi `belt` từ `unknown → not_fastened` (khớp Phong; ngực áo sọc sáng rõ không có dây chéo, dây đỏ treo sau ghế).
  2. `d22_wa17.jpg` `person` `S3` (`1de5b86e08166adf-b3`): mở rộng `xtl` từ `123.00 → 114.00` (`[114, 236, 365, 584]`) để ôm trọn mũi ủng đen bên trái thay vì cắt 9 px (IoU với `before` = `0.964`, với Phong = `0.9007`).
- **Pose 17 (`exports/before/pose.xml` → `exports/after/pose.xml`)**:
  - Tinh chỉnh 6/9 skeleton: `d22_wa01.jpg` `S3` (đồng tử `#2, #3`), `d22_wa03.jpg` `S5` (mũi `#1` và mắt `#2, #3`), `d22_wa08.jpg` `S3` (`#17` cổ chân giảm lệch `22.2 px` về `(157,507)`, sửa `#1/#2` sang `visible`, `#3` sang `occluded`, `#13` sang `visible`, `#14` thêm `9.8 px`), `d22_wa08.jpg` `S5` (`#9` khuỷu sửa `21.8 px` về `(550,412)`, vai `#6/#7` sửa `14.9/13.3 px`, `#12/#13` sang `visible`), `d22_wa13.jpg` `S3` (`#17` cổ chân sửa `19.1 px` về `(164,606)`, `#15` gối `10.8 px`, `#13` sang `visible`), `d22_wa20.jpg` `S5` (`#14` gối kéo lên đúng xương bánh chè `32.8 px` `(758,456)→(738,430)`, vai `#7` `16.5 px`, gối `#15` `12.5 px`, cổ chân `#16/#17` `15.7/11.7 px`, `#12` sang `visible`).
  - Nhờ đó, khi đối chiếu với bản Pose độc lập của Phong trên `wa08, wa13, wa20`, tỷ lệ đồng thuận trạng thái tăng từ **`0.8382 → 0.9559`**, sai lệch trung bình/tối đa toàn điểm giảm từ **`10.24 / 33.64 px → 2.27 / 10.21 px`** (riêng cặp cùng `visible`: **`9.24 / 33.64 px → 2.13 / 6.34 px`**).

### 3. Đối chiếu bản độc lập của Phong (`work/phong_diff/diff_report.md`)

1. **OMS (5 ảnh: `wa08, wa11, wa13, wa15, wa17` — 14/14 box khớp, 0 thiếu/thừa)**:
   - `mean IoU = 0.9347`, `min IoU = 0.7841`, đạt ngưỡng rubric (`≥ 0.85`): **12/14** box; đồng thuận `100%` ở `label`, `seat`, `age`, `can_review`.
   - **9 khác biệt `occluded`**: Phong để `occluded=0` trên toàn bộ 14 box; Reviewer giữ `occluded=1` cho 9 box chạm/bị cắt bởi biên khung `960×640` (`wa08` `S5` person & `S3` child_seat, `wa11` `S3/S5` person, `wa13` `S3` person & child_seat, `wa15` `S3` person, `wa17` `S3/S5` child_seat) để thống nhất với chuẩn `demo/checkpoints/D3_corrected.xml`.
   - **Bất đồng `belt` còn lại (`d22_wa13.jpg` `S3`, `a227a59d85cedf62-b3`)**: Primary giữ `unknown` vì trên ảnh gốc chưa tăng sáng, vùng ngực áo trẻ `S3` chìm sâu trong bóng tối không thấy dây; Phong gán `not_fastened` sau khi quan sát kỹ hơn. Reviewer giữ bảo thủ `unknown` theo ảnh gốc và ghi nhận phát hiện của Phong trong `qc/review_log.csv` để Coach đối chiếu.
   - **2 cặp IoU < 0.85**:
     - `d22_wa08.jpg` `child_seat` `S3` (`2e0451039b057f52-b2`, IoU `0.8137`): giữ Primary `[136, 211, 403, 639]` (`occluded=1`); Phong `[86.31, 213.97, 407.66, 631.38]` mở quá rộng sang trái sang mũi giày trẻ và dừng hụt đáy ở `631.38`.
     - `d22_wa13.jpg` `item` `S5` (`a227a59d85cedf62-b1`, IoU `0.7841`): giữ Primary `[577, 312, 821, 524]`; phóng đại tăng sáng `3.5×/8×` xác nhận đáy túi hồng dừng ở `y=524` (dưới `524` là bóng đổ trên đệm ca-rô; Phong kéo xuống `y=572.95` dư `49 px`). Đồng thời ghi nhận có bóng vật tối mờ phía sau bên trái túi `S5` (`x=495..580, y=330..455`) nhưng không tự ý bịa box `S4`.
2. **Pose 17 (3 ảnh: `wa08, wa13, wa20` — 4/4 skeleton khớp, 0 thiếu/thừa)**:
   - Đồng thuận trạng thái **`65/68` (`0.9559`)**, `mean dist = 2.27 px`, `both-visible mean = 2.13 px`, `both-visible max = 6.34 px`.
   - `d22_wa08.jpg` `S3` (`2e0451039b057f52-p1`): `#1` mũi lệch `6.25 px` (giữ `(270,336)` đúng chóp mũi), `#9` khuỷu trái ảnh (Primary `visible` tại `(231,392)` vs Phong `occluded` tại `(230.64,392.34)` — khoảng cách chỉ `0.5 px`, giữ `visible` theo overlay).
   - `d22_wa08.jpg` `S5` (`2e0451039b057f52-p2`): `#13` hông lệch `6.34 px` (giữ `(628,478)`), `#14` & `#15` gối Primary giữ `outside` (vì khớp gối rơi dưới mép `y=640`, không chấp nhận tọa độ đoán giữa đùi `y=631..633` của Phong).
   - `d22_wa13.jpg` `S3` (`a227a59d85cedf62-p1`): đồng thuận trạng thái `17/17`, chỉ `#10` cổ tay lệch `5.02 px` (giữ `(278,527)`).
   - `d22_wa20.jpg` `S5` (`693a2f20979fcd5f-p1`): đồng thuận trạng thái `17/17`, `mean dist = 1.44 px`, `max = 3.25 px`, 0 cảnh báo.

### 4. Ca khó & bằng chứng Pose `UNCERTAIN_SCOPE`

- **Ca `UNCERTAIN_SCOPE` #1 — `d22_wa03.jpg` `S3` (`9a8d59567e9aa209-p1` / box `9a8d59567e9aa209-b1`)**: Hành khách người lớn ngồi ở `S3` nhưng gập nghiêng sâu về phía cửa trái ảnh. Kết quả kiểm tra bằng mắt trên ảnh và overlay: chỉ nhìn thấy trực tiếp **5 điểm `visible`** (`#6` vai phải ảnh `(228,340)`, `#8` khuỷu phải ảnh `(220,608)`, `#10` cổ tay phải `(28,578)`, `#11` cổ tay trái `(175,468)`, `#12` hông phải `(358,462)`), **8 điểm `occluded`** gồm cụm đầu `#1–#5`, vai trái `#7`, khuỷu trái `#9`, hông trái `#13` và **4 điểm `outside`** (`#14–#17` dưới mép khung). Do có mốc đầu `occluded` nhưng `< 6` điểm `visible`, hệ thống gán `UNCERTAIN_SCOPE` và phát cảnh báo `R_SCOPE` (`REVIEW`). Theo `docs/GUIDELINE.md` và `docs/DECISIONS.md`, nhóm giữ nguyên box OMS `9a8d59567e9aa209-b1` và giữ skeleton trong `pose.xml` kèm bằng chứng cho Coach.
- **Ca `UNCERTAIN_SCOPE` #2 — `d22_wa09.jpg` `S5` (box `bfbfd55b1e3ce714-b2`, `0` skeleton trong `pose.xml`)**: Đối chiếu ảnh gốc và bản tăng sáng shadow-lift cho thấy người lớn ở `S5` nghiêng hẳn ra ngoài mép phải khung hình: chỉ thấy một phần tai trái ảnh `#5`, hai vai `#6/#7`, khuỷu trái `#9` và cổ tay trái `#11` sát mép (`< 6` điểm `visible`, không quan sát thấy mũi/mắt, toàn bộ thân dưới `#14–#17` ngoài khung). Nhóm không đặt tọa độ giả để ép đủ `6` điểm, giữ nguyên box OMS `bfbfd55b1e3ce714-b2`, giữ ảnh `d22_wa09.jpg` trong danh sách 8 ảnh của `exports/after/pose.xml` với 0 skeleton và ghi rõ lý do `UNCERTAIN_SCOPE` trong `qc/review_log.csv`.
- **Các ca tối & biên sáng đáng chú ý khác**:
  - `d22_wa05.jpg` `S3` (`ccd364e53932983f-b1`, `-p1`): cabin rất tối, trẻ sơ sinh nằm ngược chiều trong ghế nôi `S3` được xác nhận qua shadow-lift là người render SVIRO (không phải búp bê), đạt vừa đúng ngưỡng tối thiểu **`IN_SCOPE` với 6 điểm `visible`** (`#12–#17` từ hông đến cổ chân mang tất ở góc trên-phải nôi), 7 điểm `occluded` (`#1–#7`) và 4 điểm `outside` (`#8–#11` chìm hoàn toàn trong vùng bóng tối RGB `0–3`).
  - `d22_wa04.jpg` `S3` (`7fceb871ac636a18-p1`): ở vòng 1 của Job 1, hai gối `#14, #15` bị đặt cao lên đùi (lệch `33.5 px`) và khuỷu `#8` tụt thấp hơn cổ tay `#10`; ở vòng 2 đã đưa về đúng xương bánh chè (`14=(259,502)`, `15=(165,492)`) và tay phải (`6=(302,360)`, `8=(318,406)`, `10=(305,412)`), hạ sai lệch kiểm mù còn trung bình `4.4 px`.
  - `d22_wa10.jpg` `S5` (`97140d707cb88cbb-b2`): ba lô tối bên phải được kiểm chứng bằng phép tăng sáng tuyến tính `3.5×`, xác nhận box `[570,381,761,567]` ôm sát, không sót người.
  - `d22_wa02.jpg` & `d22_wa19.jpg`: xác nhận hai dây xanh trên vai/ngực là quai quần yếm trang phục, không phải dây an toàn → gán `belt=not_fastened`.

## QC và quyết định bàn giao

- **Hồ sơ kiểm tra đính kèm**:
  - Phiếu QC 4 (8/8 mục `yes`, mỗi mục có danh sách ảnh và `annotation_uid` cụ thể): [qc/qc_form.csv](../../qc/qc_form.csv)
  - Nhật ký review (34 dòng ghi đủ lỗi prelabel `w11–w20`, 8 `R_PENDING`, `R_SCOPE` `wa03`, `UNCERTAIN_SCOPE` `wa09`, sửa đổi `before → after` và mọi bất đồng với Phong): [qc/review_log.csv](../../qc/review_log.csv)
- **Đề xuất quyết định bàn giao: `Release`** *(ở mức tự kiểm của nhóm trước khi Coach đối chiếu gold)*.
- **Căn cứ theo [RUBRIC.md](../../RUBRIC.md)**:
  1. **Điều kiện tự kiểm của nhóm đều đạt sạch**: `oms_lab check --fail-on-confirmed-errors` trên `exports/after` cho **`0 ERROR`**, **`9 REVIEW`** đều đã được rà soát và giải trình đầy đủ (`8 R_PENDING` bắt buộc của 8 box trẻ có `can_review=true`; `1 R_SCOPE` có chủ đích trên `d22_wa03.jpg` `S3`). `oms_lab verify-submission` thoát mã `0`, không còn thẻ `<meta>` nào trong 4 XML.
  2. **Chất lượng gán và kiểm chéo cao**: Không có trẻ nào bị bỏ sót hoặc gán nhầm tuổi/lớp trên cả 20 ảnh; `8/8` ghế trẻ em trống đều có `child_seat`; không gán nhầm bộ phận cố định của xe. Đối chiếu chéo độc lập với Phong trên 5 ảnh OMS đạt `14/14` khớp (`mean IoU = 0.9347`, 100% đồng thuận `label`, `seat`, `age`, `can_review`); trên 3 ảnh Pose đạt `4/4` khớp (`95.59%` đồng thuận trạng thái, `mean dist = 2.27 px`).
  3. **Phân biệt tự kiểm checker vs đánh giá với gold của Coach**: Theo `RUBRIC.md` và `docs/DECISIONS.md`, gói sinh viên không chứa gold của ca (`private/class-a/gold`), `belt` chưa có nhãn gold xác nhận (`belt_adjudicated=false`) nên `belt` và độ đầy đủ Pose (`wa03` `S3`, `wa05` `S3`, `wa09` `S5`) sẽ được Coach chấm tay dựa trên bằng chứng trong `qc_form.csv` và `review_log.csv`. Quyết định `Release` cuối cùng sẽ do Coach chốt sau khi đối chiếu `exports/after/oms.xml` với gold ẩn (`n_bad/n ≤ 5%`, các thuộc tính chấm `≥ 98%`, 0 trẻ bị sót/nhầm lớp).

## Phân công và lệnh chạy lại

- **Bảng phân công thành viên**: Xem chi tiết tại [TEAM.md](../../TEAM.md).
  1. **Phùng Danh Khoa** (`2A202603206`) — Team Lead, Reviewer, QC 4, đối chiếu bản độc lập, chạy checker & nộp bài: [2A202603206_PhungDanhKhoa.md](2A202603206_PhungDanhKhoa.md)
  2. **Nguyễn Công Quý** (`2A202603149`) — Annotator OMS ảnh trống `d22_wa01`–`d22_wa05` & Pose 17 Job 1 (`wa01, wa03, wa04, wa05`): [2A202603149_NguyenCongQuy.md](2A202603149_NguyenCongQuy.md)
  3. **Trần Đình Quang Vinh** (`2A202603041`) — Annotator OMS ảnh trống `d22_wa06`–`d22_wa10`, Pose 17 Job 2 (`wa08, wa09, wa13, wa20`) & mục Seat map/Dữ liệu: [2A202603041_TranDinhQuangVinh.md](2A202603041_TranDinhQuangVinh.md)
  4. **Trần Phạm Hoàng Phong** (`2A202603198`) — Gán độc lập lần 2 OMS (`wa08, wa11, wa13, wa15, wa17`) & Pose 17 (`wa08, wa13, wa20`): [2A202603198_TranPhamHoangPhong.md](2A202603198_TranPhamHoangPhong.md)
  5. **Đinh Quốc Tiến** (`2A202603028`) — Sửa prelabel OMS `d22_wa11`–`d22_wa20` & tổng hợp lỗi prelabel: [2A202603028_DinhQuocTien.md](2A202603028_DinhQuocTien.md)

### Lệnh tái lập toàn bộ quy trình kiểm tra

Chạy từ gốc repo trong môi trường `.venv`:

```bash
# 1. Cài gói ảnh của ca và kiểm tra môi trường
.venv/bin/python -m oms_lab install-pack --pack "../class-a-student"
.venv/bin/python -m oms_lab preflight --config config/lab.yaml

# 2. Kiểm tra bản prelabel gốc work_noisy.xml (baseline lỗi)
.venv/bin/python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
.venv/bin/python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml

# 3. Xóa metadata CVAT khỏi 4 XML bàn giao
.venv/bin/python -m oms_lab strip-metadata

# 4. Chuẩn hóa, kiểm tra before/after và so sánh
.venv/bin/python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
.venv/bin/python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml --fail-on-confirmed-errors
.venv/bin/python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
.venv/bin/python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
.venv/bin/python -m oms_lab compare --before reports/before --after reports/after --out reports/compare

# 5. Kiểm tra hợp lệ bài nộp và chạy bộ test (gồm test công cụ Bonus)
.venv/bin/python -m oms_lab verify-submission
.venv/bin/python -m pytest -q
```

### Công cụ Bonus: Kiểm định đối chiếu hai lượt gán (`src/double_annotation_audit.py`)

Nhằm loại bỏ việc đối chiếu thủ công dễ bỏ sót sai khác tọa độ và điểm tối cabin, nhóm phát triển công cụ kiểm định tự động tại [src/double_annotation_audit.py](../../src/double_annotation_audit.py) kèm bộ unit test tại [tests/test_double_annotation_audit.py](../../tests/test_double_annotation_audit.py):

- **Đối chiếu OMS (`compare_oms`)**: dùng `oms_lab.match.match_boxes` (`min_iou=0.5`) ghép từng cặp box giữa bản chính và bản độc lập của Phong; kiểm tra ngưỡng IoU động theo cạnh ngắn (`0.70` cho `[20, 50)` px, `0.85` cho `≥ 50` px) và xuất chi tiết sai khác trên 6 trường (`label`, `seat`, `age`, `belt`, `can_review`, `occluded`).
- **Đối chiếu Pose 17 (`compare_poses`)**: ghép skeleton theo `(image, seat)`, tính tỷ lệ đồng thuận trạng thái (`visible` / `occluded` / `outside`) trên 17 điểm, sai lệch khoảng cách Euclid (px) và đánh dấu mọi khớp vượt ngưỡng dung sai (`±5 px` cho `visible`, `±20 px` cho `occluded`).
- **Xuất báo cáo & ảnh trực quan (`render_overlays`)**: sinh `diff_report.json` + `diff_report.md` và ảnh PNG chồng nhãn cho 3 chế độ:
  - `primary/`: 20 ảnh overlay toàn bộ box + thuộc tính + skeleton 17 điểm đánh số 1-based phân màu phải/trái ảnh.
  - `shadow_lifted/`: tự động áp dụng hiệu chỉnh gamma (`0.42`) cho các khung hình tối có độ sáng trung bình `< 45.0` (`wa05`, `wa10`, `wa12`, `wa16`, `wa17`, `wa18`, `wa20`) giúp reviewer soi rõ vật thể/trẻ em trong bóng tối.
  - `compare/`: ảnh ghép cạnh nhau (Primary vs Phong Independent) cho các ảnh kiểm chéo `wa08, wa11, wa13, wa15, wa17, wa20`.

Lệnh chạy công cụ Bonus và bộ kiểm thử:

```bash
.venv/bin/python src/double_annotation_audit.py \
  --primary-oms exports/after/oms.xml \
  --indep-oms work/phong_independent/oms.xml \
  --primary-pose exports/after/pose.xml \
  --indep-pose work/phong_independent/pose.xml \
  --diff-out work/phong_diff \
  --overlay-out work/audit_overlays

.venv/bin/python -m pytest -q tests/test_double_annotation_audit.py
```
