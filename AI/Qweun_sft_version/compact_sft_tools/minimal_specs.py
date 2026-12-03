"""New held-out source-grounded cases. Splits fixed by knowledge family."""
SPECS=[]
def q(split,course,group,page,goal,stem,answer,wrong,proof):
    assert len(wrong)==3
    SPECS.append(dict(split=split,course=course,group=group,page=page,goal=goal,
        target=dict(question=stem,answer=answer,distractors=wrong),proof=proof))
def no(split,course,group,page,goal,proof):
    SPECS.append(dict(split=split,course=course,group=group,page=page,goal=goal,target=None,proof=proof))

# Validation: 7 nearest-neighbor, 6 dropout, 7 intermediate-code requests.
q('validation','IT3190','ML-neighbors',190,'Kiểm tra hoạt động của k-NN ở giai đoạn học.',
 'Theo tài liệu, giai đoạn học của k-NN chủ yếu thực hiện việc gì?','Lưu lại dữ liệu huấn luyện.',
 ['Học trọng số bằng lan truyền ngược.','Xây dựng sẵn cây quyết định.','Ước lượng một đường hồi quy tuyến tính.'],'Nguồn nói quá trình học chỉ lưu lại dữ liệu huấn luyện, không xây mô hình tường minh.')
q('validation','IT3190','ML-neighbors',190,'Kiểm tra cách k-NN dự đoán cho quan sát mới.',
 'Theo tài liệu, dự đoán của k-NN dựa trực tiếp vào những đối tượng nào?','Các hàng xóm gần nhất trong tập học.',
 ['Chỉ các ví dụ ở xa nhất.','Các ví dụ được chọn ngẫu nhiên bất kể khoảng cách.','Chỉ một bộ trọng số đã học mà không dùng ví dụ.'],'Nguồn nêu dự đoán dựa vào các hàng xóm gần nhất trong tập học.')
q('validation','IT3190','ML-neighbors',193,'Áp dụng quy tắc bỏ phiếu của k-NN khi không có hòa.',
 'Ba láng giềng có nhãn A, B, A. Theo quy tắc số đông trong tài liệu, k-NN gán nhãn nào?','A',
 ['B','Đồng thời A và B','Không gán được vì luôn phải có ba nhãn giống nhau'],'Nguồn chọn lớp chiếm số đông; A có hai phiếu, B có một.')
q('validation','IT3190','ML-neighbors',198,'Kiểm tra lý do không chỉ dùng một láng giềng trong thực tiễn.',
 'Theo tài liệu, dùng nhiều hơn một láng giềng có thể giúp tránh ảnh hưởng gì?','Ảnh hưởng của lỗi hoặc nhiễu ở một hàng xóm.',
 ['Mọi chi phí tính toán khi dự đoán.','Nhu cầu chọn hàm khoảng cách.','Mọi khả năng xuất hiện lỗi trong tương lai.'],'Nguồn chỉ nói tránh ảnh hưởng lỗi/nhiễu khi chỉ dùng một hàng xóm, không bảo đảm loại hết lỗi.')
q('validation','IT3190','ML-neighbors',198,'Kiểm tra bất lợi khi chọn quá nhiều láng giềng.',
 'Theo tài liệu, chọn quá nhiều hàng xóm có nguy cơ nào?','Phá vỡ cấu trúc tiềm ẩn trong dữ liệu.',
 ['Luôn tạo ra mức lỗi bằng không.','Làm dữ liệu tự có thêm nhãn đúng.','Bắt buộc biến k-NN thành mạng nơ-ron.'],'Nguồn nói quá nhiều hàng xóm sẽ phá vỡ cấu trúc tiềm ẩn.')
q('validation','IT3190','ML-neighbors',206,'Phân biệt chi phí học và chi phí dự đoán của k-NN.',
 'Theo tài liệu, chi phí thời gian và bộ nhớ của k-NN cao ở giai đoạn nào?','Phân loại hoặc dự đoán.',
 ['Chỉ đặt tên thuật toán.','Chỉ lưu định nghĩa của nhãn lớp.','Chỉ khai báo tên hàm khoảng cách.'],'Nhược điểm trên slide là chi phí tính toán cao tại thời điểm phân loại/dự đoán.')
no('validation','IT3190','ML-neighbors',191,'Cho biết giá trị k tốt nhất chính xác cho bộ dữ liệu bệnh viện đang xét.',
 'Nguồn chỉ nêu hai thành phần và kết quả có điều kiện; không có dữ liệu bệnh viện hay phép chọn k.')
q('validation','IT4653','DL-dropout',203,'Kiểm tra thao tác dropout trong forward pass.',
 'Theo tài liệu, dropout ngẫu nhiên thiết lập đầu ra một số nơ-ron thành giá trị nào?','0',
 ['1','Giá trị lớn nhất của lớp','Trung bình của mọi trọng số'],'Nguồn ghi rõ thiết lập đầu ra một số nơ-ron về 0.')
q('validation','IT4653','DL-dropout',203,'Kiểm tra xác suất drop thường dùng được tài liệu nêu.',
 'Theo slide, xác suất drop thường là bao nhiêu?','0.5',
 ['0.05','0.95','1.5'],'Nguồn trực tiếp ghi xác suất drop thường là 0.5; không khẳng định luôn bắt buộc.')
q('validation','IT4653','DL-dropout',205,'Kiểm tra tác dụng dropout đối với biểu diễn.',
 'Theo tài liệu, dropout ép mạng học loại biểu diễn nào?','Biểu diễn dư thừa.',
 ['Biểu diễn chỉ được chứa một giá trị.','Biểu diễn luôn loại mọi thông tin đầu vào.','Biểu diễn chỉ gồm nhãn trang slide.'],'Slide ghi redundant representation; ba phương án còn lại không mô tả tác dụng đó.')
q('validation','IT4653','DL-dropout',206,'Kiểm tra cách diễn giải dropout trong huấn luyện.',
 'Theo tài liệu, dropout trong huấn luyện có thể được diễn giải như điều gì?','Huấn luyện đồng thời nhiều mô hình khác nhau.',
 ['Chỉ huấn luyện đúng một mô hình với mọi nơ-ron luôn bật.','Bỏ toàn bộ quá trình học trọng số.','Chỉ thay tên các lớp mà không đổi tính toán.'],'Nguồn nói mỗi kiểu drop tương ứng với một mô hình.')
q('validation','IT4653','DL-dropout',207,'Kiểm tra ảnh hưởng dropout đến tính xác định của đầu ra.',
 'Theo tài liệu, dropout làm kết quả đầu ra có đặc điểm nào?','Ngẫu nhiên.',
 ['Luôn bằng đúng nhãn thật.','Luôn bằng 0 với mọi mạng.','Luôn không phụ thuộc dữ liệu vào.'],'Nguồn trực tiếp nêu dropout làm kết quả đầu ra ngẫu nhiên.')
no('validation','IT4653','DL-dropout',203,'Tính chính xác chỉ số những nơ-ron bị drop ở bước học hiện tại.',
 'Không có seed, mẫu ngẫu nhiên hoặc mạng cụ thể để suy ra chỉ số nơ-ron.')
q('validation','IT3323','CC-intermediate',245,'Kiểm tra thành phần chuyển chương trình sang ngôn ngữ trung gian.',
 'Theo tài liệu, thành phần nào chuyển mã nguồn sang chương trình tương đương ở ngôn ngữ trung gian?','Bộ sinh mã trung gian.',
 ['Chỉ bộ nạp hệ điều hành.','Chỉ trình chỉnh sửa văn bản.','Chỉ bộ liên kết thư viện.'],'Nguồn xác định tác vụ được thực hiện bằng bộ sinh mã trung gian.')
q('validation','IT3323','CC-intermediate',246,'Kiểm tra giới hạn định danh của một lệnh ba địa chỉ.',
 'Theo slide, mỗi lệnh trong mã ba địa chỉ gồm tối đa bao nhiêu định danh?','3',
 ['1','2','Không có giới hạn'],'Nguồn trực tiếp ghi mỗi lệnh gồm tối đa 3 định danh.')
q('validation','IT3323','CC-intermediate',247,'Kiểm tra thứ tự tính biểu thức trong ví dụ mã trung gian.',
 'Trong ví dụ t2 = x + y * z của slide, phép tính nào được đưa vào t1 trước?','y * z',
 ['x + y','x * z','x + z'],'Slide ghi t1 := y*z trước t2 := x+t1.')
q('validation','IT3323','CC-intermediate',248,'Nhận diện lệnh nhảy không điều kiện trong mã ba địa chỉ.',
 'Theo tài liệu, dạng lệnh nào là nhảy không điều kiện?','goto L',
 ['x := y','x := y op z','x relop y goto L'],'Nguồn phân biệt goto L với lệnh nhảy có điều kiện x relop y goto L.')
q('validation','IT3323','CC-intermediate',250,'Kiểm tra nhiệm vụ của hàm newtemp.',
 'Theo tài liệu, hàm newtemp có nhiệm vụ gì?','Sinh ra các tên trung gian.',
 ['Luôn trả lại nhãn lớp của dữ liệu.','Tự xóa chương trình nguồn.','Chỉ sinh số trang báo cáo.'],'Nguồn nêu newtemp sinh các tên trung gian t1, t2,...')
no('validation','IT3323','CC-intermediate',248,'Cho biết địa chỉ bộ nhớ vật lý chính xác mà nhãn L trỏ tới trong chương trình đã chạy.',
 'Nguồn chỉ định nghĩa L là nhãn lệnh, không có chương trình cụ thể hay bố trí bộ nhớ.')
no('validation','IT3323','CC-intermediate',245,'Cho biết chính xác trình biên dịch chưa được đặt tên trong yêu cầu đang chọn ngôn ngữ trung gian nào.',
 'Nguồn liệt kê các khả năng do người thiết kế chọn, không xác định trình biên dịch cụ thể.')

# Test: 9 decision-tree, 10 autoencoder, 11 predictive-parser requests.
q('test','IT3190','ML-trees',215,'Kiểm tra ý nghĩa nút trong của cây quyết định.',
 'Theo tài liệu, mỗi nút trong của cây quyết định biểu diễn điều gì?','Một thuộc tính cần kiểm tra giá trị.',
 ['Một lớp đầu ra đã kết luận.','Toàn bộ tập dữ liệu đã nén.','Một tốc độ học cố định.'],'Nguồn phân biệt internal node là thuộc tính, leaf là lớp.')
q('test','IT3190','ML-trees',215,'Kiểm tra ý nghĩa nhánh trong cây quyết định.',
 'Theo tài liệu, một nhánh từ nút cây quyết định tương ứng với điều gì?','Một giá trị có thể của thuộc tính gắn với nút.',
 ['Luôn là một lớp độc lập với thuộc tính.','Một trọng số phải học bằng SGD.','Số trang của tài liệu huấn luyện.'],'Nguồn trực tiếp định nghĩa branch tương ứng một giá trị của thuộc tính tại nút.')
q('test','IT3190','ML-trees',215,'Kiểm tra ý nghĩa nút lá trong cây quyết định phân lớp.',
 'Theo tài liệu, nút lá của cây quyết định phân lớp biểu diễn điều gì?','Một lớp.',
 ['Một thuộc tính chưa được kiểm tra.','Một siêu tham số tối ưu.','Một hàm khoảng cách giữa hai ví dụ.'],'Nguồn ghi mỗi nút lá biểu diễn một lớp.')
q('test','IT3190','ML-trees',215,'Kiểm tra hướng duyệt cây quyết định khi phân lớp.',
 'Theo tài liệu, để phân lớp một ví dụ bằng cây quyết định, cần duyệt theo hướng nào?','Từ nút gốc đến một nút lá.',
 ['Từ một lá bất kỳ lên gốc rồi bỏ kết quả.','Chỉ duyệt giữa các lá và không xét nút trong.','Luôn chọn ngẫu nhiên một nhánh mà không kiểm tra thuộc tính.'],'Nguồn nêu duyệt từ gốc đến lá rồi gán nhãn lớp của lá.')
q('test','IT3190','ML-trees',223,'Kiểm tra đại lượng entropy đo đối với một tập dữ liệu.',
 'Theo tài liệu, entropy đo đặc điểm nào của một tập?','Mức độ hỗn tạp.',
 ['Chỉ số trang của tập.','Thời gian chạy chính xác trên mọi máy.','Số trọng số của mạng nơ-ron.'],'Nguồn nêu entropy đo impurity/inhomogeneity.')
q('test','IT3190','ML-trees',223,'Kiểm tra ý nghĩa entropy của một biến ngẫu nhiên.',
 'Theo tài liệu, entropy của biến ngẫu nhiên x phản ánh điều gì?','Mức độ không đoán được x.',
 ['Địa chỉ vật lý lưu x.','Chiều cao của cây bất kỳ.','Giá trị lớn nhất chắc chắn của x.'],'Nguồn mô tả entropy của biến ngẫu nhiên là mức độ không đoán được nó.')
q('test','IT3190','ML-trees',225,'Kiểm tra Information Gain khi chia dữ liệu theo thuộc tính.',
 'Theo tài liệu, Information Gain của một thuộc tính đo điều gì khi chia tập S?','Mức độ giảm entropy khi chia S theo giá trị thuộc tính đó.',
 ['Số byte của tên thuộc tính.','Mức tăng bắt buộc của số trang.','Chỉ số một nơ-ron bị drop.'],'Nguồn định nghĩa gain bằng mức giảm entropy khi chia theo thuộc tính.')
no('test','IT3190','ML-trees',215,'Cho biết cây quyết định cụ thể của bệnh viện có chính xác bao nhiêu nút lá.',
 'Nguồn định nghĩa cấu trúc chung, không cung cấp cây của bệnh viện.')
no('test','IT3190','ML-trees',225,'Tính giá trị Information Gain bằng số của thuộc tính thu nhập trên bộ dữ liệu đang xét.',
 'Không có phân bố lớp hay số ví dụ theo giá trị thu nhập để tính số cụ thể.')
q('test','IT4653','DL-autoencoders',591,'Kiểm tra chế độ học của autoencoder được slide mô tả.',
 'Theo slide, autoencoder được mô tả là loại mô hình nào?','Mô hình không giám sát.',
 ['Mô hình bắt buộc có nhãn cho mọi ví dụ.','Bộ phân loại chỉ hoạt động với đúng hai nhãn.','Thuật toán chỉ sao chép nhãn thật.'],'Nguồn ghi không giám sát và tập huấn luyện không có nhãn.')
q('test','IT4653','DL-autoencoders',591,'Kiểm tra hướng ánh xạ của encoder.',
 'Theo tài liệu, encoder ánh xạ dữ liệu x tới đâu?','Không gian ẩn z có số chiều thấp hơn.',
 ['Chỉ tên tập dữ liệu dưới dạng chuỗi.','Một nhãn lớp đã được cung cấp trước.','Một không gian bắt buộc có số chiều lớn hơn x.'],'Nguồn mô tả encoder từ x vào không gian ẩn z thấp chiều hơn.')
q('test','IT4653','DL-autoencoders',592,'Kiểm tra hướng ánh xạ của decoder.',
 'Theo tài liệu, decoder dùng đặc trưng ẩn z để làm gì?','Khôi phục thông tin dữ liệu đầu vào.',
 ['Chỉ sinh mã số trang slide.','Chỉ sắp xếp nhãn lớp đã có.','Bắt buộc bỏ mọi thông tin từ dữ liệu gốc.'],'Nguồn ghi decoder ánh xạ z ngược trở lại để khôi phục dữ liệu vào.')
q('test','IT4653','DL-autoencoders',594,'Kiểm tra quan hệ giữa kích thước không gian ẩn và nút thắt cổ chai.',
 'Theo slide, khi số chiều không gian ẩn nhỏ hơn thì nút thắt cổ chai thay đổi thế nào?','Lớn hơn.',
 ['Luôn biến mất.','Bắt buộc trở thành lớp có nhãn.','Không thể ảnh hưởng đến nút thắt.'],'Nguồn ghi số chiều ẩn càng nhỏ càng tạo nút thắt cổ chai lớn.')
q('test','IT4653','DL-autoencoders',594,'Kiểm tra cách nhìn autoencoder theo góc độ nén.',
 'Theo tài liệu, autoencoder có thể được xem là một kiểu gì?','Nén dữ liệu.',
 ['Biên dịch mã máy.','Định tuyến gói mạng.','Phân trang bộ nhớ hệ điều hành.'],'Nguồn trực tiếp gọi autoencoder là một kiểu nén dữ liệu.')
q('test','IT4653','DL-autoencoders',595,'Kiểm tra vai trò hàm mục tiêu tái tạo.',
 'Theo tài liệu, hàm mục tiêu tái tạo ép biểu diễn ẩn mã hóa điều gì?','Càng nhiều thông tin từ dữ liệu vào càng tốt.',
 ['Chỉ số trang của giáo trình.','Càng ít thông tin đầu vào càng tốt bất kể tái tạo.','Chỉ các nhãn không tồn tại trong tập học.'],'Nguồn nêu mục tiêu tái tạo ép mã hóa càng nhiều thông tin dữ liệu vào càng tốt.')
q('test','IT4653','DL-autoencoders',597,'Kiểm tra mỗi chiều trong vector mã hóa autoencoder thông thường.',
 'Theo slide xem xét lại autoencoder, mỗi chiều trong vector mã hóa chứa gì?','Một giá trị đơn đại diện cho một thuộc tính ẩn.',
 ['Luôn là toàn bộ cây cú pháp.','Luôn là tên của một lớp được giám sát.','Một tệp mã nguồn hoàn chỉnh bắt buộc.'],'Slide 597 nói mỗi chiều chứa giá trị đơn, đại diện thuộc tính ẩn.')
q('test','IT4653','DL-autoencoders',598,'Kiểm tra cách biểu diễn thuộc tính ẩn trong variational autoencoder.',
 'Theo slide Variational Autoencoders, mỗi thuộc tính ẩn là gì?','Một phân bố xác suất.',
 ['Chỉ một số trang.','Một quy tắc biên dịch cố định.','Một nhãn lớp bắt buộc đã có sẵn.'],'Nguồn trực tiếp ghi mỗi thuộc tính ẩn là một phân bố xác suất.')
no('test','IT4653','DL-autoencoders',591,'Cho biết chính xác vector z của ảnh con mèo chưa được cung cấp.',
 'Không có ảnh, trọng số encoder hay phép tính để xác định vector cụ thể.')
no('test','IT4653','DL-autoencoders',598,'Cho biết chính xác trung bình và phương sai đã học cho ảnh đang xét.',
 'Nguồn chỉ nói thuộc tính ẩn là phân bố, không có mô hình hay ảnh và tham số phân bố cụ thể.')
q('test','IT3323','CC-predictive',135,'Kiểm tra hướng phát triển cây của phân tích trên xuống.',
 'Theo tài liệu, phân tích cú pháp trên xuống bắt đầu phát triển cây ở đâu?','Từ gốc xuống các nút cấp dưới.',
 ['Từ lá lên gốc trong mọi trường hợp.','Chỉ nối các nút lá không có gốc.','Từ mã máy trở lại văn bản nguồn.'],'Nguồn nêu bắt đầu từ gốc và phát triển xuống nút cấp dưới.')
q('test','IT3323','CC-predictive',135,'Kiểm tra điều kiện gây quay lui trong giải thuật được mô tả.',
 'Theo tài liệu, khi lựa chọn sản xuất dẫn đến ký hiệu không phù hợp với đầu vào thì làm gì?','Quay lui.',
 ['Luôn chấp nhận xâu ngay.','Bỏ qua mọi ký hiệu đầu vào và kết luận đúng.','Tự thay đổi định nghĩa văn phạm để hợp thức hóa xâu.'],'Nguồn ghi quay lui khi lựa chọn sinh ký hiệu không phù hợp ký hiệu đang xét.')
q('test','IT3323','CC-predictive',136,'Kiểm tra vai trò các tập FIRST không giao nhau khi chọn sản xuất.',
 'Theo slide, khi FIRST của hai vế lựa chọn không có ký hiệu chung, cần xem trước bao nhiêu ký hiệu để chọn?','Một ký hiệu.',
 ['Luôn toàn bộ tệp nguồn.','Không bao giờ cần nhìn đầu vào.','Bắt buộc ít nhất mười ký hiệu.'],'Nguồn nói biết chọn sản xuất khi đã xem trước một ký hiệu nếu FIRST không có ký hiệu chung.')
q('test','IT3323','CC-predictive',140,'Kiểm tra hai khái niệm giúp xây bộ phân tích không quay lui.',
 'Theo tài liệu, cặp khái niệm nào được dùng xây bộ phân tích không đòi hỏi quay lui?','FIRST và FOLLOW.',
 ['Encoder và Decoder.','Precision và Recall.','Momentum và AdaGrad.'],'Nguồn trực tiếp liệt kê FIRST, FOLLOW rồi kết luận có thể xây bộ phân tích không quay lui.')
q('test','IT3323','CC-predictive',140,'Kiểm tra phạm vi văn phạm áp dụng cho bộ phân tích không quay lui được nêu.',
 'Theo tài liệu, bộ phân tích không quay lui như vậy được xây cho phạm vi văn phạm nào?','Những văn phạm đặc biệt.',
 ['Mọi văn phạm tùy ý không điều kiện.','Chỉ mọi dữ liệu ảnh không có văn phạm.','Không có bất kỳ văn phạm nào.'],'Nguồn nhấn mạnh chỉ có thể xây như vậy cho những văn phạm đặc biệt.')
q('test','IT3323','CC-predictive',142,'Nhận diện một thành phần lưu trữ của bộ phân tích tiền định.',
 'Theo danh sách thành phần trên slide, cấu trúc nào thuộc bộ phân tích tiền định?','Stack.',
 ['GPU bắt buộc.','Encoder ảnh bắt buộc.','Bộ tối ưu Adam bắt buộc.'],'Slide liệt kê Stack, bảng phân tích, băng vào, chương trình phân tích.')
q('test','IT3323','CC-predictive',142,'Kiểm tra loại văn phạm đầu vào được slide bộ phân tích tiền định nêu.',
 'Theo slide, bộ phân tích tiền định nhận văn phạm phi ngữ cảnh thuộc loại nào?','LL(1).',
 ['Một tập ảnh không nhãn.','Một bảng xác suất dropout.','Chỉ mã máy đã thực thi.'],'Phần Vào ghi văn phạm phi ngữ cảnh LL(1) G và xâu w.')
q('test','IT3323','CC-predictive',145,'Kiểm tra hai căn cứ tra bảng phân tích LL(1).',
 'Theo tài liệu, bảng phân tích LL(1) căn cứ vào cặp thông tin nào?','Ký hiệu đang xét và ký hiệu ở đỉnh stack.',
 ['Tên người viết và số trang.','Số epoch và tốc độ học.','Nhãn lớp và xác suất dropout.'],'Nguồn nêu hai căn cứ là ký hiệu đang xét và ký hiệu đỉnh stack.')
q('test','IT3323','CC-predictive',172,'Kiểm tra rủi ro dùng phương pháp ngoài lớp văn phạm phù hợp.',
 'Theo tài liệu, dùng phương pháp này để phân tích văn phạm khác có thể dẫn đến điều gì?','Lặp vô hạn.',
 ['Luôn nhận đúng mọi xâu.','Luôn kết thúc sau đúng một bước.','Bắt buộc biến thành bộ phân loại ảnh.'],'Nguồn nêu dùng cho văn phạm khác có thể dẫn tới lặp vô hạn.')
no('test','IT3323','CC-predictive',142,'Cho biết nội dung stack sau đúng năm bước chạy trên xâu chưa được cung cấp.',
 'Không có văn phạm cụ thể, xâu vào hay trạng thái khởi đầu để mô phỏng.')
no('test','IT3323','CC-predictive',145,'Cho biết ô M[A,a] cụ thể chứa sản xuất nào khi chưa có văn phạm G.',
 'Nguồn chỉ nêu căn cứ tra bảng, không có văn phạm hoặc bảng cụ thể để xác định ô.')
