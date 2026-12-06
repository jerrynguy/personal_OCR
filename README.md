# Số hóa Lưu trữ

Phần mềm giúp **số hóa hồ sơ lưu trữ** trên máy tính của bạn:

1. Bạn đưa vào **file PDF scan** của một hồ sơ — hoặc **cả một thư mục hàng trăm file** đã số hóa.
2. Phần mềm **đọc chữ** trên từng trang (OCR) và dùng **AI** để điền thông tin từng tài liệu: tên loại,
   số, ký hiệu, ngày ban hành, cơ quan ban hành, trích yếu, từ khóa…
3. Bạn **xem lại, sửa** nếu cần, rồi **xuất file Excel** gồm đúng **23 cột** theo
   **điểm c khoản 1 Điều 4 Thông tư 05/2025/TT-BNV**.

> 🔒 **Chạy hoàn toàn trên máy của bạn, không cần Internet khi dùng.** Tài liệu (kể cả tài liệu mật)
> không bao giờ bị gửi ra ngoài. Chỉ lần **cài đặt đầu tiên** mới cần mạng để tải phần mềm và model.

### ⚡ Bắt đầu nhanh

| Việc | Làm gì |
|---|---|
| **Cài lần đầu** | Tải ZIP, giải nén, bấm đúp **`cai-dat.bat`**, chờ chữ **CÀI ĐẶT XONG** ([mục 2](#2-cài-đặt-làm-một-lần)) |
| **Mở phần mềm** | Bấm đúp **`mo-app.bat`** → trình duyệt tự mở ([mục 3](#3-mở-phần-mềm)) |
| **Làm 1 hồ sơ** | Kéo file PDF vào → chọn **thông tin cần lấy** → đánh dấu trang đầu từng tài liệu → **Xử lý** → xem lại → **Excel** ([mục 4](#4-số-hóa-một-hồ-sơ--từng-bước)) |
| **Làm cả thư mục** | **Nhập thư mục** → chọn thư mục → **Tạo và xếp hàng** → để máy chạy ([mục 5](#5-số-hóa-cả-một-thư-mục-hàng-trăm-file)) |
| **Muốn nhanh hơn** | Chỉ chọn những thông tin cần (gói **Nhanh nhất** không dùng AI — vài giây mỗi trang) |
| **Cập nhật bản mới** | Đóng phần mềm, bấm đúp **`cap-nhat.bat`** ([mục 10](#10-cập-nhật-lên-bản-mới)) |

---

## Mục lục

1. [Máy cần gì](#1-máy-cần-gì)
2. [Cài đặt (làm một lần)](#2-cài-đặt-làm-một-lần)
3. [Mở phần mềm](#3-mở-phần-mềm)
4. [Số hóa một hồ sơ — từng bước](#4-số-hóa-một-hồ-sơ--từng-bước)
5. [Số hóa cả một thư mục (hàng trăm file)](#5-số-hóa-cả-một-thư-mục-hàng-trăm-file)
6. [Một file PDF có rất nhiều tài liệu](#6-một-file-pdf-có-rất-nhiều-tài-liệu)
7. [File Excel xuất ra có gì](#7-file-excel-xuất-ra-có-gì)
8. [Các việc khác](#8-các-việc-khác)
9. [Gặp lỗi thì làm gì](#9-gặp-lỗi-thì-làm-gì)
10. [Cập nhật lên bản mới](#10-cập-nhật-lên-bản-mới)

---

## 1. Máy cần gì

| | Tối thiểu | Nên có |
|---|---|---|
| Hệ điều hành | Windows 10 hoặc 11 (64-bit) | Windows 11 |
| RAM | 8 GB | **16 GB** trở lên |
| Ổ cứng trống | 15 GB | 30 GB |
| Mạng Internet | chỉ cần **lúc cài đặt** | |

Máy có **card đồ họa NVIDIA** sẽ chạy nhanh hơn nhiều — phần mềm **tự nhận ra lúc cài** và dùng card cho cả
phần đọc chữ lẫn phần AI. Máy không có card thì chạy bằng CPU, không cần làm gì thêm.

---

## 2. Cài đặt (làm một lần)

### Bước 2.1 — Tải phần mềm về máy

1. Mở trang <https://github.com/jerrynguy/personal_OCR>.
2. Bấm nút xanh **`<> Code`** → chọn **Download ZIP**.
3. Mở file ZIP vừa tải (thường ở thư mục **Downloads**) → bấm **Extract all** (Giải nén tất cả) →
   chọn chỗ lưu, ví dụ `D:\Projects` → **Extract**.

Bạn sẽ có một thư mục, ví dụ `D:\Projects\personal_OCR-main`, bên trong có các file
**`cai-dat.bat`** và **`mo-app.bat`**.

> Nên để thư mục ở ổ **D:** (hoặc ổ có nhiều chỗ trống), **không** để trong Desktop hay OneDrive.

### Bước 2.2 — Bấm đúp `cai-dat.bat`

Trong thư mục vừa giải nén, **bấm đúp vào `cai-dat.bat`**. Một cửa sổ đen hiện ra và tự làm hết
8 bước (cài thư viện, tải model đọc chữ, tự nhận card đồ họa, tải AI…). **Cứ để nó chạy**, lần đầu mất khoảng
**20–40 phút** tùy mạng. Khi thấy chữ xanh **`CÀI ĐẶT XONG!`** là xong.

Có thể gặp các tình huống sau — đều bình thường:

| Thấy gì | Làm gì |
|---|---|
| Khung xanh **"Windows protected your PC"** | Bấm **More info** → **Run anyway** |
| Cửa sổ báo **"Đã cài xong phần mềm cần thiết… bấm đúp LẠI cai-dat.bat"** | Máy chưa có Python/Node.js, phần mềm vừa tự cài. **Đóng** cửa sổ, **bấm đúp lại** `cai-dat.bat` |
| Windows hỏi **"Do you want to allow this app to make changes…"** | Bấm **Yes** |
| Bước 6 (máy có card NVIDIA) tải thêm khoảng **2,5 GB** | Bình thường — để phần đọc chữ chạy trên card. Máy không có card NVIDIA thì bước này bỏ qua ngay |
| Bước 7 tải **model AI 2,5 GB** | Bình thường, cứ chờ |
| Bước 7 báo **"Mạng bị ngắt…"** rồi tự thử lại | Bình thường, cứ chờ: app tự tải tiếp từ chỗ dở |
| Bước 7 báo **LỖI** và dừng | Đọc dòng có `!!!` ngay phía trên chữ LỖI: *mạng bị ngắt nhiều lần* → kiểm tra mạng; *ổ không đủ chỗ* → dọn bớt ổ đĩa hoặc chuyển thư mục app sang ổ D:. Rồi bấm đúp lại `cai-dat.bat` — **phần đã tải được giữ lại**, tải tiếp từ chỗ dở |

---

## 3. Mở phần mềm

1. **Cắm sạc** cho laptop (chạy bằng pin, máy tự giảm tốc độ — xử lý sẽ chậm hơn rất nhiều).
2. **Bấm đúp `mo-app.bat`**.
3. Một **cửa sổ đen** hiện ra, rồi **trình duyệt tự mở** phần mềm.

- **Đừng đóng cửa sổ đen** khi đang dùng — đóng nó là phần mềm tắt.
- Lần đầu mở, chờ khoảng **30 giây** cho đến khi **góc phải trên cùng** hiện
  **`Đọc chữ: sẵn sàng`** và **`AI: sẵn sàng`** (chữ xanh) như ảnh dưới — lúc đó phần mềm đã sẵn sàng:

![Thanh trên cùng: Đọc chữ sẵn sàng, AI sẵn sàng](docs/images/00-trang-thai.png)

- Nếu góc trên hiện nhãn xanh **"Có cách chạy nhanh hơn"**: bấm vào để xem (thường là máy có card đồ họa mà
  chưa cài bản dùng card — bấm đúp lại `cai-dat.bat` là xong).
- Dùng xong: **đóng cửa sổ đen**.

---

## 4. Số hóa một hồ sơ — từng bước

### Bước 1 — Đưa file PDF vào

![Trang đầu: ô kéo thả PDF](docs/images/01-trang-dau.png)

| Số | Ý nghĩa |
|---|---|
| ① | **Kéo file PDF** từ thư mục thả vào ô này (hoặc bấm vào ô để chọn file) |
| ② | Hoặc bấm nút này để chọn file PDF |

### Bước 2 — Đặt mã hồ sơ

![Hộp thoại tạo hồ sơ](docs/images/02-tao-ho-so.png)

| Số | Ý nghĩa |
|---|---|
| ① | **Mã hồ sơ** — phần mềm lấy sẵn từ tên file, sửa nếu cần |
| ② | **Tiêu đề hồ sơ** — không bắt buộc, có thể điền sau |
| ③ | **Lấy những thông tin nào** — xem bảng dưới. Phần mềm nhớ lựa chọn cho lần sau |
| ④ | **Thông tin khác** — thời hạn lưu trữ, mức độ tiếp cận, phông… (không bắt buộc) |
| ⑤ | Bấm **Tạo và tải lên** |

**Chọn ít thông tin hơn thì nhanh hơn** — không cần lấy hết nếu bạn không dùng:

| Gói | Lấy gì từ văn bản | Tốc độ |
|---|---|---|
| **Nhanh nhất** | Tên loại, số, ký hiệu, ngày ban hành | **Không dùng AI** — vài giây mỗi trang |
| **Cơ bản** | Thêm cơ quan ban hành, trích yếu | AI chỉ đọc 2 thông tin |
| **Đầy đủ** | Thêm từ khóa — đủ cả 7 cột đọc từ văn bản | Chậm nhất |
| *Tự chọn từng trường* | Tích những ô bạn cần | Tùy số ô chọn |

- Thông tin **không chọn** sẽ **để trống** trong file Excel (file vẫn đủ 23 cột).
- **16 cột khác** của file Excel (thông tin chung của hồ sơ như thời hạn, mức độ tiếp cận…; cột phần mềm tự điền
  như mã lưu trữ, số trang…; cột nhập tay) đã **tick sẵn** và **không ảnh hưởng tốc độ**. Không muốn cột nào
  thì bấm **"16 cột khác trong file Excel"** rồi bỏ tick — cột đó để trống khi xuất.
- Chọn sai cũng không sao: đổi lại được sau, phần mềm chỉ đọc thêm phần còn thiếu
  (xem [Đổi thông tin cần lấy](#đổi-thông-tin-cần-lấy)).

Bấm ④ sẽ hiện thêm các ô dưới đây. Chỉ cần điền **một lần** — lần sau phần mềm **tự nhớ**:

![Thông tin khác](docs/images/03-thong-tin-khac.png)

> Các thông tin này **không in trên văn bản** nên không phần mềm nào đọc được — bạn điền một lần
> cho cả hồ sơ, phần mềm tự điền xuống mọi tài liệu trong hồ sơ.

### Bước 3 — Tách tài liệu

Phần mềm hiện ảnh nhỏ của từng trang. **Bấm vào trang đầu của mỗi tài liệu** để đánh dấu (viền xanh):

![Tách tài liệu](docs/images/04-tach-tai-lieu.png)

| Số | Ý nghĩa |
|---|---|
| ① | Trang 1 luôn là đầu **tài liệu 1** |
| ② | Bấm vào trang 3 → trang 3 thành đầu **tài liệu 2**. Trang 2 (không viền) thuộc tài liệu 1 |
| ③ | **Cả file là 1 tài liệu** — chọn khi file PDF chỉ chứa một tài liệu (thường gặp nhất) |
| ④ | Bấm **Xử lý** khi đã đánh dấu xong |

> 💡 Nếu tài liệu đã được chia sẵn mỗi file một tài liệu, chỉ cần để mặc định **Cả file là 1 tài
> liệu** rồi bấm **Xử lý**.

### Bước 4 — Chờ phần mềm đọc

![Đang xử lý](docs/images/05-dang-xu-ly.png)

- ① Thanh tiến độ cho biết đang làm gì, còn bao lâu. Bấm **Hủy** nếu muốn dừng.
- Chỉ **vài giây sau**, tên loại, số, ký hiệu, ngày ban hành đã hiện ra.
- ② AI đang đọc tiếp cơ quan ban hành, trích yếu, từ khóa (những thông tin bạn đã chọn) — mỗi tài
  liệu khoảng **10–30 giây** tùy máy và số thông tin chọn (máy có card NVIDIA nhanh hơn nhiều). Gói
  **Nhanh nhất** không có bước này.

### Bước 5 — Xem lại và sửa

Khi trạng thái thành **Xong**:

![Soát tài liệu](docs/images/06-soat-tai-lieu.png)

| Số | Ý nghĩa |
|---|---|
| ① | Danh sách tài liệu. Dấu ⚠ = cần kiểm tra, dấu ✓ = đã soát xong |
| ② | Các ô thông tin. **Bấm vào ô nào**… |
| ③ | …thì **chữ tương ứng trên ảnh sáng vàng** để bạn đối chiếu. Dòng viền đỏ nét đứt = chữ mờ, nên xem kỹ |
| ④ | Sửa xong (nếu cần), bấm **Đã soát, sang văn bản tiếp** |

Nhãn nhỏ cạnh tên ô cho biết thông tin lấy từ đâu: **Luật** (đọc theo thể thức văn bản), **AI**,
**Sửa tay**, **Từ hồ sơ**, **Tự tính**. Các ô ít khi cần sửa (mã lưu trữ, số trang…) và các thông tin
bạn **không chọn lấy** nằm trong mục **Thông tin quản lý** ở cuối, bấm để mở (vẫn điền tay được).

### Bước 6 — Xuất file

![Nút xuất file](docs/images/07-xuat-file.png)

| Số | Nút | Được gì |
|---|---|---|
| ① | **Excel** | File `.xlsx`, mỗi tài liệu một dòng, 23 cột |
| ② | **CSV** | Cùng nội dung, dạng `.csv` (mở được bằng Excel) |
| ③ | **PDF từng tài liệu** | File `.zip` chứa PDF tách riêng của từng tài liệu |

Bấm nút nào thì hiện hộp **"Lưu ở đâu?"** của Windows: chọn thư mục, sửa tên file nếu muốn, rồi bấm **Save**
(lần sau hộp tự mở lại đúng thư mục lần trước). Bấm **Cancel** nếu đổi ý.

> Hộp này có trên trình duyệt **Edge, Chrome, Cốc Cốc**. Trình duyệt khác (Firefox…) thì file tự tải về thư mục
> **Downloads** như bình thường.

---

## 5. Số hóa cả một thư mục (hàng trăm file)

Dùng khi tài liệu **đã được số hóa sẵn thành từng file PDF**, xếp theo thư mục, ví dụ:

```
Đà Lạt 1L\            <- thư mục bạn chọn (gọi là 1 "lô")
   1\                 <- mỗi thư mục con có file PDF = 1 HỒ SƠ
      H01.15.01.100001.pdf     <- mỗi file PDF = 1 TÀI LIỆU
      H01.15.01.100002.pdf
   2\
   ...
```

> App **đọc thẳng** file trong thư mục của bạn, **không sao chép** (đỡ tốn ổ cứng). Vì vậy **đừng di chuyển
> hay đổi tên** thư mục cho đến khi xử lý và xuất xong.

### Bước 1 — Chọn thư mục và xem bảng

Bấm **Nhập thư mục** ở thanh trên cùng.

![Nhập thư mục](docs/images/12-nhap-thu-muc.png)

| Số | Ý nghĩa |
|---|---|
| ① | **Chọn thư mục…** — mở hộp chọn thư mục của Windows (có thể nằm sau cửa sổ trình duyệt, xem thanh tác vụ). Hoặc dán đường dẫn vào ô bên cạnh rồi bấm **Đọc thư mục** |
| ② | App **gợi ý** các file có vẻ là **bản gộp** của những file khác cùng thư mục (vd. `…1.pdf` = `…100001.pdf` + `…100002.pdf`). App **không tự bỏ**; bấm nút này để bỏ tích hết các file được gợi ý |
| ③ | **Mã hồ sơ** — app điền sẵn phần giống nhau ở đầu tên các file (vd. `H01.15.01`); thư mục chỉ có 1 file hoặc tên file không có phần chung thì lấy *tên thư mục cha + thư mục con* (vd. `Đà Lạt 1L.2`). Sửa trực tiếp nếu cần |
| ④ | Bấm để **xem từng file** trong thư mục và bỏ tích file không muốn |
| ⑤ | Nhãn ⚠ cho biết file này trùng nội dung với những file nào |

Thư mục **đã nhập trước đây** được bỏ tích sẵn (tránh nhập trùng). File hỏng / đặt mật khẩu được đánh dấu đỏ và không nhập.

### Bước 2 — Tạo và xếp hàng xử lý

Kéo xuống cuối bảng:

![Tạo hàng loạt](docs/images/13-nhap-tao.png)

| Số | Ý nghĩa |
|---|---|
| ① | **Tên lô** — để sau này lọc và xuất Excel cả lô (mặc định là tên thư mục bạn chọn) |
| ② | **Thông tin chung** cho mọi hồ sơ trong lô: thời hạn lưu trữ, mức độ tiếp cận, phông… (nhớ theo lần trước) |
| ③ | **Lấy những thông tin nào** — như [Bước 2 ở mục 4](#bước-2--đặt-mã-hồ-sơ), áp dụng cho cả lô. Với lô lớn, chọn **Nhanh nhất** hoặc **Cơ bản** sẽ xong sớm hơn nhiều |
| ④ | **Tạo … hồ sơ và xếp hàng xử lý** |

Ô **Để AI chạy sau** (ngay trên nút ④): lần này chỉ đọc tên loại, số, ký hiệu, ngày cho nhanh; phần AI chạy bổ
sung sau bằng nút **Chạy AI phần còn thiếu** (vd. để máy chạy qua đêm).

### Bước 3 — Để máy chạy (có thể qua đêm)

App xử lý **lần lượt từng hồ sơ** ở nền. Xem tiến độ ở trang **Hồ sơ**:

![Hàng đợi và xuất cả lô](docs/images/14-hang-doi.png)

| Số | Ý nghĩa |
|---|---|
| ① | Hồ sơ đang xử lý, số hồ sơ còn chờ, **giờ xong dự kiến**. Bấm **Tạm dừng** khi cần dùng máy việc khác, **Chạy tiếp** để làm tiếp |
| ② | Chọn **lô** để chỉ xem hồ sơ của lô đó (còn lọc được theo trạng thái, tìm theo mã) |
| ③ | **Excel gộp (1 file)** — mọi tài liệu của các hồ sơ đang lọc (hoặc đang tích) trong **1 file**, xếp theo hồ sơ |
| ④ | **Mỗi hồ sơ 1 file Excel** — file `.zip` chứa riêng file Excel của từng hồ sơ |
| ⑤ | **Chạy AI phần còn thiếu** — cho lô đã chọn "Để AI chạy sau", hoặc sau khi chọn thêm thông tin cần lấy; tài liệu AI đã đọc rồi thì giữ nguyên |

- **Nhớ cắm sạc.** Khi còn hồ sơ chờ, app tự giữ máy **không ngủ** (màn hình vẫn tắt được bình thường).
- **Tắt app giữa chừng** (kể cả mất điện): lần mở sau app **tự làm tiếp** từ hồ sơ đang dở.
- Trong lúc chờ vẫn **mở, xem, sửa** được các hồ sơ đã xong. Bấm vào một hồ sơ đang chờ để xử lý nó **trước**
  (nút *Xử lý lại*) hoặc bỏ nó khỏi hàng đợi.
- Mỗi file PDF thành 1 tài liệu. Nếu một file chứa nhiều tài liệu: mở hồ sơ → tab **Tách văn bản** → tách lại.
- Cột **Tệp tin tài liệu** trong Excel ghi **tên file gốc** (vd. `H01.15.01.100001.pdf`).

---

## 6. Một file PDF có rất nhiều tài liệu

Làm như [mục 4](#4-số-hóa-một-hồ-sơ--từng-bước). Ở Bước 3 (tách tài liệu), với file dài, app giúp tách nhanh hơn:

![Đọc chữ để gợi ý](docs/images/15-file-dai-doc-chu.png)

① Bấm **Đọc chữ để gợi ý**: app đọc chữ mọi trang trước (khoảng 5 giây mỗi trang; phần này **dùng lại** khi xử lý,
không mất công). Xong, app **gợi ý** những trang có vẻ là trang đầu tài liệu:

![Gợi ý trang đầu tài liệu](docs/images/16-file-dai-goi-y.png)

| Số | Ý nghĩa |
|---|---|
| ① | **Đánh dấu cả … trang gợi ý** một lần, rồi chỉ cần xem lại và bấm bỏ những trang gợi ý sai |
| ② | Trang được gợi ý có **viền cam nét đứt** và nhãn **Gợi ý** (trang có quốc hiệu hoặc dòng "Số: …" ở đầu trang). Bấm vào trang để xác nhận |
| ③ | **Cỡ ảnh**: *Nhỏ* để thấy nhiều trang một lúc, *Lớn* để nhìn rõ |
| ④ | **Phím tắt**: ← → ↑ ↓ di chuyển giữa các trang, **Space** hoặc **Enter** đánh dấu / bỏ trang đầu, **N** nhảy tới trang gợi ý kế tiếp chưa đánh dấu |

> App **chỉ gợi ý, không tự tách**: văn bản gộp nhiều thứ (vd. nghị định kèm phụ lục có quốc hiệu riêng) thì
> trang phụ lục cũng được gợi ý — bạn bỏ chọn trang đó.

---

## 7. File Excel xuất ra có gì

Mỗi tài liệu là **một dòng**, gồm **23 cột** đúng thứ tự và tên trong Thông tư 05/2025/TT-BNV.
Cột mà bạn **không chọn lấy** (hoặc bỏ tick trong "16 cột khác") thì để trống (vẫn đủ 23 cột):

| # | Cột | Lấy từ đâu |
|---|---|---|
| 1 | Mã định danh tài liệu | bạn điền (văn bản giấy thường không có) |
| 2 | Mã lưu trữ tài liệu | tự tạo: mã hồ sơ + số thứ tự |
| 3 | Thời hạn lưu trữ | thông tin chung của hồ sơ |
| 4 | Tên loại tài liệu | **đọc từ văn bản** |
| 5 | Số của tài liệu | **đọc từ văn bản** |
| 6 | Ký hiệu của tài liệu | **đọc từ văn bản** |
| 7 | Ngày tháng năm ban hành tài liệu | **đọc từ văn bản** |
| 8 | Tên cơ quan, tổ chức, cá nhân ban hành tài liệu | **đọc từ văn bản (AI)** |
| 9 | Trích yếu nội dung | **đọc từ văn bản (AI)** |
| 10 | Ngôn ngữ | **đọc từ văn bản** |
| 11 | Số lượng trang | tự đếm |
| 12 | Số lượng tờ (đối với tài liệu số hóa) | tự đếm |
| 13 | Ký hiệu thông tin | thông tin chung của hồ sơ |
| 14 | Từ khóa | **đọc từ văn bản (AI)** |
| 15 | Mức độ tiếp cận | thông tin chung của hồ sơ |
| 16 | Mức độ tin cậy | thông tin chung của hồ sơ (mặc định "Số hóa") |
| 17 | Bút tích (đối với tài liệu số hóa) | bạn điền khi soát |
| 18 | Tình trạng vật lý (đối với tài liệu số hóa) | thông tin chung của hồ sơ (mặc định "Bình thường") |
| 19 | Quy trình xử lý (đối với tài liệu gốc điện tử) | để trống — không áp dụng cho tài liệu số hóa |
| 20 | Chế độ lập tài liệu lưu trữ dự phòng | thông tin chung của hồ sơ |
| 21 | Tình trạng lập tài liệu lưu trữ dự phòng | thông tin chung của hồ sơ |
| 22 | Tệp tin tài liệu | tự tạo: tên file PDF tách riêng (nhập từ thư mục: **tên file gốc**) |
| 23 | Ghi chú | bạn điền khi soát |

---

## 8. Các việc khác

### Xem lại các hồ sơ đã làm

Bấm **Hồ sơ** ở thanh trên cùng. Bấm vào một dòng ① để mở lại hồ sơ đó. Có nhiều hồ sơ thì dùng ô tìm kiếm,
chọn lô hoặc trạng thái (vd. *Có tài liệu cần kiểm tra*, *Chưa soát xong*) để lọc.

![Danh sách hồ sơ](docs/images/09-danh-sach-ho-so.png)

### Sửa thông tin chung của hồ sơ

Trong hồ sơ, mở tab **Thông tin hồ sơ**, sửa rồi bấm **Lưu thông tin** ①. Phần mềm tự cập nhật
xuống mọi tài liệu (trừ ô bạn đã sửa tay).

![Thông tin hồ sơ](docs/images/08-thong-tin-ho-so.png)

### Tách lại tài liệu

Nếu tách sai: mở tab **Tách văn bản**, bấm lại các trang đầu, rồi bấm **Áp dụng và xử lý lại**.
Những tài liệu không đổi vẫn giữ nguyên phần bạn đã sửa và dấu "đã soát".

### Đổi thông tin cần lấy

Trong hồ sơ, mở tab **Thông tin hồ sơ** → khung **Lấy những thông tin nào từ văn bản?** → chọn lại → **Lưu lựa
chọn**. Nếu bạn chọn thêm thông tin cần AI đọc, phần mềm tự xếp hàng để AI **chỉ đọc phần còn thiếu** (ô đã sửa
tay được giữ nguyên). Ở đầu mỗi hồ sơ có nhãn nhỏ **"Lấy: …"** cho biết hồ sơ đang lấy gói nào. Chỉ bỏ tick / tick
lại trong **"16 cột khác"** thì không cần chạy lại — áp dụng ngay khi xuất file.

### Cài đặt (model AI, máy của bạn)

Bấm **Cài đặt** ở thanh trên cùng. Ảnh dưới chụp trên máy thử — máy bạn sẽ hiện thông số khác.

![Cài đặt](docs/images/10-cai-dat.png)

| Số | Ý nghĩa |
|---|---|
| ① | **Model AI**. **Nhanh** (mặc định, 2,5 GB) hoặc **Chính xác hơn** (12 GB, chậm hơn 2–3 lần, cần máy RAM từ 24 GB). Model chưa có trên máy thì bấm **Tải về** (cần mạng) — tải xong phần mềm tự dùng. Có rồi thì bấm **Dùng model này** |
| ② | **Máy của bạn**: phần mềm nhận ra CPU, RAM, card đồ họa và đang chạy AI / đọc chữ bằng CPU hay bằng card |
| ③ | **Nâng cao**: dùng một file model `.gguf` khác có sẵn trên máy (dán đường dẫn) hoặc chép từ USB vào |

Khi đổi model, phần mềm nạp thử ngay. Model không chạy được thì phần mềm **tự quay về model cũ** và báo lỗi.

> Cách lấy đường dẫn một file: trong File Explorer, **giữ Shift + bấm chuột phải** vào file →
> **Copy as path**.

---

## 9. Gặp lỗi thì làm gì

| Hiện tượng | Cách xử lý |
|---|---|
| Chạy **rất chậm** | Cắm sạc. Vào **Settings → System → Power & battery**: tắt **Battery saver**, đặt **Power mode = Best performance**. Tắt bớt phần mềm nặng khác (LM Studio, game…) |
| Góc trên báo **"Mất kết nối backend"** | Cửa sổ đen đã bị đóng → bấm đúp lại `mo-app.bat` |
| Cửa sổ đen báo **address already in use** / **10048** | Phần mềm đang mở sẵn ở một cửa sổ đen khác → dùng cửa sổ đó, hoặc đóng hết rồi mở lại |
| **"AI: lỗi"** ở góc trên | Vào **Cài đặt** → ở model **Nhanh** bấm **Dùng model này** (hoặc **Tải về** nếu chưa có). Vẫn lỗi thì xem dòng lỗi màu đỏ ở trang đó |
| Cảnh báo **"ảnh scan độ phân giải thấp"** | Scan lại tài liệu ở mức **300 DPI** để đọc chính xác hơn |
| Chữ đọc sai nhiều | Kiểm tra bản scan có rõ, thẳng không. Sửa trực tiếp ở màn soát |
| `mo-app.bat` báo **"Chưa cài đặt app"** | Bấm đúp `cai-dat.bat` trước |
| Hồ sơ nhập từ thư mục báo **"Không thấy file …"** | File gốc đã bị di chuyển / đổi tên. Để file về đúng chỗ cũ rồi mở hồ sơ, bấm **Xử lý lại** |
| Bấm **Chọn thư mục…** mà không thấy hộp chọn | Hộp chọn có thể nằm sau cửa sổ trình duyệt (xem thanh tác vụ). Hoặc mở thư mục trong File Explorer, bấm vào thanh địa chỉ, chép đường dẫn rồi dán vào ô |
| Hàng đợi đứng yên | Xem có đang **Tạm dừng** không (trang **Hồ sơ**) → bấm **Chạy tiếp** |
| Lỗi khác | Chụp màn hình **cửa sổ đen** + trình duyệt, gửi người hỗ trợ |

### Nếu `cai-dat.bat` báo thiếu Python / Node.js

Máy không có công cụ cài tự động (winget) thì cài tay:

1. **Python 3.12**: vào <https://www.python.org/downloads/windows/> → tải **Windows installer (64-bit)**
   của bản 3.12 → khi cài, **tích ô "Add python.exe to PATH"** → **Install Now**.
2. **Node.js**: vào <https://nodejs.org> → tải bản **LTS** → cài, cứ bấm **Next**.
3. Bấm đúp lại `cai-dat.bat`.

---

## 10. Cập nhật lên bản mới

### Từ bản 2.0 trở đi: bấm đúp `cap-nhat.bat`

1. **Đóng cửa sổ đen** (nếu phần mềm đang mở). Hồ sơ đang xử lý dở không sao — mở lại sẽ tự làm tiếp.
2. Trong thư mục phần mềm, **bấm đúp `cap-nhat.bat`**. Phần mềm tự:
   - **sao lưu dữ liệu** vào `data\sao-luu\` (phòng khi cần quay lại),
   - tải bản mới từ GitHub và thay phần mềm — **không đụng** tới hồ sơ (`data`), model (`models`),
   - cài **chỉ phần thay đổi** (thường vài phút).
3. Thấy chữ **CẬP NHẬT XONG** là xong. Bấm đúp `mo-app.bat` như thường. Lần mở đầu, phần mềm tự nâng cấp dữ
   liệu cũ — các hồ sơ đã làm vẫn còn nguyên. Số phiên bản hiện cạnh tên phần mềm ở góc trên bên trái.

**Máy không có mạng:** ở máy có mạng, tải ZIP bản mới như [Bước 2.1](#bước-21--tải-phần-mềm-về-máy) (không cần
giải nén), chép file ZIP sang máy kia bằng USB, rồi **kéo thả file ZIP vào `cap-nhat.bat`** (hoặc đặt file ZIP
cạnh `cap-nhat.bat` rồi bấm đúp — phần mềm sẽ hỏi dùng file đó).

### Máy đang dùng bản cũ (chưa có `cap-nhat.bat`)

Chỉ lần này làm theo cách cũ, những lần sau dùng `cap-nhat.bat`:

1. Đóng cửa sổ đen.
2. Tải ZIP bản mới như [Bước 2.1](#bước-21--tải-phần-mềm-về-máy) và giải nén **đè lên** thư mục cũ
   (chọn **Replace** khi Windows hỏi). Dữ liệu hồ sơ và model **không bị mất** — chúng nằm trong thư mục
   `data` và `models`, bản ZIP không có hai thư mục này.
3. Bấm đúp `cai-dat.bat`. Bản 2.0 sẽ **tải thêm model AI Nhanh (2,5 GB)** và tự chuyển sang dùng nó; model cũ
   `gpt-oss-20b` vẫn giữ trên máy — muốn dùng lại thì vào **Cài đặt** → **Chính xác hơn** → **Dùng model này**.
   Không dùng nữa thì bấm **Xóa khỏi máy** ở khung đó để lấy lại 12 GB ổ đĩa. (Nếu trước đây bạn đã tự chọn
   một model khác trong phần mềm, phần mềm giữ nguyên lựa chọn đó.)

> Người dùng Git: `cap-nhat.bat` tự chạy `git pull` khi thư mục là bản git.

---

**Dành cho người phát triển:** kiến trúc, cách chạy từng phần bằng dòng lệnh và quá trình làm ở
[docs/PHAT_TRIEN.md](docs/PHAT_TRIEN.md). Bối cảnh, các quyết định đã chốt và việc tiếp theo ở
[docs/BAN_GIAO.md](docs/BAN_GIAO.md).
