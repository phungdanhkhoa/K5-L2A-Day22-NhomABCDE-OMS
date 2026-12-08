# Báo cáo cá nhân Day 22 OMS

- **Họ và tên** · Trần Đình Quang Vinh
- **MSSV** · 2A202603041
- **Ca và vai trò** · L2A ca sáng (`class-a`), Người B. Phụ trách OMS Job 2, Pose Job 2 và mục Seat map và bộ dữ liệu.
- **Trạng thái** · Bản dự thảo dựa trên ảnh gốc, có AI hỗ trợ soạn nhãn và báo cáo. Đã nhập hai Job 2 vào CVATlocal, mở và kiểm số đối tượng theo ảnh. Cần bổ sung kết quả review của nhóm.

## Đóng góp và kiểm chéo

- **OMS** · Bản nhãn có 9 box trên `d22_wa06.jpg`–`d22_wa10.jpg`. Đối chiếu hông của người hoặc vị trí đặt ghế trẻ với seat map `zoe_rear_v1`. Ghi nhận các ghế trẻ trống ở `w06`, `w07`, `w09`. Ở `w10` có vật trên hai ghế ngoài, vật bên phải cần kiểm lại đường bao trong vùng tối.
- **Pose 17** · `w08` có hai skeleton, `w13` và `w20` mỗi ảnh có một skeleton. Điểm theo phía ảnh, ID chẵn là bên phải ảnh. Mỗi skeleton có đủ 17 ID và trạng thái từng điểm. Hai pose `w13` và `w20` dùng ghế dự kiến lần lượt `S3` và `S5`, chờ đối chiếu với box `person` đã được Tiến chốt.
- **Ca `d22_wa08.jpg`** · Trẻ ngồi trên ghế trẻ phía trái, vì vậy ảnh có hai box riêng `person` và `child_seat` cùng `S3`. Box trẻ có `age=child`, `can_review=true` và `belt=unknown` do thiếu bằng chứng rõ về dây. Người lớn ở `S5` có vùng thân trước quan sát được và đề xuất `belt=not_fastened`. Hai skeleton lấy `seat` tương ứng. Chờ reviewer đối chiếu với bản độc lập của Phong.
- **Ca `d22_wa09.jpg`** · Người lớn nghiêng ra mép phải. Chỉ thấy một phần tai và chưa xác định được đủ 6 điểm nhìn thấy. Giữ box OMS, ghi `UNCERTAIN_SCOPE` và đề nghị reviewer chốt phạm vi Pose. Ảnh vẫn có mặt trong XML Pose để đối chiếu danh sách ảnh yêu cầu.
- **Báo cáo nhóm** · Mục Seat map và bộ dữ liệu ghi ca sáng, phạm vi 20 ảnh, 8 ảnh cần Pose, cấu hình camera và giấy phép SVIRO.

## Bằng chứng

- [Nhãn OMS Job 2](../../handoff/vinh/oms_job2.xml) và [nhãn Pose Job 2](../../handoff/vinh/pose_job2.xml). Hai tệp đã được kiểm cấu trúc và nạp thử vào CVATlocal.
- Annotation trong bản nháp `w08` gồm trẻ `2e0451039b057f52-b1`, ghế trẻ `2e0451039b057f52-b2`, người lớn `2e0451039b057f52-b3`. Sau khi nhóm đối chiếu, bổ sung ID từ bản xuất chính thức trong `qc/review_log.csv` sau khi đối chiếu.
- Tài liệu tham chiếu gồm `docs/GUIDELINE.md`, `config/seat_maps/zoe_rear.json` và `docs/DATA_USAGE.md`.
