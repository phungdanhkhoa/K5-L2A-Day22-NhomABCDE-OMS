# Báo cáo cá nhân Day 22 OMS

- **Họ và tên**: Phùng Danh Khoa
- **MSSV**: 2A202603206
- **Vai trò**: Người E — Team Lead, Reviewer, QC 4, đối chiếu bản độc lập, chạy checker và nộp bài
- **Ca học & gói dữ liệu**: `K5-L2A`, ca sáng (`class-a`), mã gói `class-a-student`, `960×640`, seat map `zoe_rear_v1`

## Phần việc phụ trách

- **Quản lý nhánh & hợp nhất hồ sơ nhóm**: Thiết lập repo nhóm `K5-L2A-Day22-NhomABCDE-OMS`, gộp các nhánh thành viên (`Quy`, `Vinh`, `Tien`), tích hợp gói ảnh `class-a-student`, bản gán độc lập của Phong (`04_Phong_oms_independent.zip`, `04_Phong_pose_independent.zip`), hoàn thiện [TEAM.md](../../TEAM.md) và cấu trúc bài nộp theo [SUBMISSION.md](../../SUBMISSION.md).
- **Review toàn bộ 20 ảnh OMS & 8 ảnh Pose 17 (`exports/before/` → `exports/after/`)**:
  - Rà soát từng ảnh trên ảnh gốc và bản tăng sáng (shadow-lift cho các khung hình tối như `wa05, wa10, wa12, wa16, wa17, wa18, wa20`).
  - Đối chiếu chéo toàn bộ **14 box** (5 ảnh OMS: `wa08, wa11, wa13, wa15, wa17`) và **4 skeleton** (3 ảnh Pose: `wa08, wa13, wa20`) giữa bản chính và bản độc lập của Phong thông qua công cụ Bonus [src/double_annotation_audit.py](../../src/double_annotation_audit.py).
  - Rà soát và xử lý tất cả các cảnh báo của checker (`R_PENDING`, `R_SCOPE`, và `UNCERTAIN_SCOPE` ở `d22_wa09.jpg`).
- **Hoàn thiện hồ sơ QC 4 & báo cáo nhóm**: Điền đủ 8 mục [qc/qc_form.csv](../../qc/qc_form.csv), 34 dòng nhật ký [qc/review_log.csv](../../qc/review_log.csv), báo cáo nhóm [report/team/group_report.md](group_report.md), chạy `strip-metadata`, `normalize`, `check`, `compare`, `verify-submission`, và gắn tag nộp bài `day22-submission`.

## Đóng góp và kiểm chéo

- **Kiểm tra chéo & chốt nhãn cho các thành viên**:
  - **Với Quý (Job 1 OMS `wa01–wa05` & Pose `wa01, wa03, wa04, wa05`)**: Xác nhận 8/8 box OMS và 5/5 skeleton Pose đạt chuẩn, tinh chỉnh tọa độ đồng tử mắt `#2/#3` trên `d22_wa01.jpg` `S3` (`4dd4babc76e23466-p1`) và mũi/mắt `#1,#2,#3` trên `d22_wa03.jpg` `S5` (`9a8d59567e9aa209-p2`); xác nhận giữ nguyên ca `UNCERTAIN_SCOPE` (`R_SCOPE`) ở `d22_wa03.jpg` `S3` (`9a8d59567e9aa209-p1`) và trẻ sơ sinh vùng tối `d22_wa05.jpg` `S3` (`ccd364e53932983f-p1`, `6/17` điểm `visible`).
  - **Với Vinh (Job 2 OMS `wa06–wa10` & Pose `wa08, wa09, wa13, wa20`)**: Xác nhận đủ các `child_seat` trống (`wa06, wa07, wa09`), kiểm tra tăng sáng `3.5×` ba lô tối `S5` ở `d22_wa10.jpg` (`97140d707cb88cbb-b2`), chốt `UNCERTAIN_SCOPE` (0 skeleton) cho `d22_wa09.jpg` `S5` (`bfbfd55b1e3ce714-b2`), và sửa các điểm khớp bị lệch trên `wa08` (`#17` cổ chân `22.2 px`, `#9` khuỷu `21.8 px`, vai `#6/#7`, sửa `occluded→visible` cho `#1/#2/#12/#13`), `wa13` (`#17` `19.1 px`, `#15` `10.8 px`, `#13→visible`), `wa20` (`#14` gối `32.8 px`, `#7` `16.5 px`, `#16/#17` `15.7/11.7 px`).
  - **Với Tiến (Prelabel `wa11–wa20`)**: Kiểm tra xác nhận Tiến đã khử toàn bộ `3 ERROR` + `1 REVIEW` của `work_noisy.xml` và bổ sung đủ 5 `person` bị thiếu; kiểm chéo với bản Phong và nới mép trái `xtl: 123→114` trên `d22_wa17.jpg` `S3` (`1de5b86e08166adf-b3`) để ôm trọn mũi ủng đen.
  - **Với Phong (Độc lập lần 2 OMS & Pose)**: Tổng hợp đối chiếu `14/14` box (`mean IoU = 0.9347`, 100% khớp `label/seat/age/can_review`) và `4/4` skeleton (sau sửa đạt đồng thuận trạng thái **`0.9559`**, `mean dist = 2.27 px`), phân định rành mạch 9 khác biệt `occluded` (giữ `1` khi chạm biên khung), 2 ca `belt`, và 2 ca IoU `< 0.85`.
- **Các ca khó tiêu biểu đã giải quyết**:
  1. **`d22_wa08.jpg` (`2e0451039b057f52-b1` & `-b2`)**: Sửa `belt` trẻ `S3` từ `unknown → not_fastened` theo Phong (áo sọc vùng ngực/bụng sáng rõ không có dây chéo, dây đỏ treo sau ghế); đồng thời bác bỏ box `child_seat` `S3` của Phong (`IoU = 0.8137`) vì kéo tràn sang trái ôm mũi giày trẻ (`xtl=86.31`) và giữ `occluded=1` cho cả `S3 child_seat` lẫn `S5 person`.
  2. **`d22_wa13.jpg` (`a227a59d85cedf62-b1` & `-b3`)**: Khi so `item` `S5` với Phong (`IoU = 0.7841`), đã phóng đại tăng sáng `3.5×/8×` và chứng minh đáy túi hồng kết thúc ở `y=524` (phần dưới tới `y=572.95` của Phong là bóng đổ trên đệm ca-rô); với `person` `S3` giữ bảo thủ `belt=unknown` trên ảnh gốc tối và ghi chú quan sát của Phong (`not_fastened`) vào `review_log.csv`.
  3. **Đồng bộ Pose 17 với chuẩn ảnh-side (`wa08` `S5`, `wa20` `S5`)**: Sửa gối `#14` trên `d22_wa20.jpg` `S5` từ `(758,456)` lên đúng khớp gối `(738,430)` (`32.8 px`) và từ chối phỏng đoán `#14/#15` (`y=631..633`) của Phong trên `d22_wa08.jpg` `S5` vì khớp gối thật nằm ngoài biên dưới `y > 640`, giữ trạng thái `outside`.

## Bằng chứng

- **Kết quả `oms_lab` trên toàn bộ 20 ảnh (`exports/before` & `exports/after`)**:
  - `work_noisy.xml` (`w11–w20`): `10` ảnh, `19` box, `3 ERROR`, `1 REVIEW`.
  - `reports/before` & `reports/after` (`reports/compare/compare.json`): `20` ảnh OMS (`41` box: `20 person` = `12 adult` + `8 child`, `15 child_seat`, `6 item`), `8` ảnh Pose (`9` skeleton), **`0 ERROR`**, **`9 REVIEW`** (`8 R_PENDING` trên 8 box trẻ + `1 R_SCOPE` ở `d22_wa03.jpg` `9a8d59567e9aa209-p1`).
  - Đối chiếu Pose vs Phong (`wa08, wa13, wa20`): đồng thuận trạng thái cải thiện từ `0.8382 → 0.9559`, sai lệch trung bình/tối đa toàn điểm giảm từ `10.24 / 33.64 px → 2.27 / 10.21 px`.
- **Tệp trực tiếp phụ trách / kiểm định**:
  - [TEAM.md](../../TEAM.md)
  - [qc/qc_form.csv](../../qc/qc_form.csv) (8/8 mục `yes`)
  - [qc/review_log.csv](../../qc/review_log.csv) (34 dòng ghi đủ prelabel, checker, before/after và Phong diff)
  - [report/team/group_report.md](group_report.md) (đề xuất **`Release`** kèm phân tích rubric)
  - [exports/after/oms.xml](../../exports/after/oms.xml) & [exports/after/pose.xml](../../exports/after/pose.xml)
  - Công cụ Bonus & test: [src/double_annotation_audit.py](../../src/double_annotation_audit.py), [tests/test_double_annotation_audit.py](../../tests/test_double_annotation_audit.py) (`36/36` pytest pass).
- **Lệnh chạy lại**:

```bash
.venv/bin/python -m oms_lab strip-metadata
.venv/bin/python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
.venv/bin/python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
.venv/bin/python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
.venv/bin/python -m oms_lab verify-submission
.venv/bin/python -m pytest -q
```
