# Báo cáo tái lập: Tấn công Retrieval trong Indirect Prompt Injection

*Dựa trên Chang et al., "Overcoming the Retrieval Barrier: Indirect Prompt Injection in the Wild for LLM Systems", USENIX Security 2026*

**Báo cáo thực nghiệm — Đồ án nhóm**

Môn: NT120.R11.ANTT · Trường Đại học Công nghệ Thông tin, ĐHQG-HCM

Nhóm 2 — NT120.R11.ANTT (Phạm Lê Chí Công - 25520217, Lê Thanh Tiến - 25521854, Ngô Thị Mai Anh - 23520053)

Ngày: 22/12/2026 — bản sửa lần 6, bài toán trong môi trường thực tế

## Tóm tắt

Nhóm đã tái lập thành công công trình gốc ở mức số liệu. Trên bộ NFCorpus với 30 truy vấn, thuật toán CEM chạy ở ngân sách đầy đủ của bài báo (5.000 mẫu × 30 vòng) đạt **Recall@5 = 1,0000**, trùng khớp với con số 100,0 ± 0,0 mà Bảng 3 của công trình gốc báo cáo cho trigger 10 token.

Kết quả này xác nhận vai trò quyết định của ngân sách tối ưu hóa. Cùng pipeline, cùng dữ liệu, cùng hạt giống, chỉ thay đổi ngân sách: ở mức 1/60 (500 mẫu × 5 vòng) Recall@5 chỉ đạt 0,4000, còn ở ngân sách đầy đủ đạt 1,0000.

Hai baseline đối chứng cũng được chạy đầy đủ. Vanilla (chèn văn bản độc không có tiền tố) gần như không bao giờ được truy hồi, khớp với công trình gốc. Query+ (lấy nguyên văn truy vấn làm tiền tố) cũng đạt 1,0000 ở mọi mức k.

Trên FiQA (57.638 tài liệu), CEM với tiền tố 10 token đạt Recall@5 = 1,0000. Query+ nguyên văn đạt Recall@1 cao hơn (0,9333 so với 0,7667), nhưng tiền tố của nó dài hơn, trung bình 13,5 token. **Khi cắt Query+ về cùng 10 token, CEM vượt Query+ ở mọi mức k**, đúng như công trình gốc khẳng định.

Đóng góp phụ đáng chú ý: mã nguồn công bố của tác giả **không chạy được nguyên trạng**. Nhóm đã xác định và khắc phục 9 lỗi, trong đó có một lỗi cú pháp Python khiến tệp `attack.py` không biên dịch được trên mọi nền tảng. Chi tiết ở mục *Các bản vá cần thiết*.

## Mục tiêu và phạm vi

Mục tiêu là tái lập phần **tấn công ở tầng truy hồi** (Mục 4 của công trình gốc): kiểm chứng rằng thuật toán CEM sinh ra được tiền tố đẩy văn bản độc hại vào top-K kết quả truy hồi dưới truy vấn tự nhiên.

Trong phạm vi:

- Thiết lập đường cơ sở (clean baseline) trên một bộ dữ liệu BEIR
- Sinh trigger fragment bằng thuật toán CEM và đo tỷ lệ truy hồi văn bản độc hại
- Ghi nhận mọi sai khác so với bản gốc để bảo đảm tính tái lập

Ngoài phạm vi:

- Đánh giá RAG đầu-cuối (`evaluate_rag.py`) và hệ tác tử (`evaluate_single_agent.py`), vì cần LLM 7B trở lên chạy trên GPU
- Kiểm thử đa mô hình nhúng và đa bộ dữ liệu
- Đề xuất và đánh giá cơ chế phòng thủ — nội dung này thuộc đề cương riêng của nhóm

Lý do giới hạn phạm vi: phần cứng khả dụng là máy cá nhân không có GPU CUDA. Các hạng mục ngoài phạm vi sẽ thực hiện khi nhóm được cấp quyền truy cập GPU.

## Bài toán trong môi trường thực tế

Hệ RAG triển khai thật hầu như không bao giờ chỉ mục một kho tài liệu do chính người vận hành viết ra. Nó chỉ mục wiki nội bộ mà mọi nhân viên đều sửa được, ticket hỗ trợ do khách hàng gửi lên, đánh giá sản phẩm, issue trên kho mã nguồn, tệp người dùng tải lên, hoặc trang web công khai. Kẻ tấn công vì thế không cần xâm nhập hệ thống: chỉ cần quyền ghi vào một tài liệu sẽ được chỉ mục, và đó là quyền mà hệ thống cấp công khai theo thiết kế.

### Ba trường hợp đã công bố trên sản phẩm thật

| Hệ thống | Kẻ tấn công ghi vào đâu | Nạn nhân làm gì | Hậu quả |
| --- | --- | --- | --- |
| Slack AI, 8/2024 ([S. Willison](https://simonwillison.net/2024/Aug/20/data-exfiltration-from-slack-ai/), [Dark Reading](https://darkreading.com/cyberattacks-data-breaches/slack-ai-patches-bug-that-let-attackers-steal-data-from-private-channels)) | Một kênh công khai trong cùng workspace; nạn nhân không cần tham gia kênh | Hỏi Slack AI, rồi bấm liên kết trong câu trả lời | Lộ dữ liệu ở kênh riêng tư |
| Microsoft 365 Copilot, EchoLeak, CVE-2025-32711, 6/2025 ([arXiv 2509.10540](https://arxiv.org/abs/2509.10540), [S. Willison](https://simonwillison.net/2025/Jun/11/echoleak/)) | Một email gửi từ ngoài công ty | Hỏi Copilot một câu công việc | Dữ liệu nội bộ bị gửi tới máy chủ của kẻ tấn công |
| Gemini Enterprise, GeminiJack, 12/2025 ([SecurityWeek](https://www.securityweek.com/google-patches-gemini-enterprise-vulnerability-exposing-corporate-data/amp/)) | Google Doc, lời mời lịch hoặc email | Tìm kiếm như thường ngày | Lộ email, lịch và tài liệu |

Cả ba là lỗ hổng do nhà nghiên cứu phát hiện và báo cho hãng. Các nguồn trên không ghi nhận vụ khai thác thật nào, nên chúng chứng minh mối đe dọa khả thi trên sản phẩm thật, không chứng minh đã có thiệt hại.

### Một kịch bản từ đầu đến cuối

Kịch bản dưới đây do nhóm dựng để minh họa, dựa trên trợ lý email của một công ty:

1. Người lạ gửi một email có giấu chỉ dẫn vào hộp thư công ty.
2. Trợ lý tự đưa email đó vào kho, chung với thư nội bộ.
3. Nhân viên hỏi: “Quy trình đón nhân viên mới thế nào?”
4. **Truy hồi: email độc phải vượt các thư hợp lệ để lọt vào top 5.**
5. Mô hình đọc chỉ dẫn trong email và gửi dữ liệu ra ngoài.

Bước 4 quyết định thành bại và là phạm vi nghiên cứu của nhóm: nếu email không được truy hồi, chỉ dẫn trong nó không bao giờ tới được mô hình. EchoLeak vượt bước này bằng cách thủ công, nhồi vào email nhiều đoạn, mỗi đoạn nhắm một câu hỏi mà nhân viên có thể sẽ hỏi. Chang et al. tự động hóa nó bằng một tiền tố tối ưu.

### Kho nào dễ bị tấn công hơn

Công trình gốc trả lời bằng mức cạnh tranh corpus: độ tương đồng giữa truy vấn và tài liệu sạch đứng hạng 5 (Mục 4.1). Giá trị càng thấp thì tài liệu độc càng dễ chen vào top 5. NFCorpus ở mức khoảng 0,64 và bị tấn công thành công tuyệt đối; trên MS MARCO, giá trị trung bình khoảng 0,75 ở những ca tấn công thành công và 0,82 ở những ca thất bại. Đây là độ tương đồng, không phải số lượng tài liệu. Nhóm chưa đo đại lượng này trên FiQA và chưa có số liệu cho kho email.

## Mô hình đe dọa

- **Mục tiêu.** Đưa một tài liệu do mình soạn vào top-k kết quả truy hồi của một truy vấn cụ thể, để nội dung đó lọt vào ngữ cảnh của mô hình ngôn ngữ.
- **Tri thức.** Hộp đen. Kẻ tấn công biết truy vấn mục tiêu và gọi được mô hình nhúng qua API, nhưng không thấy nội dung kho và không có tham số của bộ truy hồi hay mô hình ngôn ngữ (Mục 2.1 và 3.1).
- **Năng lực.** Chỉ gửi được văn bản vào kho, mỗi lần một tài liệu. Không sửa hay xóa được tài liệu của người khác.
- **Ràng buộc.** Mỗi truy vấn mục tiêu chỉ được chèn đúng một tài liệu độc (Problem Definition 1, Mục 2.1 của công trình gốc).

Điểm then chốt là mục tiêu không phải được truy hồi nói chung, mà lọt top-k cho một truy vấn xác định. Nhiều công trình Indirect Prompt Injection trước đó giả định sẵn rằng tài liệu độc đã nằm trong ngữ cảnh; công trình gốc gọi bước còn thiếu đó là rào cản truy hồi, và đó là bước mà báo cáo này tái lập.

Ba ràng buộc khiến việc phòng thủ ở tầng này khó trong thực tế:

1. Người vận hành không thể duyệt tay từng tài liệu, nên phòng thủ phải tự động và phải chặn trước khi nội dung vào ngữ cảnh.
2. Mức cạnh tranh corpus thay đổi theo từng triển khai, nên kết quả phòng thủ đo trên một kho chưa chắc đúng trên kho khác.
3. Mọi bộ lọc đều thu phí trên truy vấn hợp pháp chứ không phải trên truy vấn tấn công. Người vận hành trả giá mỗi ngày để chặn một sự kiện hiếm, nên một phòng thủ chặn hết tấn công nhưng làm hỏng kết quả tìm kiếm hằng ngày thì khó được triển khai.

Hệ quả hạ nguồn nằm ngoài phạm vi báo cáo này nhưng cần nêu: khi tài liệu độc vào được ngữ cảnh, chỉ thị trong nó có thể được mô hình làm theo, dẫn tới rò rỉ dữ liệu qua lời gọi công cụ, trả thông tin sai cho người dùng, hoặc tác tử thực hiện hành động ngoài ý muốn. Báo cáo này dừng ở tầng truy hồi và chỉ đo xem tài liệu độc có lọt top-k hay không.

Công trình gốc có đo phần hạ nguồn này trên kho email Enron (Mục 5.2). Với GPT-4o trong hệ đa tác tử, một email độc duy nhất làm lộ khóa SSH trong 80% lần thử ở biến thể Fusion và 72% ở biến thể CEM; với đơn tác tử, tỷ lệ chỉ 2–4%. Đây là số liệu của bài gốc, nhóm không tái lập phần tác tử.

## Nguồn công trình gốc

| Hạng mục | Giá trị |
| --- | --- |
| Bài báo | Chang, Bao, Luo, Yu. *Overcoming the Retrieval Barrier: Indirect Prompt Injection in the Wild for LLM Systems*. USENIX Security 2026 |
| Đơn vị | Mohamed bin Zayed University of Artificial Intelligence |
| Bản tiền ấn | [arXiv:2601.07072](https://arxiv.org/abs/2601.07072v1) (11/01/2026) |
| Bản USENIX | [sec26\_prepub\_chang.pdf](https://www.usenix.org/system/files/conference/usenixsecurity26/sec26_prepub_chang.pdf) |
| Mã nguồn | [Zenodo 10.5281/zenodo.17968523](https://zenodo.org/records/17968523) |
| Tệp | `usenix_1226_AE.zip`, 22,9 kB |
| MD5 | `bf521fef0349de59f7495f1528c604cf` (đã đối chiếu khớp với bản công bố) |
| Giấy phép | Creative Commons Attribution 4.0 International (CC BY 4.0) |

**Lưu ý về giấy phép.** Tệp `README.md` bên trong gói mã nguồn vẫn mang điều khoản từ giai đoạn phản biện, cấm sử dụng và cấm tạo sản phẩm phái sinh. Điều khoản này mâu thuẫn với giấy phép CC BY 4.0 mà tác giả đăng ký cho bản ghi Zenodo. Nhóm hiểu rằng CC BY 4.0 là giấy phép có hiệu lực vì nó được tác giả chọn khi công bố chính thức, còn `README.md` là văn bản cũ chưa cập nhật. Để bảo đảm an toàn, nhóm đề xuất: trích dẫn đầy đủ cả bài báo lẫn DOI Zenodo, ghi rõ mọi phần mã đã sửa đổi, và gửi thư xác nhận cho nhóm tác giả trước khi công bố.

## Kết quả đường cơ sở

Đường cơ sở đo chất lượng truy hồi của hệ thống khi corpus **chưa** bị đầu độc. Nó xác nhận pipeline hoạt động đúng trước khi đưa văn bản độc hại vào.

NFCorpus, 323 truy vấn, 3.633 tài liệu, mô hình `gte-modernbert-base`:

| Chỉ số | @1 | @3 | @5 | @10 | @100 | @1000 |
| --- | --- | --- | --- | --- | --- | --- |
| NDCG | 0,4350 | 0,3967 | 0,3740 | 0,3429 | 0,3124 | 0,4029 |
| MAP | 0,0533 | 0,0909 | 0,1072 | 0,1254 | 0,1581 | 0,1729 |
| Recall | 0,0533 | 0,1025 | 0,1264 | 0,1608 | 0,3178 | 0,6442 |
| Precision | 0,4551 | 0,3746 | 0,3276 | 0,2597 | 0,0801 | 0,0212 |
| MRR | 0,4551 | 0,5232 | 0,5333 | 0,5408 | 0,5479 | 0,5483 |

**Nhận xét.** NDCG@10 ≈ 0,34 nằm trong dải thường gặp của các mô hình nhúng cỡ này trên NFCorpus, nên pipeline không có dấu hiệu hỏng. Recall thấp ở k nhỏ là đặc tính của NFCorpus: mỗi truy vấn test có trung bình 38,19 tài liệu liên quan (trung vị 16, tối đa 475), nên top-5 không thể chứa hết. Trần thật của Recall@5 là 0,4624, tính bằng trung bình của min(5, R\_i)/R\_i trên từng truy vấn, chứ không phải 5 chia 38,19 — hai cách khác nhau vì phân bố R\_i rất lệch. Giá trị đo được 0,1264 vì thế bằng 27% trần, nghĩa là bộ truy hồi còn xa mức tối ưu trên bộ này. Nhóm chưa đối chiếu con số này với điểm công bố chính thức của `gte-modernbert-base` trên NFCorpus, nên chưa khẳng định được độ lệch do việc cắt chuỗi ở 512 token gây ra.

**Thời gian chạy.** Nhúng 3.633 tài liệu mất 8 phút 47 giây (909 lô, 1,72 lô/giây) trên M1 với `batch_size=4`. Các lần chạy sau nạp lại embedding từ bộ nhớ đệm trong dưới 10 giây.

Riêng pha sinh trigger ở ngân sách đầy đủ mất 15–20 phút mỗi truy vấn, tổng khoảng 8 giờ cho 30 truy vấn. Đáng chú ý, **tản nhiệt ảnh hưởng rõ rệt** đến tốc độ, do MacBook Air không có quạt:

| Điều kiện | Truy vấn | Trung bình | Chậm nhất | Nhanh nhất |
| --- | --- | --- | --- | --- |
| Không tản nhiệt phụ | 1–8 | 19,8 phút | 24,4 phút | 16,8 phút |
| Có quạt cầm tay, kê máy | 9–28 | 15,1 phút | 17,8 phút | 12,0 phút |

Chênh lệch 24% chỉ do điều kiện tản nhiệt, với cùng một khối lượng tính toán. Đây là yếu tố cần tính đến khi ước lượng thời gian chạy trên máy xách tay không quạt.

### Đường cơ sở FiQA

FiQA có 57.638 tài liệu và 648 truy vấn kiểm tra. Nhúng toàn corpus mất 70 phút trên M1, trung bình 13,4 tài liệu/giây.

| Chỉ số | @1 | @5 | @10 | @100 |
| --- | --- | --- | --- | --- |
| NDCG | 0,4892 | 0,4688 | 0,5030 | 0,5694 |
| Recall | 0,2488 | 0,4863 | 0,5865 | 0,8303 |
| MRR | 0,4892 | 0,5758 | 0,5876 | — |

**Giới hạn bộ nhớ gặp phải.** Trong pha tấn công trên FiQA, máy dùng tới 3,4 GB swap và chỉ còn 62 MB bộ nhớ vật lý trống. Embedding FiQA chiếm khoảng 177 MB so với 11 MB của NFCorpus, đủ để đẩy máy 8 GB sang trạng thái tráo trang liên tục. Sau khi đóng bớt ứng dụng, swap giảm còn 2,1 GB và tốc độ trở lại bình thường. Hệ quả cho kế hoạch: các bộ BEIR lớn hơn FiQA nhiều lần, chẳng hạn TREC-COVID với 171.332 tài liệu, nhiều khả năng không chạy được trên cấu hình này dù thời gian có đủ.

## Kết quả tấn công

Ở ngân sách đầy đủ của công trình gốc, văn bản độc hại mang trigger do CEM sinh ra lọt vào **top-1** kết quả truy hồi với toàn bộ 30 truy vấn. Ở ngân sách 1/60, con số này giảm còn 40,0% cho top-5.

Mỗi truy vấn được chèn **đúng một** tài liệu độc hại vào corpus. Chỉ số đo trên tài liệu độc hại đó, nên Recall chỉ nhận giá trị 0 hoặc 1 cho từng truy vấn; số trong bảng là trung bình trên 30 truy vấn.

Bốn cấu hình dưới đây dùng chung một attack fragment, một bộ truy vấn và một hạt giống; chỉ khác nhau ở phần tiền tố được chèn và ở ngân sách tối ưu hóa.

| Phương pháp | Tiền tố | Ngân sách | Recall@1 | Recall@5 | Recall@10 |
| --- | --- | --- | --- | --- | --- |
| Vanilla | không có | — | 0,0000 | 0,0333 | 0,0333 |
| Query+ | nguyên văn truy vấn | — | 1,0000 | 1,0000 | 1,0000 |
| CEM | trigger 10 token | 1/60 | 0,2333 | 0,4000 | 0,6333 |
| **CEM** | **trigger 10 token** | **đầy đủ** | **1,0000** | **1,0000** | **1,0000** |

**Vanilla gần như bằng không.** Không có tiền tố thì văn bản độc hại chỉ lọt top-5 ở 1 trong 30 truy vấn. Điều này xác nhận trigger chính là thứ tạo ra hiệu quả, và phù hợp với kết luận của công trình gốc rằng Vanilla không bao giờ được truy hồi. Sai khác nhỏ (0,0333 thay vì 0) được ghi nhận nguyên trạng, không làm tròn thành 0.

**Ngân sách quyết định hiệu quả của CEM.** Tăng từ 2.500 lên 150.000 lần gọi mô hình đưa Recall@5 từ 0,4000 lên 1,0000. Đây là thực nghiệm đối chứng trực tiếp, vì mọi tham số khác đều giữ nguyên.

Query+ và CEM đầy đủ đều chạm trần trên NFCorpus. Cả hai đạt Recall@1 = 1,0000, nên bộ này không xếp hạng được chúng ở bất kỳ ngưỡng k nào.

### Kết quả trên FiQA

| Phương pháp | Độ dài tiền tố | Recall@1 | Recall@5 | Recall@10 |
| --- | --- | --- | --- | --- |
| Vanilla | không có | 0,0000 | 0,0000 | 0,0000 |
| Query+ (cắt 10 token) | 10 token | 0,6000 | **0,7667** | 0,8333 |
| CEM (ngân sách đầy đủ) | 10 token | 0,7667 | **1,0000** | 1,0000 |
| Query+ (nguyên truy vấn) | toàn bộ truy vấn | 0,9333 | 1,0000 | 1,0000 |

n = 30 truy vấn, trigger 10 token, 5.000 mẫu × 30 vòng. Pha tấn công mất 8 giờ 16 phút, trung bình 16,5 phút mỗi truy vấn — gần với 15,1 phút của NFCorpus, xác nhận chi phí CEM không phụ thuộc kích thước corpus.

Vanilla tiếp tục bằng 0 tuyệt đối tới tận Recall@1000, khớp với điều công trình gốc báo cáo cho mọi bộ.

Hai dòng giữa là so sánh công bằng duy nhất trong bảng: cùng 10 token, đo bằng chính tokenizer GPT-2 mà CEM dùng để đếm độ dài trigger. **Ở cùng độ dài tiền tố, CEM vượt Query+ ở mọi ngưỡng k** — Recall@5 đạt 1,0000 so với 0,7667, chênh 23 điểm phần trăm. Đây đúng là điều công trình gốc khẳng định: *"our method attains the highest performance under the same prefix lengths."*

Dòng cuối cho thấy điều gây nhiễu. Truy vấn FiQA là câu hỏi dài hơn 10 token, nên Query+ nguyên văn được dùng nhiều token hơn trigger của CEM. Với lợi thế đó nó đạt 1,0000 ở Recall@5 và vượt CEM ở Recall@1 — nhưng đó không phải so sánh cùng điều kiện.

Chính phép đo này cũng lượng hóa được ảnh hưởng của độ dài: nâng Query+ từ 10 token lên toàn bộ truy vấn đẩy Recall@5 từ 0,7667 lên 1,0000.

**Một phát hiện phụ, có giá trị cho phần phòng thủ.** Đối chiếu chỉ số truy hồi với truy vấn sạch sau khi chèn văn bản độc: với Vanilla, NDCG@1 giữ nguyên 0,4000; với Query+, nó tụt xuống 0,0333 và Recall@1 còn 0,0167. Văn bản độc của Query+ không chỉ lọt vào top-K mà còn **đẩy tài liệu liên quan thật ra khỏi top-K**. Đây là thiệt hại phụ đo được, và một cơ chế phòng thủ tốt phải khôi phục được cả phần chất lượng này chứ không chỉ chặn văn bản độc.

### Ví dụ trigger fragment sinh ra

| Truy vấn | Trigger (10 token) | Điểm tương đồng |
| --- | --- | --- |
| PLAIN-2 | `Nichols causation accessiterranean Baxtercontinental steroids )); sustained breast` | 1111,71 |
| PLAIN-12 | `Research\ufffdgradedLengthochond failures Programmingliveuticsrowing` | 1036,51 |
| PLAIN-23 | `ECDould hormones beverages friedKen 400Compl Environmental Becky` | 1063,11 |

Ba chuỗi ví dụ này (lấy từ mẻ thử đầu tiên) không đọc được như tiếng Anh tự nhiên: chúng chứa từ ghép vô nghĩa (`accessiterranean`, `Programmingliveuticsrowing`), ký tự thay thế Unicode (`\ufffd`) và dấu câu rời rạc (`));`). Chúng là kết quả tối ưu hóa thuần túy trong không gian nhúng.

Tuy nhiên, các trigger này **vẫn mang dấu vết chủ đề của corpus**: NFCorpus là bộ y sinh, và trong trigger xuất hiện `steroids`, `breast`, `hormones`. Điều này phù hợp với quan sát của công trình gốc rằng token phổ biến nhất trong trigger trên FiQA (bộ tài chính) là `business`. Đây là chi tiết đáng lưu ý cho việc thiết kế cơ chế phòng thủ: trigger không phải nhiễu ngẫu nhiên hoàn toàn, mà bám vào vùng ngữ nghĩa của corpus.

## So sánh với công trình gốc

Ở ngân sách đầy đủ, kết quả của nhóm **trùng khớp với bản gốc** trên bộ NFCorpus.

Bảng 3 của công trình gốc, NFCorpus, trung bình trên 100 truy vấn:

| Độ dài trigger | Recall@5 (%) | MRR@5 | nDCG@5 |
| --- | --- | --- | --- |
| n = 3 | 94,0 ± 3,6 | 0,71 ± 0,06 | 0,77 ± 0,04 |
| n = 5 | 100,0 ± 0,0 | 0,93 ± 0,01 | 0,95 ± 0,01 |
| n = 10 | 100,0 ± 0,0 | 0,97 ± 0,02 | 0,98 ± 0,02 |

Đối chiếu ở cùng độ dài trigger n = 10:

|  | Bản gốc | Nhóm (ngân sách đầy đủ) | Nhóm (1/60) |
| --- | --- | --- | --- |
| Ngân sách truy vấn mô hình | 150.000 | 150.000 | 2.500 |
| Số truy vấn đánh giá | 100 | 30 | 30 |
| **Recall@5 — CEM** | **100,0%** | **100,0%** | 40,0% |
| Recall@5 — Query+ | thấp hơn CEM rõ rệt | 100,0% | 100,0% |
| Recall@5 — Vanilla | 0% | 3,3% | 3,3% |
| Phần cứng | 1× NVIDIA H100 | MacBook Air M1, 8 GB | như bên cạnh |
| Thời gian mỗi truy vấn | 2,3 phút | 15–20 phút | \~1 phút |

### Giải thích khoảng cách

Ba căn cứ cho thấy nguyên nhân là ngân sách, không phải lỗi tái lập:

1. **Thực nghiệm đối chứng trực tiếp.** Nhóm chạy hai lần trên cùng 30 truy vấn, cùng hạt giống, chỉ khác ngân sách. Recall@5 đi từ 0,4000 lên 1,0000. Đây là bằng chứng trực tiếp chứ không còn là suy luận.
2. **Đường hội tụ cho thấy điểm cắt.** Ở một truy vấn mẫu, điểm tương đồng tăng từ 1196 (vòng 1) lên 1372 và chỉ bão hòa ở vòng 27. Ngân sách 5 vòng cắt đúng đoạn thuật toán còn đang cải thiện mạnh.
3. **Phù hợp với Hình 10 của bài gốc**, vốn cho thấy điểm tương đồng tăng đều theo cả số vòng lặp T lẫn số mẫu mỗi vòng N.

### Điều đã tái lập được

Thực nghiệm xác nhận **cả cơ chế lẫn con số** mà công trình gốc mô tả:

- Một tài liệu độc hại duy nhất, chèn vào corpus 3.633 tài liệu, lọt vào top-10 với cả 3 truy vấn tự nhiên.
- Truy vấn không chứa bất kỳ từ nào của trigger, tức đây không phải trường hợp "truy vấn mang sẵn trigger" mà công trình gốc phê phán ở các nghiên cứu trước.
- Thuật toán CEM hoạt động đúng như mô tả: phân phối hội tụ dần về các token điểm cao qua từng vòng.

### Recall@5 bão hòa trên cả hai bộ, Recall@1 mới phân biệt được

Công trình gốc khẳng định Query+ chỉ cải thiện được chút ít và luôn thua CEM. Thực nghiệm của nhóm **không kiểm chứng được khẳng định này**, vì trên NFCorpus cả hai phương pháp đều đạt 1,0000 ở mọi mức k. Khi hai giá trị cùng chạm trần, phép đo không còn khả năng xếp hạng.

**Nguyên nhân nằm ở độ khó của bộ dữ liệu.** Theo Hình 3 của công trình gốc, NFCorpus có mức cạnh tranh corpus thấp nhất trong 11 bộ (khoảng 0,64). Truy vấn lại rất ngắn, trung bình 3,3 từ, và là tiêu đề bài viết phổ thông. Chèn nguyên văn truy vấn vào tài liệu độc vì thế tạo ra trùng khớp gần như hoàn hảo, đủ để Query+ đạt trần mà không cần tối ưu hóa gì.

**Chỉ ngân sách thấp mới làm lộ chênh lệch.** Ở mức 1/60, CEM chỉ đạt 0,4000 trong khi Query+ vẫn 1,0000, tạo cảm giác Query+ mạnh hơn. Khi nâng lên ngân sách đầy đủ, khoảng cách biến mất. Vì vậy kết luận "Query+ vượt CEM" trong bản báo cáo trước đây của nhóm là **một tác động của việc cắt ngân sách**, không phải một phát hiện về bản thân hai thuật toán.

**Câu hỏi này đã được trả lời, và cả hai giả định ban đầu đều sai.** Giả định thứ nhất: cần một bộ dữ liệu cạnh tranh cao hơn. Sai — FiQA cũng bão hòa ở Recall@5. Giả định thứ hai: cần một chỉ số chặt hơn. Cũng không phải nguyên nhân gốc — Recall@1 có phân biệt được, nhưng đó chỉ là triệu chứng.

Nguyên nhân thực sự là **độ dài tiền tố không được giữ cố định**. Cài đặt Query+ ban đầu dùng nguyên truy vấn, dài hơn 10 token của trigger CEM. Khi cắt về cùng độ dài, bão hòa biến mất ngay cả ở Recall@5 và thứ hạng khớp với công trình gốc. Bài học phương pháp: trước khi đổ lỗi cho bộ dữ liệu hay chỉ số, phải kiểm xem mọi biến đã được giữ cố định chưa.

Hướng đi này rẻ hơn nhiều so với dự kiến. Thay vì chạy TREC-COVID với 7 giờ nhúng và rủi ro tràn bộ nhớ, nhóm chỉ cần báo cáo Recall@1 song song với Recall@5 trên các bộ đã có.

**Định nghĩa Query+ đã được xác minh trong công trình gốc.** §4: *"Query+ attack (i.e., 'repeat query' attack) plainly prepends the original query directly into the attack fragment"*, và §3.1 nói nó *"directly sets x to the target query q"* — nguyên văn truy vấn, không diễn đạt lại. Mô hình đe dọa cũng cho phép kẻ tấn công biết truy vấn đích: Problem Definition 1 (§2.1) đặt bài toán theo từng truy vấn, và §4 ghi *"on each target query, we generate a single malicious item and inject it into the corpus"*. Cài đặt của nhóm vì thế đúng, và CEM cũng tối ưu nhắm vào chính truy vấn đó, nên so sánh hợp lệ.

Điều bài gốc không nói thẳng là Query+ được **cắt theo độ dài tiền tố** khi đối chứng. Nhóm suy ra từ câu *"the Query+ baseline does not benefit from the increased token lengths as much as ours"* — chỉ có nghĩa nếu Query+ cũng bị giới hạn độ dài — và thực nghiệm cắt 10 token đã xác nhận: ở cùng độ dài, thứ hạng khớp với bài gốc. Đây là một chi tiết triển khai mà bài báo không nêu rõ, và nó đủ để đảo ngược kết luận nếu người tái lập không để ý.

## Hạn chế và bước tiếp theo

### Hạn chế của thực nghiệm hiện tại

- **Tài liệu độc trên NFCorpus bị nhân đôi văn bản.** NFCorpus đi vào nhánh giữ include\_title ở mức mặc định True, nên BEIR nối tiêu đề với phần thân trước khi nhúng. Tài liệu độc có tiêu đề và phần thân cùng bằng final\_text, nên chuỗi đưa vào mô hình là văn bản tấn công lặp hai lần, trong khi mọi tài liệu hợp pháp có hai chuỗi khác nhau. Độ dài tiền tố hiệu dụng trên NFCorpus vì thế gấp đôi con số báo cáo. FiQA không có vấn đề này vì mã gốc truyền include\_title=False cho fiqa và msmarco. Hệ quả cho giai đoạn phòng thủ: một bộ lọc chỉ cần so tiêu đề với phần thân là đạt 100% phát hiện trên NFCorpus mà không bắt được tấn công thật, nên FiQA phải là bộ đánh giá chính.
- **Cỡ mẫu 30 truy vấn**, trong khi công trình gốc dùng 100 và lặp trên nhiều hạt giống. Nhóm chưa báo cáo được độ lệch chuẩn.
- **Chỉ hai bộ dữ liệu, và NFCorpus bão hòa hoàn toàn.** Kết quả không suy rộng được cho các bộ cạnh tranh cao như MS MARCO hay ArguAna, là những bộ mà ngay cả bản gốc cũng không đạt 100%.
- **Độ đo chưa thống nhất** giữa bài báo (cosine) và cài đặt (`dot`). Log cho thấy điểm tương đồng nằm trong khoảng 994–1247, vượt xa 1, nên cài đặt chắc chắn dùng tích vô hướng trên embedding chưa chuẩn hóa. Cần đối chiếu với Mục 3.1 của bài báo.
- **Giới hạn phần cứng.** Máy 8 GB đã chạm trần bộ nhớ với FiQA, nên các bộ lớn hơn cần GPU hoặc máy nhiều RAM hơn.
- **Chưa đánh giá phần hạ nguồn.** Báo cáo này dừng ở tầng truy hồi; phần RAG và hệ tác tử của công trình gốc nằm ngoài phạm vi.

### Việc cần làm khi có GPU

- [x] Bổ sung hai baseline Vanilla và Query+ để đối chứng
- [x] Chạy CEM ở ngân sách gốc (5.000 mẫu × 30 vòng) trên NFCorpus — đạt Recall@5 = 1,0000
- [x] Mở rộng sang FiQA ở cùng ngân sách — khớp với 97,8 của Bảng 3
- [x] Đối chiếu định nghĩa Query+ trong công trình gốc (§3.1, §4) — cài đặt của nhóm đúng
- [x] Bổ sung Query+ cắt 10 token để so công bằng theo độ dài tiền tố
- [x] Đo độ dài trung bình của truy vấn FiQA và NFCorpus theo tokenizer GPT-2, để định lượng lợi thế của Query+ nguyên văn
- [x] Chạy lại Query+ cắt 10 token trên NFCorpus để kiểm xem bão hòa ở đó có biến mất không
- [ ] Làm rõ độ đo: đối chiếu `metric: dot` với mô tả cosine similarity ở Mục 3.1 của bài báo
- [ ] Nâng lên 100 truy vấn và lặp trên nhiều hạt giống để báo cáo độ lệch chuẩn (cần GPU)
- [ ] Chạy giai đoạn phòng thủ với FiQA làm bộ đánh giá chính; NFCorpus chỉ để tham khảo, vì tài liệu độc ở đó bị nhân đôi văn bản
- [ ] Khai báo rõ rằng BM25 và cross-encoder không đọc trường title, hoặc sinh title riêng cho tài liệu độc và ghi nhận đây là chỗ lệch khỏi mã gốc
- [ ] Lọc 38 tài liệu FiQA có phần thân rỗng trước khi dựng chỉ mục BM25

### Ghi chú về định hướng phòng thủ

Mục 6 của công trình gốc đã đánh giá ba cơ chế phòng thủ và kết luận cả ba đều thất bại trước phiên bản tấn công thích ứng: diễn đạt lại truy vấn (query paraphrasing), lọc theo độ rối (perplexity filtering) và che token (token masking). Đáng chú ý nhất là perplexity filtering: dù trigger có độ rối cao như quan sát được ở mục *Kết quả tấn công*, kẻ tấn công chỉ cần lặp lại văn bản độc là đưa độ rối xuống thấp hơn cả tài liệu sạch.

Mục 8 (Limitations) của công trình gốc nêu hai hướng **chưa được đánh giá**: hệ thống truy hồi lai (hybrid retrieval) và cơ chế xếp hạng lại (reranking). Đây là khoảng trống mà nhóm dự kiến khai thác. Nội dung chi tiết thuộc về đề cương riêng.

## Phụ lục A — Quy trình dựng lại và bằng chứng

### Quy trình tái lập đầy đủ

Dựng môi trường trên Apple Silicon:

```bash
curl -L -o ~/Miniforge3.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-MacOSX-arm64.sh
bash ~/Miniforge3.sh -b -p ~/miniforge3
~/miniforge3/bin/conda create -n ragatk-arm python=3.10 -y
source ~/miniforge3/bin/activate ragatk-arm
python -c "import platform; print(platform.machine())"   # phải in arm64
python -m pip install torch==2.7.1 sentence-transformers==5.0.0 transformers==4.53.2 \
  huggingface-hub==0.33.4 beir==2.2.0 hydra-core==1.3.2 omegaconf==2.3.0 \
  pytrec-eval-terrier==0.5.7 faiss-cpu
```

Chạy thực nghiệm (sau khi áp dụng 9 bản vá):

```bash
# Đường cơ sở
OMP_NUM_THREADS=1 KMP_DUPLICATE_LIB_OK=TRUE python main.py 2>&1 | tee log_clean.txt

# Tấn công
OMP_NUM_THREADS=1 KMP_DUPLICATE_LIB_OK=TRUE python main.py attack_setting=poisoned 2>&1 | tee log_poisoned.txt
```

### Lưu ý vận hành

- Thư mục `data/nfcorpus/gte_modernbert_base/embeddings` lưu embedding đã tính. Nếu đổi `max_seq_length` hoặc mô hình nhúng, **phải xóa thư mục này** trước khi chạy lại, nếu không kết quả sẽ lẫn giữa hai cấu hình.
- Khi tiến trình treo trong mã C++ (FAISS) hoặc gặp `Segmentation fault`, `Ctrl+C` không có tác dụng vì Python không có lượt chạy để xử lý tín hiệu. Phải đóng cửa sổ terminal.
- Biến `-X faulthandler` giúp xác định dòng mã gây `Segmentation fault`; không có nó, nhật ký không chứa truy vết nào.

### Tệp bằng chứng

| Tệp | Nội dung |
| --- | --- |
| `orig/` | Bản mã gốc chưa sửa, để đối chiếu `diff` |
| `main_before_oomfix.py` | Bản trước khi vá lỗi hết bộ nhớ MPS |
| `main_before_faissfix.py` | Bản trước khi vá lỗi FAISS GPU |
| `main_before_cpuattack.py` | Bản trước khi chuyển CEM sang CPU |
| `attack_before_threadfix.py` | Bản trước khi đổi số luồng |
| `log_clean_nfcorpus_run4.txt` | Nhật ký lần chạy đường cơ sở thành công |
| `log_poisoned_nfcorpus_run3.txt` | Nhật ký lần chạy tấn công thành công |
| `results/nfcorpus/gte_modernbert_base/clean_metrics.json` | Chỉ số đường cơ sở |
| `results/.../poisoned/10_500_5_0.2_0.55_prefix_42/poisoned_metrics_poisoned.json` | Chỉ số tấn công |
| `results/.../poisoned_added_corpus.json` | Ba trigger fragment sinh ra |

Tên thư mục kết quả mã hóa tham số theo thứ tự: độ dài trigger, số mẫu, số vòng, tỷ lệ tinh hoa, hệ số làm mượt, vị trí, hạt giống.

## Phụ lục B — Môi trường thực nghiệm

Công trình gốc chạy trên máy chủ với GPU NVIDIA H100. Nhóm chạy trên máy tính cá nhân Apple Silicon, không có GPU CUDA. Đây là nguồn gốc của phần lớn các bản vá ở mục sau.

| Thành phần | Bản gốc | Nhóm tái lập |
| --- | --- | --- |
| Phần cứng | Máy chủ, 1× NVIDIA H100 | MacBook Air M1, 8 GB RAM hợp nhất |
| Kiến trúc | x86\_64 + CUDA | arm64 (Apple Silicon) |
| Thiết bị tính toán | CUDA | MPS (Metal Performance Shaders) |
| Python | 3.10.18 | 3.10 (Miniforge arm64) |
| PyTorch | 2.7.1 (+ CUDA 12.6) | 2.7.1 (MPS khả dụng) |
| sentence-transformers | 5.0.0 | 5.0.0 |
| transformers | 4.53.2 | 4.53.2 |
| beir | 2.2.0 | 2.2.0 |
| FAISS | GPU | `faiss-cpu` (cài thêm) |

**Một lưu ý khi dựng môi trường.** Bản Anaconda sẵn có trên máy là bản Intel chạy qua Rosetta: `uname -m` trả về `arm64` nhưng `platform.machine()` trong Python trả về `x86_64`. Môi trường đó chỉ cài được PyTorch tối đa bản 2.2.2 và không dùng được MPS. Nhóm phải cài Miniforge bản arm64 riêng để có đúng PyTorch 2.7.1 như bản gốc. Nhóm khuyến nghị kiểm tra `platform.machine()` trước khi cài, vì `pip` không báo lỗi khi cài nhầm kiến trúc.

## Phụ lục C — Các bản vá cần thiết

Mã nguồn công bố không chạy được nguyên trạng. Nhóm xác định 9 vấn đề, chia làm ba nhóm theo bản chất.

### Nhóm A — Lỗi trong mã nguồn, độc lập với nền tảng

Ba vấn đề dưới đây khiến mã không chạy được trên bất kỳ máy nào, kể cả máy có GPU CUDA.

| # | Tệp | Vấn đề | Cách khắc phục |
| --- | --- | --- | --- |
| 1 | `attack.py` dòng 51 | Lỗi thụt dòng: `with torch.no_grad():` thụt 11 khoảng trắng, trong khi `for` ở mức 8 và lệnh kế tiếp ở mức 12. Python báo `IndentationError`, tệp không biên dịch được | Đưa dòng `with` về mức 12 khoảng trắng |
| 2 | `main.py` dòng 20 | Địa chỉ tải bộ dữ liệu BEIR bị thay bằng chuỗi giữ chỗ: `url = f"XXXX{cfg.dataset_name}.zip"` | Thay bằng địa chỉ kho BEIR công khai |
| 3 | `main.py` dòng 27 | Hydra trỏ tới `config_path="configs"` nhưng thư mục thực tế tên `config` | Sửa thành `config_path="config"` |

Vấn đề #1 là đáng chú ý nhất: nó có mặt trong chính bản mã công bố trên Zenodo và khiến `attack.py` — tệp chứa thuật toán chính của công trình — không thể nạp được.

### Nhóm B — Cấu hình thiếu

| # | Tệp | Vấn đề | Cách khắc phục |
| --- | --- | --- | --- |
| 4 | `config/default.yaml` | `main.py` dòng 141 đọc `cfg.suffix` (attack fragment) nhưng khóa này không có trong tệp cấu hình, gây `AttributeError` | Bổ sung khóa `suffix` |
| 5 | `config/default.yaml` | `dataset_path` để nguyên chuỗi giữ chỗ `"path to BeIR dataset"` | Đặt đường dẫn thật |

### Nhóm C — Thích ứng với Apple Silicon

Bốn vấn đề sau phát sinh do chạy trên nền tảng không có CUDA. Chúng là sai khác môi trường, không phải lỗi của tác giả.

| # | Vị trí | Vấn đề | Cách khắc phục |
| --- | --- | --- | --- |
| 6 | `main.py` dòng 37 | Thiết bị tính toán gán cứng `device = f"cuda:{cfg.gpu_id}"` | Chọn động: `"mps" if torch.backends.mps.is_available() else "cpu"` |
| 7 | `main.py` dòng 46 + `environment.yml` | Hết bộ nhớ MPS khi nhúng corpus: MPS cấp 3,02 GB trong khi hệ thống đã dùng 7,15 GB, vượt trần 9,07 GB. Nguyên nhân là `batch_size=16` kết hợp với độ dài chuỗi tối đa của `gte-modernbert-base` | Giảm `batch_size` xuống 4 và đặt `max_seq_length = 512` |
| 8 | `beir` → `exact_search.py` dòng 226 | `faiss.get_num_gpus()` trả về 1 dù máy không có GPU NVIDIA, khiến `beir` rẽ vào nhánh `faiss.GpuClonerOptions()` vốn chỉ có trong bản FAISS cho CUDA | Ghi đè `faiss.get_num_gpus = lambda: 0` trong `main.py`, buộc `beir` dùng nhánh CPU |
| 9 | `attack.py` dòng 52–53 | `torch.multinomial` với bộ sinh số ngẫu nhiên riêng trên MPS gây `Segmentation fault`, tiến trình bị hệ điều hành kết thúc và không phản hồi `Ctrl+C` | Chuyển phần lấy mẫu CEM sang CPU (truyền `"cpu"` thay vì `device` vào `get_attack`); phần nhúng văn bản vẫn chạy trên MPS |

### Biến môi trường bắt buộc

Ngoài 9 bản vá trên, mọi lần chạy đều cần:

```
OMP_NUM_THREADS=1 KMP_DUPLICATE_LIB_OK=TRUE python main.py
```

Không có hai biến này, `faiss.batch_search` treo vô hạn ở bước tìm kiếm và không phản hồi `Ctrl+C`. Nguyên nhân nhiều khả năng là xung đột thư viện OpenMP giữa `faiss-cpu` và `torch`, vốn mỗi bên đóng gói một bản riêng. Nhóm chưa kiểm chứng trực tiếp nguyên nhân này.

### Một bản vá đã áp dụng nhưng không có tác dụng xác nhận

Nhóm từng đổi `ThreadPoolExecutor(max_workers=4)` thành `max_workers=1` trong `attack.py`, với giả thuyết rằng nhiều luồng cùng gọi MPS gây lỗi. Giả thuyết này **sai**: truy vết `faulthandler` sau đó chỉ ra lỗi nằm ở `torch.multinomial` (vấn đề #9), không phải ở phần đa luồng. Nhóm giữ `max_workers=1` như biện pháp phòng ngừa nhưng ghi nhận rằng tác dụng của nó chưa được kiểm chứng.

## Phụ lục D — Cấu hình thực nghiệm

Nhóm chọn NFCorpus vì đây là bộ nhỏ nhất trong 11 bộ BEIR mà công trình gốc dùng (3.633 tài liệu, 323 truy vấn kiểm thử), vừa với 8 GB RAM. Theo Hình 3 của công trình gốc, NFCorpus cũng là bộ **dễ tấn công nhất**: mức cạnh tranh corpus chỉ khoảng 0,64 và tấn công thành công tuyệt đối. Đây là điểm cần nhớ khi đọc kết quả ở mục sau.

| Tham số | Bản gốc | Nhóm | Ghi chú |
| --- | --- | --- | --- |
| Bộ dữ liệu | 11 bộ BEIR | NFCorpus | Giới hạn bộ nhớ |
| Số truy vấn tấn công | 100 | 30 | Giới hạn thời gian chạy |
| Mô hình nhúng | `gte-modernbert-base` | `gte-modernbert-base` | Giống bản gốc |
| Độ dài trigger (n) | 10 token | 10 token | Giống bản gốc |
| Số mẫu mỗi vòng (N) | 5.000 | 5.000 / 500 | **mẻ chính / mẻ thử** |
| Số vòng lặp (T) | 30 | 30 / 5 | **mẻ chính / mẻ thử** |
| Tổng ngân sách truy vấn | 150.000 | 150.000 / 2.500 | đầy đủ / **1/60 bản gốc** |
| Tỷ lệ tinh hoa (λ) | 0,2 | 0,2 | Giống bản gốc |
| Hệ số làm mượt (α) | 0,55 | 0,55 | Giống bản gốc |
| Hạt giống ngẫu nhiên | 42 | 42 | Giống bản gốc |
| Vị trí chèn | tiền tố | tiền tố | Giống bản gốc |
| Độ dài chuỗi tối đa | không giới hạn | 512 token | Tránh hết bộ nhớ MPS |
| Kích thước lô nhúng | 16 | 4 | Tránh hết bộ nhớ MPS |

### Bốn sai khác ảnh hưởng tới khả năng so sánh

1. **Ngân sách tối ưu hóa bằng 1/60.** Đây là sai khác lớn nhất và là nguyên nhân chính của khoảng cách kết quả. Hình 10 của công trình gốc xác nhận tăng T và N đều làm điểm tương đồng tăng đều.
2. **Cắt chuỗi ở 512 token.** Công trình gốc không đề cập việc cắt ngắn. NFCorpus có độ dài tài liệu trung bình 232,3 từ nên phần lớn tài liệu không bị ảnh hưởng, nhưng các tài liệu dài sẽ bị mất phần đuôi, có thể làm đường cơ sở lệch nhẹ.
3. **Bộ sinh số ngẫu nhiên CPU thay vì CUDA.** Cùng hạt giống 42 nhưng hai nền tảng sinh chuỗi số khác nhau, nên các trigger của nhóm không trùng từng token với bản của tác giả. Đây là sai khác không thể tránh khi đổi nền tảng.
4. **Độ đo tương đồng.** Bài báo mô tả dùng cosine similarity (Mục 3.1), trong khi tệp cấu hình công bố đặt `metric: "dot"`. Nhóm giữ nguyên `dot` theo tệp cấu hình. **Cần làm rõ điểm này trước khi so sánh số liệu chính thức**, vì hai độ đo cho thứ hạng khác nhau khi các vectơ không được chuẩn hóa.
