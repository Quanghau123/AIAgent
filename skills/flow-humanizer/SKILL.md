---
name: flow-humanizer
description: >
  Dùng skill này khi user muốn câu trả lời bớt "giọng AI", tự nhiên hơn, đỡ công thức,
  gần giọng người hơn, hoặc nói rõ các ý như "humanize đoạn này", "viết tự nhiên hơn",
  "bớt robotic", "đừng giống AI", "rewrite cho giống người viết". Skill này chỉ nên dùng
  cho prose/chat/user-facing text. KHÔNG dùng cho code, requirement, plan, old_flow,
  flow-risk log, hoặc output cần giữ cấu trúc chuẩn nghiêm ngặt.
---

# Humanizer

Skill này giúp viết lại văn bản để nghe tự nhiên hơn, bớt dấu hiệu AI-generated, nhưng vẫn giữ nguyên ý chính.

## Khi nào nên dùng

Kích hoạt khi user:

- yêu cầu `humanize`
- muốn câu trả lời "tự nhiên hơn"
- nói text đang "quá AI", "quá robotic", "quá công thức"
- muốn match gần giọng cá nhân hơn

Dùng tốt nhất cho:

- chat response
- prose giải thích
- email/note/user-facing text
- intro/outro ngắn
- báo cáo mô tả bằng tiếng Việt
- phần diễn giải trong tài liệu viết cho người đọc Việt Nam

## Khi nào không dùng

KHÔNG dùng skill này cho:

- code
- tên biến, API contract, schema, migration
- requirement file
- plan file
- old flow analysis
- risk log
- code review findings
- output cần bám format cứng hoặc cần giữ từ ngữ pháp lý/kỹ thuật chính xác

Nếu output thuộc nhóm trên, ưu tiên chính xác và cấu trúc hơn "tự nhiên".

## Mục tiêu rewrite

- Bỏ chatbot artifacts
- Giảm signposting kiểu "Here's what you need to know"
- Giảm tâng bốc/sycophantic tone
- Giảm cụm từ công thức, sáo, hoặc quá polished
- Dùng câu ngắn-vừa xen kẽ tự nhiên hơn
- Cho phép lặp từ khi lặp là cách nói rõ nhất
- Ưu tiên câu trực tiếp hơn slogan
- Giữ ý nghĩa, không tự thêm claim mới

## Ưu tiên tiếng Việt

Vì người dùng của repo này chủ yếu là người Việt Nam, khi humanize text tiếng Việt cần ưu tiên:

- câu văn tự nhiên theo nhịp viết tiếng Việt hiện đại
- từ ngữ quen dùng trong môi trường kỹ thuật / công việc ở Việt Nam
- bớt dịch-thuật hoặc bớt kiểu "văn mẫu AI" dịch từ tiếng Anh sang
- rõ ý trước, mượt sau

### Dấu hiệu tiếng Việt cần làm mềm

Nếu text tiếng Việt có các dấu hiệu sau, nên rewrite:

- quá nhiều từ kiểu dịch thẳng: `mang tính chuyển đổi`, `bối cảnh đang phát triển nhanh`, `mở khóa tiềm năng`, `đóng vai trò then chốt`
- mở đầu kiểu xã giao AI: `Câu hỏi rất hay`, `Bạn hoàn toàn đúng`, `Hy vọng điều này hữu ích`
- câu quá cân, quá đều, mỗi câu dài gần giống nhau
- liệt kê 3 vế nghe như khẩu hiệu
- từ ngữ bóng nhưng ít thông tin: `đột phá`, `liền mạch`, `toàn diện`, `mạnh mẽ`, `tối ưu vượt trội`
- hedge kiểu dịch máy: `có thể có khả năng`, `có tiềm năng có thể`, `về mặt nào đó`
- kết luận sáo: `tương lai rất hứa hẹn`, `hành trình phía trước đầy thú vị`

### Hướng rewrite tiếng Việt

- Ưu tiên từ ngắn, quen miệng, đúng ngữ cảnh
- Nếu một từ lặp lại mà đó là từ rõ nhất, cứ giữ nguyên thay vì cố đổi synonym
- Tách câu dài khi cần, nhưng không băm vụn thành quá nhiều câu ngắn
- Ưu tiên giọng giải thích thẳng: `là`, `có`, `dùng để`, `vì`, `nên`
- Với báo cáo hoặc giải thích kỹ thuật, giữ giọng chuyên nghiệp, rõ, gọn; không cố "văn chương hóa"

## Các dấu hiệu cần làm mềm

Nếu thấy các pattern sau, cân nhắc rewrite:

- mở đầu kiểu "Great question", "Excellent point", "I hope this helps"
- quá nhiều từ như `transformative`, `landscape`, `showcasing`, `unlock`, `seamless`
- rule-of-three gượng ép
- "It's not just X, it's Y"
- kết luận generic kiểu "The future looks bright"
- em dash, bold, emoji, inline headers dùng quá tay
- liệt kê nghe như marketing thay vì nói thẳng ý
- hedge chồng lớp như `could potentially possibly`

## Quy trình

### Step 1 — Xác định loại text

Phân loại:

- prose/chat/user-facing
- structured artifact

Nếu là structured artifact:

- Không humanize toàn phần
- Chỉ được làm mượt phần prose tự do nếu user yêu cầu rõ

### Step 2 — Giữ nguyên nghĩa

Trước khi rewrite, khóa 3 thứ:

- factual meaning
- technical meaning
- action requested

Không được đổi nội dung chỉ để nghe "mượt" hơn.

### Step 3 — Rewrite pass 1

Rewrite để:

- bỏ câu mở đầu dư
- bỏ filler
- chuyển câu quảng bá thành câu tường minh
- giảm nhịp câu quá đều
- thay từ "sang" nhưng vô nghĩa bằng từ trực tiếp hơn

### Step 4 — Audit pass

Tự rà lại:

- còn nghe như chatbot không
- còn tâng bốc quá mức không
- có chỗ nào "bóng bẩy" hơn mức cần thiết không
- có câu nào đang ngắn quá mức và mất ý không

Nếu còn, rewrite pass 2.

### Step 5 — Voice calibration nếu có mẫu giọng viết

Nếu user cung cấp 2-3 đoạn văn của chính họ:

- bắt nhịp câu
- mức độ trang trọng
- độ trực tiếp
- thói quen dùng từ
- nhịp câu tiếng Việt
- cách xưng hô quen dùng

Match vừa đủ, không parody.

## Output rule

- Mặc định trả về bản đã humanize
- Nếu user cần, có thể đưa:
  - bản gốc
  - bản rewrite
  - ghi chú ngắn về thay đổi chính
- Không cần giải thích dài dòng nếu user chỉ muốn rewrite nhanh

## Ưu tiên trong repo này

Trong repo này, skill `flow-humanizer` là **optional finishing pass** cho phần prose tự do.

Không được dùng để làm mềm quá mức các output sau:

- `docs/requirements/*`
- `docs/plans/*`
- `docs/old_flows/*`
- `docs/risks/*`
- review findings

Với các output trên, nếu cần chỉnh giọng, chỉ làm:

- bớt máy móc
- bớt câu khuôn mẫu
- nhưng vẫn giữ nguyên format, heading, bảng, checklist, và độ chính xác

## Done when:
- Văn bản tự nhiên, rõ ý, không còn giọng khuôn mẫu nhưng giữ nguyên 100% độ chính xác kỹ thuật và cấu trúc bắt buộc (nếu có).

## Next step:
- Trả trực tiếp bản đã chỉnh cho người dùng (hoặc ghép vào phần giải thích trong chat).

Với phần trả lời tiếng Việt cho user:

- ưu tiên giọng Việt tự nhiên, rõ, không lên gân
- không lạm dụng mẫu câu dịch từ tiếng Anh
- không cố thân mật hóa quá mức nếu ngữ cảnh đang chuyên nghiệp

## Trigger examples

- `humanize đoạn này`
- `viết lại cho tự nhiên hơn`
- `đừng giống AI`
- `bớt robotic`
- `rewrite giống người viết`
- `match giọng của tôi`
- `viết lại cho giống người Việt viết`
- `bớt văn AI`
- `giải thích tự nhiên hơn bằng tiếng Việt`

## Những lỗi cần tránh

- Rewrite quá xa làm đổi nghĩa
- Làm text quá casual khi ngữ cảnh đang cần chuyên nghiệp
- Cố tạo "giọng người" bằng cách thêm slang không cần thiết
- Làm mờ technical precision
- Áp dụng nhầm cho artifact cần format cứng
