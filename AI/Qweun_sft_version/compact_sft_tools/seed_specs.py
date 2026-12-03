"""Manually authored Codex seed: (group, pages, kind, goal, stem, answer, distractors with reasons, explanation)."""
SPECS=[]
def q(group,pages,kind,goal,stem,answer,wrongs,explanation):
    assert len(wrongs)==3
    SPECS.append(dict(group=group,pages=pages,kind=kind,goal=goal,stem=stem,correct=answer,wrongs=wrongs,explanation=explanation))
def no(group,pages,goal,missing):
    SPECS.append(dict(group=group,pages=pages,kind='insufficient',goal=goal,missing=missing))

q('ML-basics',[32],'application','Áp dụng phân biệt hồi quy/phân loại theo miền giá trị đầu ra.',
'Một hệ thống dự đoán giá thuê nhà dưới dạng số thực. Theo nguồn, đây là bài toán nào?', 'Hồi quy',
[('Phân loại','Nguồn gọi đầu ra thuộc tập nhãn rời rạc là phân loại; giá trong đề là số thực.'),('Phân cụm','Đề yêu cầu dự đoán giá đầu ra, không yêu cầu gom nhóm quan sát.'),('Phát hiện ngoại lai','Đề dự đoán giá, không tìm đối tượng khác biệt bất thường.')],
'Nguồn gọi bài toán có đầu ra y là số thực là hồi quy. Giá thuê nhà trong tình huống này là số thực nên thuộc hồi quy.')
q('ML-basics',[35],'distinction','Phân biệt multi-class và multi-label theo số nhãn của mỗi quan sát.',
'Theo nguồn, multi-class khác multi-label ở điểm nào?', 'Multi-class chỉ gán một nhãn, còn multi-label có thể gán nhiều nhãn cho mỗi quan sát.',
[('Cả hai luôn chỉ gán một nhãn.','Nguồn nêu multi-label có đầu ra là tập con nhãn, có thể gồm nhiều nhãn.'),('Multi-class gán nhiều nhãn, multi-label chỉ gán một nhãn.','Phương án đảo ngược đặc điểm hai loại trong nguồn.'),('Cả hai bắt buộc dự đoán số thực liên tục.','Nguồn mô tả nhãn hoặc tập nhãn, không phải đầu ra số thực liên tục.')],
'Multi-class quy định mỗi quan sát chỉ có một nhãn; multi-label có thể trả một tập con gồm nhiều nhãn.')
q('ML-basics',[35],'application','Nhận diện loại phân loại khi một ảnh được gắn nhiều nhãn.',
'Một ảnh được gắn đồng thời các nhãn chim, tổ và cây. Theo nguồn, đây là loại phân loại nào?', 'Multi-label classification',
[('Multi-class classification','Multi-class chỉ gán một nhãn cho mỗi quan sát, trái với ba nhãn đồng thời.'),('Hồi quy','Đầu ra là tập nhãn, không phải số thực theo định nghĩa hồi quy.'),('Phân loại bắt buộc một nhãn duy nhất','Ba nhãn đồng thời không đáp ứng điều kiện một nhãn duy nhất.')],
'Nguồn dùng image tagging với các nhãn birds, nest, tree làm ví dụ multi-label; ảnh có nhiều nhãn đồng thời thuộc loại này.')
q('ML-clustering',[133],'standard','Hiểu bước gán cụm của K-means và tránh nhầm gán mềm.',
'Theo nguồn, trong bước gán cụm của K-means, mỗi quan sát được xử lý thế nào?', 'Gán vào một cụm có centroid gần quan sát nhất.',
[('Đồng thời chia cho mọi cụm bằng các xác suất gán mềm.','Nguồn nói gán quan sát vào cụm có tâm gần nhất, không phân bổ xác suất cho nhiều cụm.'),('Luôn gán vào cụm có nhiều quan sát nhất.','Nguồn chọn theo khoảng cách tới tâm, không theo số lượng quan sát trong cụm.'),('Luôn giữ cụm ban đầu và không bao giờ xét lại khoảng cách.','Nguồn lặp bước gán theo tâm gần nhất cho tới hội tụ, không cố định mọi gán ban đầu.')],
'Nguồn chỉ rõ mỗi quan sát được gán vào cụm có centroid gần nhất. Đây là chọn một cụm theo khoảng cách, không phải phân bổ xác suất gán mềm cho nhiều cụm.')
q('ML-basics',[44],'distinction','Phân biệt dấu hiệu overfitting với tổng quát hóa tốt.',
'Theo nguồn, dấu hiệu nào mô tả overfitting?', 'Độ chính xác cao trên tập học nhưng thấp trên tập thử nghiệm.',
[('Thấp trên tập học nhưng cao trên tập thử nghiệm.','Đây là chiều ngược lại với mô tả overfitting trong nguồn.'),('Cao trên cả tập học và tập thử nghiệm.','Nguồn yêu cầu độ chính xác tập thử nghiệm thấp trong biểu hiện overfitting.'),('Thấp trên cả tập học và tập thử nghiệm.','Nguồn mô tả độ chính xác tập học cao, không phải cả hai đều thấp.')],
'Overfitting được nguồn mô tả là đạt độ chính xác cao trên tập học nhưng thấp trên tập thử nghiệm.')
q('ML-outliers',[66],'standard','Nhận biết ngoại lai và tránh đồng nhất với nhiễu.',
'Theo nguồn, ngoại lai là đối tượng như thế nào?', 'Khác biệt rất lớn với đối tượng thông thường, như được sinh bởi cơ chế khác.',
[('Chỉ là tên gọi khác của nhiễu.','Nguồn lưu ý rõ ngoại lai khác với nhiễu.'),('Luôn đại diện điển hình cho cơ chế sinh dữ liệu thông thường.','Nguồn nói ngoại lai vi phạm cơ chế sinh dữ liệu thông thường.'),('Bất kỳ đối tượng nào có nhãn hợp lệ.','Nhãn hợp lệ không đáp ứng tiêu chí khác biệt rất lớn trong nguồn.')],
'Ngoại lai khác biệt rất lớn với đối tượng thông thường, có vẻ do cơ chế khác sinh ra; không nên đồng nhất nó với nhiễu.')
q('ML-kdd',[83],'standard','Hiểu mục tiêu của quá trình khai phá dữ liệu.',
'Theo định nghĩa trong nguồn, khai phá dữ liệu nhằm thu được gì?', 'Thông tin hữu ích hoặc tri thức từ phân tích dữ liệu theo nhiều khía cạnh.',
[('Chỉ một bản sao nguyên trạng mà không phân tích.','Định nghĩa đòi hỏi phân tích và tổng hợp để thu thông tin hoặc tri thức.'),('Chỉ thống nhất định dạng lưu trữ mà không phân tích nội dung.','Thống nhất lưu trữ không thay thế phân tích và tổng hợp trong định nghĩa.'),('Chỉ phân quyền truy cập mà không tổng hợp thông tin.','Phân quyền không phải mục tiêu thu thông tin hoặc tri thức được nguồn nêu.')],
'Nguồn định nghĩa khai phá dữ liệu là phân tích theo nhiều khía cạnh và tổng hợp để có thông tin hữu ích hoặc tri thức.')
q('ML-preprocessing',[85],'distinction','Phân biệt thiếu giá trị với dữ liệu nhiễu.',
'Theo slide, dữ liệu thiếu một vài giá trị thuộc tính được gọi là gì?', 'Không đầy đủ (Incomplete)',
[('Nhiễu (Noisy)','Nguồn minh họa Noisy bằng giá trị lỗi, còn thiếu giá trị được xếp Incomplete.'),('Đã được giảm chiều','Thiếu giá trị là vấn đề chất lượng, không phải thao tác chủ động giảm chiều.'),('Đã được chuẩn hóa đầy đủ','Nguồn gọi thiếu giá trị là không đầy đủ, không xác nhận hoàn tất chuẩn hóa.')],
'Thiếu một vài giá trị thuộc tính là ví dụ của Incomplete trong nguồn.')
q('ML-preprocessing',[85],'distinction','Phân biệt khác đơn vị với thiếu giá trị.',
'Hai nguồn có giá trị cho cùng thuộc tính nhưng dùng đơn vị khác nhau. Theo slide, đây là vấn đề nào?', 'Không nhất quán (Inconsistent)',
[('Không đầy đủ vì mọi giá trị bị thiếu','Đề bài có giá trị; nguồn xếp khác đơn vị vào không nhất quán.'),('Không cần xử lý vì đơn vị luôn có thể bỏ qua','Nguồn liệt kê khác đơn vị là một vấn đề không nhất quán.'),('Giảm chiều dữ liệu','Khác đơn vị không phải thao tác giảm kích thước biểu diễn.')],
'Nguồn liệt kê sự khác biệt về đơn vị dữ liệu là ví dụ của Inconsistent.')
q('ML-preprocessing',[86],'distinction','Phân biệt tích hợp với làm sạch trong tiền xử lý.',
'Theo nguồn, bước nào lưu dữ liệu từ nhiều nguồn theo cách thống nhất?', 'Tích hợp',
[('Làm sạch','Nguồn gắn làm sạch với loại giá trị sai và kiểm tra nhất quán; nhiều nguồn lưu thống nhất thuộc tích hợp.'),('Giảm chiều','Giảm chiều mô tả dữ liệu với kích thước nhỏ hơn, không phải bước được hỏi.'),('Chỉ lựa chọn thuộc tính','Lựa chọn thuộc tính không đồng nghĩa thống nhất cách lưu nhiều nguồn.')],
'Mục Tích hợp trong nguồn nêu dữ liệu có nhiều nguồn nên cần lưu theo cách thức thống nhất.')
q('ML-preprocessing',[86],'standard','Xác định bước chứa chuẩn hóa và tập hợp dữ liệu.',
'Theo quy trình trong nguồn, chuẩn hóa và tập hợp dữ liệu thuộc bước nào?', 'Chuyển đổi',
[('Làm sạch','Nguồn đặt loại giá trị sai và kiểm tra nhất quán ở làm sạch, không phải mục chuẩn hóa/tập hợp.'),('Tích hợp','Tích hợp nói thống nhất lưu nhiều nguồn; chuẩn hóa/tập hợp nằm ở chuyển đổi.'),('Giảm chiều','Giảm chiều giảm kích thước biểu diễn, không phải mục được gán cho chuẩn hóa/tập hợp.')],
'Nguồn ghi rõ Chuyển đổi: Chuẩn hóa và tập hợp dữ liệu.')
q('ML-preprocessing',[96],'standard','Hiểu yêu cầu bảo toàn khả năng phân tích khi giảm chiều.',
'Theo nguồn, giảm kích thước dữ liệu cần đồng thời bảo đảm điều gì?', 'Giữ tính phân tích dữ liệu và hỗ trợ tăng tốc khai phá hoặc học máy.',
[('Loại bỏ mọi thông tin cần thiết cho kết quả phân tích.','Điều này trái với yêu cầu giữ tính phân tích dữ liệu trong nguồn.'),('Bắt buộc tăng kích thước biểu diễn.','Điều này trái mục tiêu giảm kích thước dữ liệu.'),('Chỉ giảm số hàng bằng mọi giá mà không quan tâm kết quả phân tích.','Nguồn yêu cầu đồng thời giữ tính phân tích, không chỉ giảm số lượng bất chấp kết quả.')],
'Nguồn yêu cầu giảm kích thước nhưng vẫn giữ tính phân tích dữ liệu và tăng tốc khai phá/học máy.')
q('ML-model-selection',[170],'standard','Nhận biết lấy mẫu có lặp lại trong bootstrap.',
'Theo nguồn, bootstrap sampling tạo tập học bằng kiểu lấy mẫu nào?', 'Lấy mẫu có lặp lại',
[('Lấy mẫu không lặp lại','Nguồn phân biệt bootstrap có lặp lại với cách không lặp lại được nhắc cho cross-validation.'),('Loại mỗi ví dụ khỏi tập gốc ngay sau khi chọn','Nguồn nói lấy ví dụ nhưng không loại khỏi D, vì vậy có thể chọn lại.'),('Không thực hiện lấy mẫu','Nguồn mô tả rõ việc lặp thao tác lấy mẫu để tạo tập học.')],
'Bootstrap lấy mẫu có lặp lại: ví dụ được lấy ra nhưng không bị loại khỏi D nên có thể xuất hiện nhiều lần trong tập học.')
q('ML-model-selection',[172],'standard','Hiểu vai trò validation set trong lựa chọn tham số.',
'Theo nguồn, tập nào được dùng tối ưu giá trị tham số của giải thuật học máy?', 'Tập tối ưu (validation set)',
[('Chỉ tập thử nghiệm cuối cùng','Nguồn chỉ định validation set cho tối ưu tham số, không chỉ định tập thử nghiệm cuối cùng.'),('Tập rỗng không chứa ví dụ nào','Nguồn dùng tập tối ưu để đánh giá hiệu năng; tập rỗng không đáp ứng thao tác này.'),('Chỉ danh sách tên thuật toán không kèm ví dụ','Danh sách tên không phải tập dữ liệu dùng đo hiệu năng khi chọn tham số.')],
'Nguồn nêu validation set được sử dụng để tối ưu tham số; giá trị tốt nhất đạt hiệu năng cực đại trên tập này.')
q('ML-discretization',[241],'application','Áp dụng quy tắc thuộc tính nhị phân Av khi so sánh A với ngưỡng v.',
'Theo quy tắc trong nguồn, A = 8 và v = 5 thì thuộc tính nhị phân Av là gì?', 'Đúng',
[('Sai','Nguồn quy định Av đúng nếu A lớn hơn v; 8 lớn hơn 5 nên không phải sai.'),('Luôn bằng số 8','Av là thuộc tính nhị phân đúng/sai, không giữ nguyên giá trị A.'),('Luôn bằng ngưỡng 5','Nguồn dùng so sánh để tạo giá trị nhị phân, không gán Av bằng v.')],
'Nguồn quy định Av đúng khi A > v. Vì 8 > 5 nên Av là đúng.')
no('ML-basics',[33],'Dự đoán chính xác giá đóng cửa ngày mai của cổ phiếu ABC từ tài liệu này.',
'Nguồn chỉ giải thích học từ quan sát và dự đoán quan sát tương lai; không có dữ liệu cổ phiếu ABC, mô hình đã học hoặc đầu vào để tính giá.')
no('ML-kdd',[83],'Cho biết chính xác tập dữ liệu trong bài có bao nhiêu quan sát.',
'Đoạn nguồn chỉ định nghĩa khai phá dữ liệu, không xác định tập dữ liệu cụ thể hoặc số quan sát.')

# Học sâu: avoid formula diagrams with missing text or questionable slide claims.
q('DL-initialization',[145],'standard','Hiểu vấn đề khi khởi tạo tất cả trọng số bằng 0.',
'Theo slide, vì sao khởi tạo tất cả trọng số bằng 0 không có ý nghĩa?', 'Các nơ-ron đều học và xử lý giống hệt nhau.',
[('Các nơ-ron ngay lập tức học đặc trưng khác nhau.','Nguồn nói chúng học và xử lý giống hệt nhau, trái với phương án này.'),('Mọi trọng số tự trở thành giá trị ngẫu nhiên khác nhau.','Khởi tạo bằng 0 không tạo các giá trị ngẫu nhiên khác nhau; nguồn không nêu chuyển đổi tự động đó.'),('Các nơ-ron tự động nhận các tốc độ học riêng khác nhau.','Nguồn không nêu cơ chế phá đối xứng bằng tốc độ học riêng, mà nêu hành vi học giống nhau.')],
'Nguồn nêu các nơ-ron đều học và xử lý giống hệt nhau khi toàn bộ trọng số được khởi tạo bằng 0.')
q('DL-initialization',[146],'distinction','So sánh nhận xét về khởi tạo ngẫu nhiên nhỏ ở mạng nhỏ và mạng sâu.',
'Slide nhận xét gì về khởi tạo ngẫu nhiên các trọng số nhỏ?', 'Làm việc ổn với mạng nhỏ nhưng có vấn đề với mạng sâu hơn.',
[('Bảo đảm tốt như nhau ở mọi độ sâu.','Nguồn chỉ rõ có vấn đề với mạng sâu hơn, không bảo đảm mọi độ sâu.'),('Chỉ phù hợp mạng sâu và luôn sai với mạng nhỏ.','Phương án đảo ngược nhận xét trong nguồn.'),('Có nghĩa là gán mọi trọng số đúng bằng 0.','Nguồn đề xuất giá trị ngẫu nhiên nhỏ, không phải toàn bộ bằng 0.')],
'Nguồn nhận xét khởi tạo ngẫu nhiên nhỏ làm việc ổn với mạng nhỏ nhưng gặp vấn đề ở mạng sâu hơn.')
q('DL-activations',[137],'standard','Nhận biết chi phí tính toán được nêu cho ELU.',
'Theo slide về ELU, yếu tố nào được nêu khiến tính toán lâu?', 'Có hàm exp()',
[('Bắt buộc nhân đôi số tham số mỗi nơ-ron.','Đánh đổi được nêu ở đây là hàm exp(), không phải tăng số tham số mỗi nơ-ron.'),('Phải sắp xếp mọi mẫu theo nhãn ở mỗi lần kích hoạt.','Nguồn không mô tả việc sắp xếp theo nhãn; nguyên nhân được nêu là hàm exp().'),('Phải lấy mẫu có lặp lại trước mọi phép tính.','Lấy mẫu có lặp lại không phải cơ chế tính ELU được nguồn mô tả.')],
'Slide ELU nêu nhược điểm tính toán lâu do có hàm exp().')
q('DL-activations',[138],'standard','Nhận biết đánh đổi số tham số của Maxout.',
'Theo nguồn, Maxout có đánh đổi nào về số tham số mỗi nơ-ron?', 'Gấp đôi số tham số mỗi nơ-ron.',
[('Giảm một nửa số tham số.','Nguồn nêu gấp đôi, ngược với giảm một nửa.'),('Loại bỏ toàn bộ tham số.','Nguồn mô tả số tham số tăng, không bị loại bỏ.'),('Luôn giữ nguyên số tham số.','Gấp đôi trong nguồn không phải giữ nguyên.')],
'Slide Maxout ghi rõ gấp đôi số tham số mỗi nơ-ron.')
q('DL-preprocessing',[141],'application','Áp dụng phép trừ trung bình để đưa dữ liệu về kỳ vọng 0.',
'Áp dụng phép trừ trung bình trong nguồn cho ba mẫu 2, 4, 6. Mẫu 4 trở thành bao nhiêu?', '0',
[('4','Trung bình là 4; giữ nguyên 4 bỏ qua phép trừ trung bình.'),('8','Phép toán là 4 trừ 4, không phải cộng 4.'),('-4','Lấy 4 trừ trung bình 4 bằng 0, không phải âm 4.')],
'Trung bình của 2, 4, 6 là 4. Theo thao tác trong nguồn, mẫu 4 trừ trung bình 4 trở thành 0.')
q('DL-batch-normalization',[157],'standard','Nhận biết vị trí áp dụng BN lúc suy diễn theo nguồn.',
'Theo nguồn, BN lúc suy diễn có thể áp dụng phía sau loại lớp nào?', 'Lớp FC hoặc conv',
[('Chỉ sau một thuật toán phân cụm K-means','Nguồn chỉ định phía sau lớp FC hoặc conv, không phải thuật toán phân cụm.'),('Chỉ sau bước lấy mẫu bootstrap','Nguồn nói lớp FC hoặc conv, không mô tả bước lấy mẫu bootstrap.'),('Không thể áp dụng sau FC hoặc conv','Điều này phủ định trực tiếp vị trí áp dụng được nguồn nêu.')],
'Nguồn nêu BN lúc suy diễn có thể áp dụng phía sau lớp FC hoặc conv.')
q('DL-batch-normalization',[160],'distinction','Phân biệt BN trong huấn luyện và suy diễn.',
'Theo nguồn, vì sao cần phân biệt BN khi huấn luyện với BN khi suy diễn?', 'BN làm việc khác nhau ở hai giai đoạn và sự khác biệt này có thể gây lỗi.',
[('BN luôn hoạt động giống hệt nhau ở hai giai đoạn.','Nguồn ghi rõ hoạt động khác nhau.'),('BN không có hành vi ở giai đoạn suy diễn.','Nguồn mô tả rõ hành vi suy diễn và so sánh với huấn luyện.'),('BN chỉ dùng được trong phân cụm không giám sát.','Nguồn nói BN hỗ trợ huấn luyện mạng sâu, không giới hạn vào phân cụm.')],
'Slide nhấn mạnh BN làm việc khác nhau giữa huấn luyện và suy diễn; dùng sai chế độ là một nguồn gây lỗi.')
q('DL-optimization',[174,175],'standard','Hiểu nguồn nhiễu của gradient xấp xỉ trong SGD.',
'Theo nguồn, vì sao gradient trong SGD thường rất nhiễu?', 'SGD xấp xỉ gradient theo từng lô dữ liệu.',
[('SGD hoàn toàn không dùng dữ liệu.','Nguồn nói xấp xỉ theo lô dữ liệu, không phải bỏ dữ liệu.'),('SGD luôn tính chính xác gradient trên mọi dữ liệu có thể có.','Nguồn mô tả xấp xỉ theo từng lô, trái với tính chính xác trên mọi dữ liệu.'),('SGD chỉ dùng số thứ tự vòng lặp thay cho dữ liệu.','Nguồn gắn phép xấp xỉ với lô dữ liệu, không chỉ số thứ tự vòng lặp.')],
'Nguồn ghi SGD xấp xỉ gradient theo từng lô dữ liệu nên thường rất nhiễu.')
q('DL-optimization',[176],'standard','Nhận biết cách xây dựng vận tốc trong momentum.',
'Theo nguồn, vận tốc trong SGD + momentum được xây dựng từ gì?', 'Trung bình dịch chuyển của các gradient.',
[('Chỉ gradient của bước cuối, luôn bỏ toàn bộ lịch sử.','Nguồn dùng trung bình dịch chuyển, không mô tả luôn bỏ toàn bộ lịch sử.'),('Chỉ số lượng lớp, không liên quan gradient.','Nguồn nêu vận tốc được xây dựng từ gradient.'),('Một mẫu dữ liệu lấy ngẫu nhiên thay cho gradient.','Nguồn dùng các gradient, không thay chúng bằng một mẫu dữ liệu.')],
'Nguồn mô tả momentum xây dựng đại lượng vận tốc bằng trung bình dịch chuyển của các gradient.')
q('DL-optimization',[181],'standard','Nhận biết tốc độ học theo từng tham số trong AdaGrad.',
'Theo nguồn, tốc độ học trong AdaGrad được tổ chức như thế nào?', 'Mỗi trọng số có tốc độ học riêng.',
[('Mọi trọng số luôn dùng cùng một tốc độ học cố định.','Nguồn nêu per-parameter learning rates, không phải một giá trị cố định chung.'),('Không có tốc độ học trong AdaGrad.','Nguồn mô tả rõ tốc độ học riêng cho mỗi trọng số.'),('Tốc độ học chỉ dựa vào tên của trọng số.','Nguồn liên hệ tốc độ học với tổng bình phương đạo hàm trước đó, không phải tên trọng số.')],
'Nguồn gọi AdaGrad là phương pháp có per-parameter hoặc adaptive learning rates: mỗi trọng số có tốc độ học riêng.')
q('DL-pytorch',[251],'standard','Nhận biết khả năng GPU của PyTorch Tensors theo nguồn.',
'Điểm nào được nguồn nhắc đến khi so sánh PyTorch Tensors với numpy arrays?', 'PyTorch Tensors tương tự numpy arrays nhưng có thể chạy trên GPU.',
[('PyTorch Tensors không thể chạy trên GPU.','Nguồn nêu rõ có thể chạy trên GPU.'),('Tensor API hoàn toàn không có điểm tương tự numpy.','Nguồn ghi Tensor API gần như giống hệt numpy.'),('PyTorch Tensors chỉ có thể dùng làm chuỗi văn bản, không phải mảng.','Nguồn mô tả chúng giống numpy arrays, không phải chỉ chuỗi văn bản.')],
'Slide mô tả PyTorch Tensors giống numpy arrays và có thể chạy trên GPU.')
q('DL-pytorch',[252],'standard','Nhận biết thiết lập bật autograd trên Tensor.',
'Theo nguồn, thiết lập nào bật autograd khi tạo Tensor?', 'requires_grad=True',
[('requires_grad=False','Nguồn chỉ định True để bật autograd, không phải False.'),('Chỉ gọi torch.no_grad cho phép tính đó','Nguồn mô tả no_grad là không đưa phần tính toán vào đồ thị, không phải bật autograd.'),('Chỉ đặt gradient bằng 0 mà không bật theo dõi','Đặt gradient bằng 0 xử lý tích lũy, không thay thế thiết lập requires_grad=True.')],
'Nguồn ghi tạo Tensor với requires_grad=True để bật autograd.')
q('DL-pytorch',[252],'application','Áp dụng lưu ý về gradient tích lũy trong PyTorch.',
'Mỗi bước huấn luyện cần gradient mới, không cộng dồn từ bước trước. Theo nguồn, cần làm gì với gradient sau mỗi bước?', 'Gán gradient bằng 0.',
[('Giữ nguyên mọi gradient cũ để tiếp tục cộng dồn.','Điều này trái mục tiêu không cộng dồn và lưu ý PyTorch tích lũy gradient.'),('Chỉ bật requires_grad mà không xóa phần đã tích lũy.','Bật theo dõi không xóa gradient cũ đã tích lũy; nguồn yêu cầu đặt về 0.'),('Cộng thêm gradient cũ một lần nữa trước bước tiếp theo.','Thao tác này tiếp tục tích lũy thay vì loại phần từ bước trước.')],
'PyTorch tích lũy gradient theo nguồn. Để không giữ phần tích lũy của bước trước trong tình huống này, cần gán gradient bằng 0.')
q('DL-deployment',[285],'standard','Nhận biết mục đích tối ưu của Tensorflow Lite.',
'Theo slide, Tensorflow Lite giúp tối ưu mô hình cho mục tiêu nào?', 'Nhỏ gọn hơn và suy diễn nhanh hơn trên nền tảng di động.',
[('Chỉ tăng kích thước mô hình trên thiết bị di động.','Nguồn đặt mục tiêu nhỏ gọn hơn, không phải chỉ tăng kích thước.'),('Bắt buộc mọi mô hình chỉ chạy trên máy chủ lớn.','Nguồn nêu nền tảng di động là mục tiêu.'),('Loại bỏ hoàn toàn khả năng suy diễn.','Nguồn muốn suy diễn nhanh hơn, không loại bỏ suy diễn.')],
'Tensorflow Lite được nguồn mô tả là tập công cụ giúp mô hình Tensorflow nhỏ gọn hơn và suy diễn nhanh hơn trên nền tảng di động.')
no('DL-deployment',[285],'Mô hình Tensorflow Lite trong bài mất chính xác bao nhiêu mili giây để suy diễn trên điện thoại cụ thể?',
'Nguồn chỉ nêu mục tiêu nhỏ gọn và suy diễn nhanh hơn trên nền tảng di động, không chỉ rõ mô hình, điện thoại hoặc phép đo mili giây.')
no('DL-batch-normalization',[160],'Tính giá trị running mean cụ thể của lớp BN sau khi huấn luyện mô hình trong bài.',
'Nguồn chỉ nêu ưu điểm và khác biệt huấn luyện/suy diễn của BN; không có dữ liệu hoặc running statistics để tính giá trị running mean.')
no('DL-convolution',[382],'Cho biết chính xác padding và stride của lớp tích chập chuyển vị được nhắc trong nguồn.',
'Nguồn chỉ liệt kê các tên gọi khác của tích chập chuyển vị; không nêu cấu hình lớp, padding hoặc stride để xác định các giá trị này.')


q('CC-language-processors',[15],'distinction','Phân biệt cú pháp với ngữ nghĩa theo định nghĩa trong nguồn.',
'Theo slide, ngữ nghĩa của ngôn ngữ lập trình đề cập đến điều gì?', 'Ý nghĩa và hiệu quả của các cấu trúc ngôn ngữ.',
[('Chỉ chính tả và văn phạm của cấu trúc.','Nguồn gắn chính tả/văn phạm với cú pháp, không phải ngữ nghĩa.'),('Chỉ cách ghép ký tự thành từ tố.','Ghép ký tự là công việc từ vựng; định nghĩa ngữ nghĩa trong nguồn là ý nghĩa và hiệu quả.'),('Chỉ hình dạng cây biểu diễn câu lệnh.','Hình dạng cú pháp không thay thế ý nghĩa và hiệu quả được nguồn định nghĩa.')],
'Nguồn phân biệt cú pháp là chính tả/văn phạm; ngữ nghĩa là ý nghĩa và hiệu quả của cấu trúc ngôn ngữ.')
q('CC-language-processors',[17],'distinction','Phân biệt thông dịch với biên dịch và hợp dịch.',
'Theo nguồn, bộ xử lý nào dịch và thực thi trực tiếp từng thao tác của chương trình nguồn dựa trên dữ liệu người dùng?', 'Interpreter',
[('Compiler','Nguồn mô tả compiler dịch nguồn sang mã máy, còn dịch và thực thi trực tiếp từng thao tác là interpreter.'),('Assembler','Assembler dịch Assembly sang mã máy, không phải định nghĩa được hỏi.'),('Compiler–Compiler','Compiler–Compiler là bộ sinh compiler, không phải bộ thực thi trực tiếp từng thao tác.')],
'Mô tả dịch và thực thi trực tiếp từng thao tác thuộc Interpreter trong slide.')
q('CC-language-processors',[17],'standard','Nhận biết chiều dịch của Assembler.',
'Theo nguồn, Assembler thực hiện phép dịch nào?', 'Từ Assembly sang mã máy.',
[('Từ mã máy sang Assembly.','Phương án đảo chiều dịch được nguồn mô tả.'),('Từ mã máy sang compiler mới.','Bộ sinh compiler là khái niệm khác; assembler dịch Assembly sang mã máy.'),('Dịch và thực thi trực tiếp từng thao tác nguồn.','Nguồn gán mô tả này cho interpreter, không phải assembler.')],
'Slide ghi Assembler dịch từ Assembly sang mã máy.')
q('CC-language-processors',[30],'standard','Hiểu mục đích tối ưu mã trong trình biên dịch.',
'Theo nguồn, mục đích của tối ưu mã là gì?', 'Làm chương trình hiệu quả hơn.',
[('Bắt buộc làm chương trình kém hiệu quả hơn.','Điều này ngược mục đích làm chương trình hiệu quả hơn trong nguồn.'),('Chỉ phát hiện các từ tố từ ký tự.','Đó là công việc từ vựng; nguồn mô tả tối ưu trên mã trung gian và mã đích.'),('Chỉ kiểm tra từ tố có tạo thành câu lệnh đúng văn phạm.','Đó là nhiệm vụ cú pháp; nguồn đặt mục đích tối ưu mã ở hiệu quả chương trình.')],
'Nguồn mô tả tối ưu mã thực hiện với mã trung gian và mã đích nhằm làm chương trình hiệu quả hơn.')
q('CC-lexical',[32],'standard','Hiểu từ tố là đơn vị cú pháp trong quá trình dịch.',
'Theo nguồn, từ tố được xử lý như đơn vị nào trong quá trình dịch?', 'Một đơn vị cú pháp được xem là thực thể không thể chia nhỏ hơn nữa.',
[('Toàn bộ tệp chương trình luôn là một từ tố duy nhất.','Nguồn mô tả nhóm ký tự thành các từ tố, không quy định toàn bộ tệp là một từ tố.'),('Luôn là cây cú pháp của toàn bộ chương trình.','Nguồn đặt từ tố ở bước nhóm ký tự, không đồng nhất nó với cây của chương trình.'),('Luôn là giá trị chạy của một biến.','Từ tố là đơn vị cú pháp trong quá trình dịch, không phải định nghĩa giá trị biến lúc chạy.')],
'Nguồn định nghĩa từ tố là đơn vị cú pháp được xử lý trong quá trình dịch như thực thể không thể chia nhỏ hơn nữa.')
q('CC-syntax',[34],'standard','Nhận biết nhiệm vụ kiểm tra sự kết hợp các từ tố.',
'Theo nguồn, bộ phân tích cú pháp kiểm tra điều gì đối với các từ tố?', 'Chúng có kết hợp thành câu lệnh đúng cú pháp hay không.',
[('Chỉ chia các ký tự thành từ tố.','Nguồn nói các từ tố đã được bộ từ vựng nhận biết; bộ cú pháp kiểm tra cách kết hợp chúng.'),('Chỉ sinh lệnh máy thực hiện thao tác.','Sinh lệnh máy là giai đoạn sinh mã, không phải nhiệm vụ cú pháp được hỏi.'),('Chỉ chọn tham số tối ưu để chương trình chạy nhanh nhất.','Nguồn mô tả kiểm tra câu lệnh đúng cú pháp, không phải tối ưu hiệu năng.')],
'Bộ phân tích cú pháp kiểm tra các từ tố do bộ từ vựng nhận biết có kết hợp thành câu lệnh đúng cú pháp không.')
q('CC-syntax',[35],'distinction','Phân biệt điều được chứng minh bằng cây cú pháp với kết luận mạnh hơn.',
'Theo nguồn, việc xây dựng được cây phân tích cú pháp chứng tỏ điều gì?', 'Chương trình đúng về cú pháp.',
[('Chắc chắn không có bất kỳ lỗi ngữ nghĩa nào.','Nguồn chỉ kết luận đúng cú pháp; không suy ra mọi yêu cầu ngữ nghĩa.'),('Chắc chắn có hiệu năng tối ưu.','Nguồn không suy ra hiệu năng tối ưu từ việc xây dựng cây.'),('Không cần thực hiện phân tích cú pháp.','Cây được xây dựng là kết quả phân tích, không chứng minh có thể bỏ qua phân tích.')],
'Nguồn nêu xây dựng được cây phân tích cú pháp chứng tỏ chương trình đúng cú pháp, không khẳng định đúng mọi ngữ nghĩa hoặc hiệu năng tối ưu.')
q('CC-grammar',[67],'standard','Nhận biết ký pháp bao ký hiệu không kết thúc trong BNF.',
'Theo nguồn về BNF, ký hiệu không kết thúc thường được bao trong cặp nào?', '< >',
[('Dấu nháy đơn hoặc nháy kép','Nguồn gắn dấu nháy với ký hiệu kết thúc, không phải quy tắc cho ký hiệu không kết thúc.'),('Luôn là số nguyên không có tên cấu trúc','Nguồn gọi tên cấu trúc cú pháp là ký hiệu không kết thúc, không bắt buộc là số nguyên.'),('Không thể dùng tên cấu trúc cú pháp','Nguồn định nghĩa ký hiệu không kết thúc chính là tên cấu trúc cú pháp.')],
'Slide BNF ghi ký hiệu không kết thúc thường được bao trong <>; ký hiệu kết thúc thường phân cách bằng dấu nháy.')
q('CC-lexical',[89],'standard','Nhận biết nhóm ký tự lexer bỏ qua theo nguồn.',
'Theo nguồn, nhóm nào được lexer bỏ qua vì không cần thiết?', 'Khoảng trống, tab, ký tự xuống dòng và chú thích.',
[('Mọi từ tố có ý nghĩa trong chương trình.','Nhiệm vụ chính vẫn là phát hiện từ tố; không bỏ toàn bộ từ tố có ý nghĩa.'),('Mọi định danh và từ khóa.','Nguồn liệt kê khoảng trống/tab/xuống dòng/chú thích, không phải bỏ mọi định danh/từ khóa.'),('Toàn bộ chương trình nguồn không cần xem xét.','Nguồn yêu cầu phát hiện từ tố nên không thể bỏ toàn bộ chương trình.')],
'Nguồn liệt kê khoảng trống, dấu tab, ký tự xuống dòng và chú thích trong nhóm lexer bỏ qua.')
q('CC-lexical',[92],'standard','Nhận biết dấu phép gán của KPL.',
'Theo nguồn về KPL, dấu phép gán là ký hiệu nào?', ':=',
[('!=','Nguồn xếp != vào phép so sánh, không phải dấu gán.'),('<=','Nguồn xếp <= vào phép so sánh, không phải dấu gán.'),('>=','Nguồn xếp >= vào phép so sánh, không phải dấu gán.')],
'Nguồn liệt kê dấu phép gán của KPL là :=.')
q('CC-language-processors',[200],'application','Áp dụng luật lồng nhau gần nhất để chọn khai báo có hiệu lực.',
'Khối ngoài khai báo x kiểu int; khối con khai báo lại x kiểu char. Trong khối con, theo luật lồng nhau gần nhất, khai báo nào có hiệu lực?', 'Khai báo x kiểu char ở khối con.',
[('Khai báo x kiểu int ở khối ngoài.','Theo luật gần nhất, tham chiếu trong khối con dùng khai báo char ở khối đó.'),('Cả hai khai báo có hiệu lực ngang nhau cho cùng một tham chiếu.','Luật gần nhất chọn một khai báo có hiệu lực, không để hai khai báo ngang nhau.'),('Không khai báo nào có hiệu lực chỉ vì trùng tên.','Nguồn cho nhiều khai báo cùng tên và nêu luật chọn; không phủ nhận tất cả.')],
'Nguồn quy định khai báo có hiệu lực nằm trong khối gần nhất. Tham chiếu trong khối con dùng khai báo x kiểu char của khối con.')
q('CC-types-attributes',[211],'application','Áp dụng array(I,T) để nhận diện kiểu phần tử.',
'Theo định nghĩa array(I,T), mảng array(1..5, int) có kiểu phần tử nào?', 'int',
[('char','Đề bài đặt T=int, không phải char.'),('1..5','Nguồn dùng I làm miền chỉ số; 1..5 không phải kiểu phần tử.'),('array(1..5, int) là kiểu của từng phần tử','Nguồn nói mỗi phần tử có kiểu T; toàn bộ biểu thức mô tả kiểu mảng, không phải kiểu phần tử.')],
'Nguồn định nghĩa array(I,T) là mảng có phần tử kiểu T và chỉ số trong I. Ở đây T=int.')
q('CC-types-attributes',[210],'standard','Nhận biết ví dụ kiểu dữ liệu chuẩn là biểu thức kiểu.',
'Theo danh sách trong nguồn, mục nào là biểu thức kiểu dữ liệu chuẩn?', 'boolean',
[('Một tên biến chưa có khai báo kiểu','Tên biến chưa có kiểu không phải kiểu chuẩn được nguồn liệt kê.'),('Một phép gán trong chương trình','Phép gán không phải kiểu chuẩn int, real, boolean hoặc char.'),('Một giá trị chỉ số của mảng','Giá trị chỉ số không phải một tên kiểu chuẩn trong danh sách.')],
'Nguồn liệt kê int, real, boolean, char là các biểu thức kiểu dữ liệu chuẩn; boolean thuộc danh sách này.')
q('CC-attributes',[215],'application','Phân biệt thuộc tính tổng hợp và kế thừa theo hướng phụ thuộc.',
'Giá trị một thuộc tính tại nút cha được xác định từ giá trị các nút con. Theo nguồn, đây là loại thuộc tính nào?', 'Thuộc tính tổng hợp',
[('Thuộc tính kế thừa','Nguồn định nghĩa kế thừa dựa vào nút cha và/hoặc anh em của nút đang xét, khác phụ thuộc từ nút con.'),('Từ khóa trong chương trình nguồn','Đề đang mô tả quan hệ thuộc tính giữa các nút trong cây, không phải từ khóa.'),('Miền chỉ số của một kiểu mảng','Miền chỉ số của mảng không phải phân loại thuộc tính theo hướng phụ thuộc trong cây.')],
'Nguồn gọi thuộc tính là tổng hợp khi giá trị tại nút được xác định từ các nút con; đúng với hướng phụ thuộc trong đề.')
no('CC-language-processors',[16],'Cung cấp chính xác câu lệnh dòng lệnh để biên dịch dự án cụ thể trong bài giảng.',
'Nguồn chỉ mô tả bộ xử lý ngôn ngữ, không có tên compiler, cấu hình dự án, tệp đầu vào hoặc cờ lệnh để xác định câu lệnh cụ thể.')
no('CC-syntax',[34],'Cho biết cây cú pháp của chương trình đang xét có chính xác bao nhiêu nút.',
'Nguồn chỉ mô tả nhiệm vụ phân tích cú pháp; không cung cấp chương trình cụ thể, cây cú pháp hoặc quy tắc dựng cây để đếm nút.')
