Add-Type -AssemblyName System.IO.Compression.FileSystem

$srcDocx = 'c:\Users\HP\Downloads\KHUNG SƯỜN BÁO CÁO ĐỒ ÁN CƠ SỞ 2.docx'
$workRoot = 'c:\Đồ án CS1\Đồ án KB\Đồ án KB'
$tempDir = Join-Path $workRoot 'report_assets\docx_build'
$outDocx = Join-Path $workRoot 'KHUNG_SUON_BAO_CAO_DU_AN_SAU_RANG.docx'

if (Test-Path $tempDir) { Remove-Item -Recurse -Force $tempDir }
if (Test-Path $outDocx) { Remove-Item -Force $outDocx }
[System.IO.Compression.ZipFile]::ExtractToDirectory($srcDocx, $tempDir)

function Escape-Xml([string]$text) {
    return [System.Security.SecurityElement]::Escape($text)
}

function New-Para([string]$text, [string]$type='normal') {
    $escaped = Escape-Xml $text
    switch ($type) {
        'title' {
            return "<w:p><w:pPr><w:spacing w:before='80' w:after='80'/><w:jc w:val='left'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:b/><w:bCs/><w:sz w:val='30'/><w:szCs w:val='30'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>"
        }
        'chapter' {
            return "<w:p><w:pPr><w:spacing w:before='120' w:after='60'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:b/><w:bCs/><w:sz w:val='28'/><w:szCs w:val='28'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>"
        }
        'heading' {
            return "<w:p><w:pPr><w:spacing w:before='90' w:after='30'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:b/><w:bCs/><w:sz w:val='26'/><w:szCs w:val='26'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>"
        }
        'bullet' {
            return "<w:p><w:pPr><w:ind w:left='720' w:hanging='360'/><w:spacing w:before='20' w:after='20'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:sz w:val='25'/><w:szCs w:val='25'/></w:rPr><w:t>• $escaped</w:t></w:r></w:p>"
        }
        'note' {
            return "<w:p><w:pPr><w:spacing w:before='60' w:after='60'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:i/><w:iCs/><w:sz w:val='24'/><w:szCs w:val='24'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>"
        }
        default {
            return "<w:p><w:pPr><w:spacing w:before='30' w:after='30'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:sz w:val='25'/><w:szCs w:val='25'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>"
        }
    }
}

$items = @(
    @{t='KHUNG SƯỜN BÁO CÁO ĐỒ ÁN CƠ SỞ 2'; k='title'},
    @{t='Đề tài: NGHIÊN CỨU VÀ XÂY DỰNG HỆ THỐNG PHÁT HIỆN SÂU RĂNG TỪ ẢNH X-QUANG SỬ DỤNG YOLOv8 VÀ UNet'; k='title'},
    @{t='CHƯƠNG 1: MỞ ĐẦU'; k='chapter'},
    @{t='1.1 TÊN ĐỀ TÀI'; k='heading'},
    @{t='Nghiên cứu và xây dựng hệ thống phát hiện sâu răng từ ảnh X-quang sử dụng YOLOv8 và UNet.'; k='normal'},
    @{t='1.2 TÍNH CẤP THIẾT CỦA ĐỀ TÀI'; k='heading'},
    @{t='Sâu răng là bệnh lý phổ biến trong nha khoa, trong khi việc đọc ảnh X-quang phụ thuộc nhiều vào kinh nghiệm bác sĩ và có thể mất thời gian.'; k='bullet'},
    @{t='Ứng dụng trí tuệ nhân tạo vào phát hiện tổn thương giúp rút ngắn thời gian phân tích, tăng tính hỗ trợ và nâng cao khả năng chuẩn hóa quy trình khám.'; k='bullet'},
    @{t='1.3 MỤC TIÊU CỦA ĐỀ TÀI'; k='heading'},
    @{t='1.3.1 Mục tiêu chung'; k='heading'},
    @{t='Xây dựng ứng dụng web hỗ trợ phát hiện và phân đoạn vùng sâu răng trên ảnh X-quang, đồng thời hiển thị kết quả trực quan và xuất báo cáo PDF.'; k='normal'},
    @{t='1.3.2 Mục tiêu cụ thể'; k='heading'},
    @{t='Nghiên cứu bài toán phát hiện sâu răng từ ảnh X-quang nha khoa.'; k='bullet'},
    @{t='Tìm hiểu và áp dụng YOLOv8 cho bài toán phát hiện vị trí tổn thương.'; k='bullet'},
    @{t='Tìm hiểu và áp dụng UNet cho bài toán phân đoạn vùng nghi ngờ sâu răng.'; k='bullet'},
    @{t='Xây dựng hệ thống web bằng Flask để tải ảnh, phân tích và xem kết quả.'; k='bullet'},
    @{t='Tạo báo cáo PDF chứa thông tin bệnh nhân và kết quả phân tích.'; k='bullet'},
    @{t='1.4 ĐỐI TƯỢNG VÀ PHẠM VI NGHIÊN CỨU'; k='heading'},
    @{t='1.4.1 Phạm vi không gian'; k='heading'},
    @{t='Đề tài tập trung vào môi trường triển khai web cục bộ và dữ liệu ảnh X-quang răng phục vụ thử nghiệm trong phạm vi đồ án.'; k='normal'},
    @{t='1.4.2 Phạm vi thời gian'; k='heading'},
    @{t='Nội dung thực hiện trong thời gian của học phần Đồ án Cơ sở 2.'; k='normal'},
    @{t='1.4.3 Đối tượng nghiên cứu'; k='heading'},
    @{t='Ảnh X-quang nha khoa, mô hình YOLOv8, mô hình UNet, ứng dụng web Flask và quy trình sinh báo cáo PDF.'; k='normal'},
    @{t='1.5 PHƯƠNG PHÁP NGHIÊN CỨU'; k='heading'},
    @{t='Khảo sát tài liệu về ảnh X-quang nha khoa và các nghiên cứu liên quan.'; k='bullet'},
    @{t='Phân tích yêu cầu hệ thống và thiết kế kiến trúc phù hợp.'; k='bullet'},
    @{t='Xây dựng, tích hợp, kiểm thử và đánh giá mô hình trong ứng dụng web.'; k='bullet'},
    @{t='1.6 CÔNG CỤ VÀ MÔI TRƯỜNG PHÁT TRIỂN'; k='heading'},
    @{t='Ngôn ngữ Python, framework Flask, thư viện PyTorch, Ultralytics YOLO, OpenCV, NumPy, HTML, CSS, JavaScript và ReportLab.'; k='normal'},
    @{t='1.7 Ý NGHĨA CỦA ĐỀ TÀI'; k='heading'},
    @{t='Đề tài có ý nghĩa ứng dụng trong hỗ trợ bác sĩ nha khoa nhận diện sớm vùng sâu răng và chuẩn hóa quy trình phân tích ảnh.'; k='normal'},
    @{t='1.8 BỐ CỤC CỦA BÁO CÁO'; k='heading'},
    @{t='Báo cáo gồm 7 chương: mở đầu, cơ sở lý thuyết, phân tích thiết kế, xây dựng mô hình, xây dựng hệ thống web, kiểm thử đánh giá, kết luận và hướng phát triển.'; k='normal'},
    @{t='CHƯƠNG 2: TỔNG QUAN CƠ SỞ LÝ THUYẾT'; k='chapter'},
    @{t='2.1 TỔNG QUAN VỀ SÂU RĂNG VÀ ẢNH X-QUANG NHA KHOA'; k='heading'},
    @{t='2.1.1 Khái niệm sâu răng'; k='heading'},
    @{t='2.1.2 Vai trò của ảnh X-quang trong chẩn đoán nha khoa'; k='heading'},
    @{t='2.1.3 Một số dạng tổn thương thường gặp trên ảnh X-quang'; k='heading'},
    @{t='2.1.4 Thách thức khi phân tích ảnh X-quang răng'; k='heading'},
    @{t='2.2 TỔNG QUAN CÁC NGHIÊN CỨU LIÊN QUAN'; k='heading'},
    @{t='2.2.1 Các hướng tiếp cận xử lý ảnh truyền thống'; k='heading'},
    @{t='2.2.2 Các hướng tiếp cận Deep Learning trong ảnh y khoa'; k='heading'},
    @{t='2.2.3 Một số nghiên cứu tiêu biểu về phát hiện sâu răng'; k='heading'},
    @{t='2.2.4 Nhận xét xu hướng nghiên cứu'; k='heading'},
    @{t='2.3 TỔNG QUAN VỀ THỊ GIÁC MÁY TÍNH TRONG ẢNH Y KHOA'; k='heading'},
    @{t='2.3.1 Bài toán phát hiện đối tượng'; k='heading'},
    @{t='2.3.2 Bài toán phân đoạn ảnh'; k='heading'},
    @{t='2.3.3 Khó khăn khi áp dụng cho ảnh X-quang nha khoa'; k='heading'},
    @{t='2.4 TIỀN XỬ LÝ ẢNH X-QUANG'; k='heading'},
    @{t='2.4.1 Chuẩn hóa kích thước và định dạng ảnh'; k='heading'},
    @{t='2.4.2 Tăng cường tương phản ảnh'; k='heading'},
    @{t='2.4.3 Khử nhiễu và cải thiện chất lượng ảnh'; k='heading'},
    @{t='2.5 MÔ HÌNH YOLOv8'; k='heading'},
    @{t='2.5.1 Giới thiệu YOLOv8'; k='heading'},
    @{t='2.5.2 Nguyên lý phát hiện đối tượng'; k='heading'},
    @{t='2.5.3 Ưu điểm khi áp dụng cho bài toán phát hiện sâu răng'; k='heading'},
    @{t='2.6 MÔ HÌNH UNet'; k='heading'},
    @{t='2.6.1 Giới thiệu UNet'; k='heading'},
    @{t='2.6.2 Kiến trúc encoder - decoder'; k='heading'},
    @{t='2.6.3 Vai trò của UNet trong phân đoạn tổn thương'; k='heading'},
    @{t='2.7 CÁC ĐỘ ĐO ĐÁNH GIÁ MÔ HÌNH'; k='heading'},
    @{t='2.7.1 Precision'; k='heading'},
    @{t='2.7.2 Recall'; k='heading'},
    @{t='2.7.3 F1-score'; k='heading'},
    @{t='2.7.4 mAP'; k='heading'},
    @{t='2.7.5 IoU'; k='heading'},
    @{t='2.7.6 Dice coefficient'; k='heading'},
    @{t='2.8 CÔNG NGHỆ VÀ CÔNG CỤ XÂY DỰNG HỆ THỐNG'; k='heading'},
    @{t='2.8.1 Ngôn ngữ lập trình Python'; k='heading'},
    @{t='2.8.2 Framework Flask'; k='heading'},
    @{t='2.8.3 Thư viện PyTorch và Ultralytics'; k='heading'},
    @{t='2.8.4 Frontend với HTML, CSS, JavaScript'; k='heading'},
    @{t='2.8.5 Công cụ tạo báo cáo PDF'; k='heading'},
    @{t='CHƯƠNG 3: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG'; k='chapter'},
    @{t='3.1 YÊU CẦU HỆ THỐNG'; k='heading'},
    @{t='Yêu cầu chức năng: đăng nhập, tải ảnh X-quang, phân tích ảnh, xem kết quả, xuất báo cáo PDF.'; k='bullet'},
    @{t='Yêu cầu phi chức năng: giao diện dễ dùng, thời gian phản hồi hợp lý, dữ liệu đầu vào đúng định dạng, dễ bảo trì và mở rộng.'; k='bullet'},
    @{t='3.2 KIẾN TRÚC TỔNG THỂ HỆ THỐNG'; k='heading'},
    @{t='Mô hình gồm frontend, backend Flask, inference service, mô hình YOLOv8, mô hình UNet, thư mục upload và dịch vụ tạo PDF.'; k='normal'},
    @{t='3.3 THIẾT KẾ DỮ LIỆU ĐẦU VÀO VÀ ĐẦU RA'; k='heading'},
    @{t='Mô tả ảnh đầu vào, thông tin bệnh nhân, kết quả trả về dạng JSON, ảnh kết quả và file báo cáo PDF.'; k='normal'},
    @{t='3.4 THIẾT KẾ PIPELINE AI'; k='heading'},
    @{t='Luồng xử lý gồm tiếp nhận ảnh, tiền xử lý, phát hiện bằng YOLOv8, phân đoạn bằng UNet và tổng hợp kết quả.'; k='normal'},
    @{t='3.5 THIẾT KẾ CÁC MODULE CHỨC NĂNG'; k='heading'},
    @{t='Module xác thực'; k='bullet'},
    @{t='Module dự đoán'; k='bullet'},
    @{t='Module sinh báo cáo PDF'; k='bullet'},
    @{t='Module giao diện người dùng'; k='bullet'},
    @{t='3.6 THIẾT KẾ GIAO DIỆN NGƯỜI DÙNG'; k='heading'},
    @{t='Sơ đồ use case tổng quan, mockup quy trình người dùng, giao diện đăng nhập, giao diện phân tích và giao diện kết quả.'; k='normal'},
    @{t='CHƯƠNG 4: XÂY DỰNG VÀ HUẤN LUYỆN MÔ HÌNH'; k='chapter'},
    @{t='4.1 BỘ DỮ LIỆU SỬ DỤNG'; k='heading'},
    @{t='4.1.1 Nguồn dữ liệu ảnh X-quang'; k='heading'},
    @{t='4.1.2 Thống kê số lượng ảnh và nhãn'; k='heading'},
    @{t='4.1.3 Dữ liệu gán nhãn cho detection và segmentation'; k='heading'},
    @{t='4.2 TIỀN XỬ LÝ DỮ LIỆU'; k='heading'},
    @{t='4.2.1 Chuẩn hóa ảnh đầu vào'; k='heading'},
    @{t='4.2.2 Tăng cường dữ liệu'; k='heading'},
    @{t='4.2.3 Chia dữ liệu train, validation, test'; k='heading'},
    @{t='4.3 HUẤN LUYỆN MÔ HÌNH YOLOv8'; k='heading'},
    @{t='Kiến trúc huấn luyện, tham số huấn luyện và kết quả detection.'; k='normal'},
    @{t='4.4 HUẤN LUYỆN MÔ HÌNH UNet'; k='heading'},
    @{t='Kiến trúc mạng, cách tạo mask và kết quả segmentation.'; k='normal'},
    @{t='4.5 ĐÁNH GIÁ MÔ HÌNH'; k='heading'},
    @{t='Bảng kết quả theo các chỉ số Precision, Recall, mAP, IoU, Dice và nhận xét kết quả thực nghiệm.'; k='normal'},
    @{t='CHƯƠNG 5: XÂY DỰNG HỆ THỐNG WEB'; k='chapter'},
    @{t='5.1 CẤU TRÚC DỰ ÁN'; k='heading'},
    @{t='Mô tả cây thư mục, vai trò của backend, frontend, models, data, scripts và report assets.'; k='normal'},
    @{t='5.2 BACKEND (FLASK)'; k='heading'},
    @{t='Các API route chính: đăng nhập, health, predict, generate_report, config.'; k='bullet'},
    @{t='Tích hợp inference service và xử lý dữ liệu đầu vào.'; k='bullet'},
    @{t='5.3 FRONTEND'; k='heading'},
    @{t='Giao diện đăng nhập'; k='bullet'},
    @{t='Giao diện tải ảnh và nhập thông tin bệnh nhân'; k='bullet'},
    @{t='Giao diện hiển thị kết quả phát hiện và phân đoạn'; k='bullet'},
    @{t='5.4 TÍCH HỢP MÔ HÌNH VÀ SINH BÁO CÁO PDF'; k='heading'},
    @{t='Mô tả cách frontend gửi ảnh, backend xử lý, trả kết quả và sinh báo cáo PDF cho bệnh nhân.'; k='normal'},
    @{t='5.5 MINH HỌA GIAO DIỆN'; k='heading'},
    @{t='Chèn hình giao diện đăng nhập, giao diện quy trình phân tích, trang kết quả và báo cáo PDF.'; k='normal'},
    @{t='CHƯƠNG 6: KIỂM THỬ VÀ ĐÁNH GIÁ'; k='chapter'},
    @{t='6.1 KIỂM THỬ CHỨC NĂNG'; k='heading'},
    @{t='Bảng test case cho các chức năng đăng nhập, tải ảnh, phân tích, xem kết quả và xuất PDF.'; k='normal'},
    @{t='6.2 KIỂM THỬ THỰC NGHIỆM VỚI ẢNH MẪU'; k='heading'},
    @{t='Thực hiện suy luận với một số ảnh X-quang mẫu và so sánh kết quả với nhãn hoặc đánh giá thực tế.'; k='normal'},
    @{t='6.3 ĐÁNH GIÁ TỔNG THỂ'; k='heading'},
    @{t='Những gì đạt được'; k='bullet'},
    @{t='Hạn chế còn tồn tại'; k='bullet'},
    @{t='Khả năng ứng dụng thực tế'; k='bullet'},
    @{t='CHƯƠNG 7: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN'; k='chapter'},
    @{t='7.1 KẾT LUẬN'; k='heading'},
    @{t='Tóm tắt những nội dung đã thực hiện, mức độ hoàn thành mục tiêu và giá trị đạt được của hệ thống.'; k='normal'},
    @{t='7.2 HƯỚNG PHÁT TRIỂN'; k='heading'},
    @{t='Mở rộng bộ dữ liệu và cải thiện chất lượng gán nhãn.'; k='bullet'},
    @{t='Tối ưu mô hình để tăng độ chính xác và tốc độ suy luận.'; k='bullet'},
    @{t='Bổ sung lưu lịch sử phân tích và quản lý hồ sơ bệnh nhân.'; k='bullet'},
    @{t='Triển khai hệ thống trên môi trường cloud hoặc tích hợp với hệ thống quản lý phòng khám.'; k='bullet'},
    @{t='TÀI LIỆU THAM KHẢO'; k='chapter'},
    @{t='Liệt kê bài báo, sách, tài liệu YOLOv8, UNet, Flask, PyTorch, OpenCV và các nguồn dữ liệu đã sử dụng.'; k='normal'},
    @{t='PHỤ LỤC (NẾU CẦN)'; k='chapter'},
    @{t='Mã nguồn tiêu biểu'; k='bullet'},
    @{t='Hướng dẫn cài đặt và chạy hệ thống'; k='bullet'},
    @{t='Ảnh giao diện và kết quả minh họa'; k='bullet'},
    @{t='Bảng kiểm thử chức năng'; k='bullet'},
    @{t='Ghi chú về cấu trúc: Khung trên đã được chỉnh lại để phù hợp với dự án phát hiện sâu răng từ ảnh X-quang và có thể dùng cho báo cáo khoảng 40–60 trang.'; k='note'}
)

$body = ($items | ForEach-Object { New-Para $_.t $_.k }) -join "`r`n"
$sect = "<w:sectPr><w:pgSz w:w='11906' w:h='16838'/><w:pgMar w:top='1440' w:right='1440' w:bottom='1440' w:left='1440' w:header='708' w:footer='708' w:gutter='0'/><w:cols w:space='708'/><w:docGrid w:linePitch='360'/></w:sectPr>"
$xml = "<?xml version='1.0' encoding='UTF-8' standalone='yes'?><w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'><w:body>$body$sect</w:body></w:document>"

$docXmlPath = Join-Path $tempDir 'word\document.xml'
[System.IO.File]::WriteAllText($docXmlPath, $xml, [System.Text.UTF8Encoding]::new($false))

$zipPath = Join-Path $workRoot 'report_assets\KHUNG_SUON_BAO_CAO_DU_AN_SAU_RANG.zip'
if (Test-Path $zipPath) { Remove-Item -Force $zipPath }
[System.IO.Compression.ZipFile]::CreateFromDirectory($tempDir, $zipPath)
Move-Item -Force $zipPath $outDocx
Remove-Item -Recurse -Force $tempDir
Write-Output $outDocx
