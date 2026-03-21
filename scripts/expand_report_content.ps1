$src = 'c:\Đồ án CS1\Đồ án KB\Đồ án KB\report_assets\full_report_content.txt'
$dst = 'c:\Đồ án CS1\Đồ án KB\Đồ án KB\report_assets\full_report_content_expanded.txt'
$extra = @{
'1.1 Lý do chọn đề tài' = @(
'Bên cạnh đó, dự án của nhóm không chỉ dừng ở mức xây dựng mô hình rời rạc mà hướng tới một hệ thống hoàn chỉnh có thể thao tác được qua giao diện web. Đây là điểm quan trọng vì trong thực tế, giá trị của một mô hình chỉ thực sự rõ khi nó được đặt trong một quy trình sử dụng cụ thể, có đầu vào, đầu ra và cách tương tác rõ ràng với người dùng. Việc mở rộng đề tài theo hướng tích hợp đăng nhập, phân tích ảnh và xuất báo cáo giúp sản phẩm mang tính ứng dụng rõ rệt hơn so với một bài thử nghiệm thuần thuật toán.'
)
'1.2 Tính cấp thiết của đề tài' = @(
'Với sự gia tăng của nhu cầu số hóa dữ liệu y khoa, các hệ thống hỗ trợ phân tích ảnh bằng AI ngày càng được xem như một thành phần bổ trợ quan trọng. Trong bài toán sâu răng, việc có một công cụ hỗ trợ nhận diện nhanh vùng nghi ngờ còn giúp nâng cao khả năng trao đổi giữa người thực hiện và người được khám, bởi kết quả được thể hiện trực quan hơn trên ảnh và có thể chuyển thành báo cáo để lưu trữ. Điều này làm cho đề tài có tính thời sự và phù hợp với xu hướng ứng dụng công nghệ thông minh trong chăm sóc sức khỏe răng miệng.'
)
'1.3.2 Mục tiêu cụ thể' = @(
'Trong quá trình thực hiện, mục tiêu cụ thể còn bao gồm việc tổ chức mã nguồn theo hướng tách lớp rõ ràng giữa route xử lý yêu cầu, service suy luận mô hình và service sinh báo cáo. Cách tiếp cận này giúp hệ thống không chỉ hoạt động được trong phạm vi đồ án mà còn dễ đọc, dễ kiểm thử và dễ mở rộng về sau. Đây cũng là một tiêu chí quan trọng để sản phẩm cuối cùng không chỉ đúng về mặt ý tưởng mà còn có chất lượng ở mức triển khai phần mềm.'
)
'1.4.3 Phạm vi chức năng' = @(
'Ngoài ra, đề tài cũng chưa đi sâu vào các chức năng quản trị cấp doanh nghiệp như phân quyền đa vai trò, đồng bộ dữ liệu giữa nhiều máy trạm hay tích hợp với hệ thống quản lý phòng khám. Việc giới hạn như vậy giúp nhóm tập trung hoàn thiện chuỗi chức năng cốt lõi của dự án, bao gồm xác thực, suy luận và trình bày kết quả. Chính sự tập trung này giúp sản phẩm cuối cùng bám sát mục tiêu đề tài và tránh dàn trải vào những phần chưa thực sự cần thiết ở giai đoạn hiện tại.'
)
'1.5 Công cụ và môi trường phát triển' = @(
'Một điểm đáng chú ý trong môi trường phát triển là dự án được tổ chức theo mô hình backend tách riêng routes và services, nhờ đó dễ mô tả kiến trúc và quy trình xử lý trong báo cáo. Bên cạnh các công cụ chính, dự án còn sử dụng cơ chế session để duy trì trạng thái đăng nhập và thư mục upload để quản lý ảnh tạm trong quá trình phân tích. Những thành phần này cho thấy hệ thống đã vượt ra ngoài mức minh họa mô hình đơn giản và tiến gần hơn đến một ứng dụng có quy trình vận hành cụ thể.'
)
'2.1 Tổng quan các nghiên cứu về phát hiện sâu răng từ ảnh y khoa' = @(
'Khi khảo sát các công trình liên quan, có thể thấy một số nghiên cứu chỉ tập trung vào độ chính xác của mô hình, trong khi một số nghiên cứu khác lại chú ý hơn đến khả năng tích hợp vào hệ thống hỗ trợ thực hành. Đối với đề tài này, hướng đi được lựa chọn là kết hợp cả hai khía cạnh: vừa tận dụng mô hình học sâu để xử lý ảnh, vừa xây dựng một luồng thao tác có thể sử dụng được trên giao diện web. Cách tiếp cận đó phù hợp với tính chất của đồ án vì vừa thể hiện được phần nghiên cứu, vừa thể hiện được năng lực triển khai phần mềm.'
)
'2.2 Tổng quan về bệnh sâu răng' = @(
'Sâu răng không chỉ là vấn đề của riêng một nhóm tuổi mà có thể gặp ở trẻ em, người trưởng thành và cả người lớn tuổi. Mức độ tổn thương có thể khác nhau tùy thuộc vào chế độ chăm sóc răng miệng, thói quen ăn uống, điều kiện khám định kỳ và đặc điểm cấu trúc răng của từng người. Vì vậy, việc hỗ trợ phát hiện sớm trên ảnh X-quang có ý nghĩa lớn trong việc giảm thiểu rủi ro tiến triển của bệnh và tạo điều kiện cho quá trình điều trị bảo tồn hiệu quả hơn.'
)
'2.3 Tổng quan về ảnh X-quang nha khoa' = @(
'Trong thực tế, ảnh X-quang nha khoa có thể được thu nhận từ nhiều thiết bị khác nhau nên mức độ đồng đều về kích thước, độ sáng và chất lượng không phải lúc nào cũng giống nhau. Điều này khiến cho quá trình tiền xử lý và chuẩn hóa trở thành một phần quan trọng trước khi đưa ảnh vào mô hình. Đây cũng là lý do đề tài cần chú ý không chỉ đến kiến trúc mô hình mà còn đến toàn bộ quy trình xử lý dữ liệu đầu vào.'
)
'2.4 Tiền xử lý và xử lý ảnh X-quang' = @(
'Đối với dự án hiện tại, tiền xử lý không được xây dựng như một chuỗi quá phức tạp mà tập trung vào các bước có ảnh hưởng trực tiếp đến tính ổn định của hệ thống. Việc giữ cho pipeline tiền xử lý vừa đủ giúp hệ thống dễ triển khai hơn, tránh phát sinh độ trễ không cần thiết khi người dùng thao tác trực tiếp trên web. Đây cũng là một lựa chọn hợp lý trong bối cảnh đồ án cần cân bằng giữa độ chính xác và khả năng vận hành thực tế.'
)
'2.5 Tổng quan về trí tuệ nhân tạo trong chẩn đoán sâu răng' = @(
'Một ưu điểm nổi bật của AI trong bài toán này là khả năng làm việc trên số lượng lớn ảnh với cùng một quy trình xử lý, nhờ đó giảm bớt sự dao động do thao tác thủ công. Tuy nhiên, AI chỉ phát huy giá trị khi dữ liệu đầu vào đủ phù hợp và khi hệ thống hiển thị được kết quả theo cách dễ kiểm chứng. Chính vì vậy, đề tài không chỉ quan tâm đến mô hình mà còn quan tâm đến cách biểu diễn kết quả trên giao diện để người dùng có thể quan sát và đánh giá lại đầu ra một cách chủ động.'
)
'2.6 Mô hình sử dụng trong hệ thống' = @(
'Việc chọn YOLOv8 và U-Net cũng phản ánh rõ định hướng của dự án. YOLOv8 phù hợp với nhu cầu phản hồi nhanh khi người dùng tải ảnh trên web, còn U-Net hỗ trợ bổ sung chi tiết ở mức vùng tổn thương. Khi ghép hai mô hình vào cùng một hệ thống, dự án đạt được sự cân bằng giữa tốc độ, khả năng định vị và khả năng mô tả trực quan, từ đó làm tăng tính thuyết phục của đầu ra đối với người sử dụng.'
)
'2.8 Công nghệ và công cụ xây dựng hệ thống' = @(
'Từ góc nhìn kỹ thuật, bộ công nghệ được lựa chọn còn có ưu điểm là dễ tái sử dụng và có cộng đồng hỗ trợ lớn. Điều này giúp nhóm thuận lợi hơn trong quá trình triển khai, xử lý lỗi và mở rộng chức năng. Đồng thời, việc lựa chọn các công nghệ quen thuộc nhưng phù hợp cũng khiến hệ thống có tính thực tiễn cao hơn, thay vì phụ thuộc vào những công cụ khó duy trì sau khi đồ án kết thúc.'
)
'3.1 Tổng quan hệ thống' = @(
'Một điểm quan trọng trong tổng quan hệ thống là phần xác thực đã được đưa vào như một thành phần chính thay vì một phần phụ. Điều này giúp luồng sử dụng rõ ràng hơn: người dùng cần đăng nhập trước khi truy cập chức năng phân tích, từ đó hệ thống có cấu trúc gần với một ứng dụng hoàn chỉnh hơn. Sự thay đổi này cũng làm cho báo cáo bám sát hơn với phiên bản dự án hiện tại sau khi nâng cấp.'
)
'3.2 Use Case của hệ thống' = @(
'Ở góc độ mô tả nghiệp vụ, use case của hệ thống không quá nhiều nhưng được tổ chức theo một chuỗi thao tác hợp lý. Người dùng bắt đầu từ đăng nhập, sau đó mới đến tải ảnh, xem kết quả và sinh báo cáo. Cách tổ chức use case như vậy giúp sơ đồ và phần thuyết minh trong báo cáo rõ ràng, dễ hiểu và thể hiện được trọng tâm thật sự của hệ thống.'
)
'3.3 Luồng dữ liệu của hệ thống' = @(
'Luồng dữ liệu hiện tại còn cho thấy dự án đã xử lý khá đầy đủ phần tương tác giữa frontend và backend. Dữ liệu không chỉ dừng ở ảnh đầu vào mà còn bao gồm thông tin bệnh nhân, chế độ phân tích, ảnh kết quả sau suy luận và dữ liệu trung gian để sinh báo cáo. Điều này làm cho báo cáo kỹ thuật phong phú hơn và phản ánh được tính liên kết giữa các module trong hệ thống.'
)
'3.4 Pipeline trí tuệ nhân tạo của hệ thống' = @(
'Trong dự án của nhóm, pipeline AI không được mô tả như một mô hình nghiên cứu độc lập mà như một phần nằm trong luồng xử lý ứng dụng. Cách nhìn này quan trọng vì nó cho thấy mô hình không hoạt động riêng lẻ mà phải đáp ứng yêu cầu từ người dùng, thời gian phản hồi và khả năng trả về dữ liệu dễ dùng cho giao diện. Đây là một đặc trưng rất sát với cách xây dựng hệ thống AI ứng dụng trong thực tế.'
)
'3.5 Mô hình YOLOv8 cho phát hiện sâu răng' = @(
'Trong bối cảnh ứng dụng web, việc mô hình detection phản hồi nhanh có ý nghĩa lớn vì nó ảnh hưởng trực tiếp đến trải nghiệm người dùng. Nếu kết quả trả về quá chậm hoặc quá khó quan sát, giá trị hỗ trợ của hệ thống sẽ giảm đi đáng kể. Vì vậy, việc sử dụng YOLOv8 trong dự án không chỉ là lựa chọn về mặt độ chính xác mà còn là lựa chọn về khả năng tích hợp thực tế vào giao diện chẩn đoán.'
)
'3.6 Mô hình U-Net cho phân đoạn tổn thương' = @(
'Phần phân đoạn bằng U-Net có ý nghĩa bổ sung chiều sâu cho kết quả đầu ra. Trong nhiều tình huống, bounding box chỉ cho người dùng biết khu vực cần chú ý, còn vùng mask từ U-Net giúp hình dung cụ thể hơn phần tổn thương nằm ở đâu trong khu vực đó. Sự kết hợp này giúp đầu ra của hệ thống thuyết phục hơn khi được dùng để quan sát và trình bày trong báo cáo PDF.'
)
'3.7 Thuật toán suy luận của hệ thống' = @(
'Ngoài tính đúng đắn về mặt xử lý, thuật toán suy luận còn được xây dựng theo hướng dễ bảo trì và dễ tái sử dụng. Mỗi bước đều có vai trò rõ ràng trong luồng xử lý chung, từ khởi tạo mô hình đến đóng gói dữ liệu trả về. Cách tổ chức đó phù hợp với yêu cầu của một dự án đồ án cần vừa thể hiện ý tưởng AI, vừa thể hiện khả năng xây dựng phần mềm có cấu trúc.'
)
'4.2 Kiến trúc phần mềm của hệ thống' = @(
'Kiến trúc hiện tại cũng phản ánh đúng trạng thái nâng cấp của dự án so với mô hình ban đầu. Thay vì dồn toàn bộ xử lý vào một điểm, backend đã được chia thành các route và service riêng, giúp việc trình bày trong báo cáo mạch lạc hơn và thể hiện rõ hơn phần thiết kế hệ thống. Đây là một lợi thế khi cần thuyết minh về cách tổ chức mã nguồn trước giảng viên.'
)
'4.4 Thiết kế Backend API' = @(
'Thêm vào đó, các API hiện tại bám khá sát nhu cầu sử dụng thực tế của giao diện. Hệ thống không xây dựng API theo hướng dư thừa mà tập trung vào những tác vụ thật sự cần thiết như kiểm tra trạng thái, dự đoán và sinh báo cáo. Sự tinh gọn này làm cho hệ thống dễ theo dõi và dễ mô tả trong báo cáo hơn, đồng thời hạn chế phát sinh các thành phần chưa cần thiết ở giai đoạn đồ án.'
)
'4.5 Triển khai mô hình trí tuệ nhân tạo' = @(
'Một điểm phù hợp với dự án hiện tại là mô hình chỉ được khởi tạo khi cần thiết hoặc được kiểm tra trạng thái trước khi chạy, giúp tránh những thao tác thừa trong quá trình xử lý. Điều này cho thấy nhóm không chỉ chú ý đến việc có mô hình hoạt động, mà còn quan tâm đến cách mô hình được gắn vào hệ thống sao cho hợp lý. Đây là yếu tố làm cho sản phẩm hoàn thiện hơn ở góc độ kỹ thuật ứng dụng.'
)
'4.7 Thực nghiệm hệ thống' = @(
'Quá trình thực nghiệm trong dự án không chỉ nhằm xem mô hình có phát hiện được tổn thương hay không, mà còn để quan sát toàn bộ hành vi của hệ thống khi vận hành. Điều này bao gồm phản hồi giao diện, tính đầy đủ của dữ liệu trả về, khả năng kết hợp với báo cáo PDF và sự ổn định của luồng đăng nhập. Nhờ đó, phần thực nghiệm trong báo cáo sẽ thể hiện rõ hơn góc nhìn hệ thống thay vì chỉ dừng ở mức thí nghiệm mô hình.'
)
'4.8 Đánh giá hệ thống' = @(
'Xét theo mục tiêu đồ án, hệ thống hiện tại đã đạt được một ưu điểm quan trọng là liên kết được phần nghiên cứu mô hình với một ứng dụng có thể thao tác được. Điều này giúp kết quả đề tài dễ thuyết phục hơn vì người đọc có thể nhìn thấy sản phẩm ở dạng gần với thực tế sử dụng. Đồng thời, nó cũng giúp mở ra khả năng tiếp tục phát triển dự án ở các giai đoạn sau.'
)
'5.3 Giao diện đăng nhập' = @(
'Trong báo cáo, phần giao diện đăng nhập nên được xem như một minh chứng cho bước nâng cấp của dự án. Nó cho thấy hệ thống không còn là một trang thử nghiệm đơn lẻ mà đã có kiểm soát truy cập cơ bản, phù hợp hơn với định hướng xây dựng sản phẩm hoàn chỉnh. Đây là chi tiết nhỏ về giao diện nhưng lại có giá trị lớn trong việc thể hiện mức độ hoàn thiện của đồ án.'
)
'5.4 Giao diện chẩn đoán' = @(
'Chính tại giao diện này, toàn bộ giá trị của hệ thống được thể hiện rõ nhất. Người dùng có thể nhìn thấy mối liên hệ trực tiếp giữa dữ liệu đầu vào, kết quả phát hiện và báo cáo đầu ra. Vì vậy, khi viết báo cáo, đây nên được xem là phần trung tâm để làm nổi bật tính ứng dụng thực tế của dự án, thay vì chỉ là một màn hình hiển thị đơn thuần.'
)
'6.1 Kết luận' = @(
'Có thể xem kết quả của đề tài là sự kết hợp giữa hai hướng tiếp cận: một mặt là khai thác các mô hình học sâu phù hợp cho bài toán phát hiện sâu răng, mặt khác là tổ chức các thành phần phần mềm để mô hình đó trở thành một ứng dụng có thể sử dụng được. Đây chính là điểm làm cho đề tài có tính hoàn chỉnh hơn và thể hiện rõ dấu ấn của phiên bản nâng cấp hiện tại.'
)
'6.3 Hướng phát triển trong tương lai' = @(
'Ngoài các hướng cải tiến về mô hình, một hướng mở rộng hợp lý khác là hoàn thiện hơn tầng phần mềm, chẳng hạn như quản lý hồ sơ bệnh nhân, lưu lịch sử phân tích, thống kê kết quả và mở rộng xác thực người dùng. Những nội dung này rất phù hợp nếu dự án tiếp tục được phát triển trong các học phần hoặc đề tài tiếp theo. Chúng cũng giúp hệ thống tiến gần hơn tới một sản phẩm hỗ trợ nha khoa số có thể áp dụng rộng hơn.'
)
}
$lines = Get-Content $src
$out = New-Object System.Collections.Generic.List[string]
foreach($line in $lines){
  $null = $out.Add($line)
  if($line -match '^(HEADING|SUBHEADING)\|(.*)$'){
    $title = $Matches[2]
    if($extra.ContainsKey($title)){
      foreach($p in $extra[$title]){ $null = $out.Add('TEXT|' + $p) }
    }
  }
}
Set-Content -Path $dst -Value $out -Encoding UTF8
Write-Output $dst
