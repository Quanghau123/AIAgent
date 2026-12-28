---
name: flow-spec-review
description: >
  Thẩm định và phản biện đặc tả liên ngành BA–Dev–QC theo 5 trục kỹ thuật–nghiệp vụ
  (ISO 29148, Three Amigos / Decision Table, Back-of-the-Envelope Big-O, ATAM Scale & Incremental CRUD,
  Software FMEA & Lock Contention, Design Doc Rollback). Dùng khi rà soát tài liệu BA/spec,
  đồng thiết kế quy trình nhiều bước phức tạp, phát hiện lỗ hổng công thức/thuật toán/hiệu năng,
  hoặc chuẩn hóa mục "Vấn đề cần làm rõ và thảo luận" ở cuối từng bước trước khi lên plan/code.
---

# Thẩm Định & Phản Biện Đặc Tả Liên Ngành (Cross-Functional Spec Review)

Skill đóng vai trò **cầu nối phản biện BA–Dev–QC** nằm ngay giữa bước làm rõ yêu cầu (`flow-requirements-elicitation`) và thiết kế giải pháp / lập kế hoạch (`ops-solution-design`, `plan-agent`).

Mục tiêu cốt lõi: **Giải quyết mâu thuẫn nghiệp vụ, điểm nghẽn thuật toán, rủi ro hiệu năng `O(n²)`–`O(n³)` và ảnh hưởng dây chuyền ngay trên giấy trước khi viết dòng code đầu tiên** — cắt đứt vòng lặp *"code nhanh 2 ngày → fix bug dây chuyền hàng tháng"*.

---

## 1. Quy Tắc Bất Biến (Non-Negotiable Rules)

1. **Đặt thảo luận ngay cuối TỪNG bước, CẤM gom chung cuối tài liệu**:
   - Mọi bước quy trình được rà soát bắt buộc kết thúc bằng một mục riêng mang tên **`### Vấn đề cần làm rõ và thảo luận`** đặt ở ngay cuối chính bước đó.
   - Mỗi vấn đề con bên trong phải có đủ 4 phần: **1. Vấn đề · 2. Câu hỏi cần thảo luận** (gắn đối tượng trả lời `[BA]`/`[Dev]`/`[QC]`) **· 3. Đề xuất giải pháp** (nêu rõ trade-off) **· 4. Trạng thái** (`OPEN (BLOCKING)` / `OPEN (NON-BLOCKING)` / `RESOLVED`).
2. **CẤM viết Big-O suông**:
   - Không chỉ ghi *"thuật toán là $O(n^2)$"*. Bắt buộc **quy đổi sang phép tính & thời gian ước lượng cụ thể** ở quy mô thực tế (`×2`, `×5`, `×10`) bằng ngôn ngữ dễ hiểu để BA và QC nhìn thấy hậu quả thực tế (ví dụ mất `18 giây` mỗi lần bấm Lưu).
3. **Không mặc định spec BA là tối ưu**:
   - Nếu một quy tắc nghiệp vụ gây nổ chi phí `Full Recomputation`, khóa chéo toàn hệ thống khi CRUD, hoặc tạo ngoại lệ mâu thuẫn với rule khác, Dev phải phản biện trực tiếp kèm phương án thay thế nhẹ hơn mà vẫn giữ đúng giá trị kinh doanh.
4. **Cổng chặn suy diễn, Trình bày tương tác & Chống tự chốt giả (Ambiguity Gate, Interactive Surfacing & No Self-RESOLVED — Interview-First)**:
   - Bất kỳ vấn đề nào mang trạng thái **`OPEN (BLOCKING)`** đều **CẤM tự suy diễn để code/plan tiếp**.
   - **CẤM tự đóng `RESOLVED` (No Self-RESOLVED):** Agent **TUYỆT ĐỐI CẤM** tự đánh dấu bất kỳ vấn đề hoặc giả định nào là `RESOLVED` (hay tự chuyển `**Spec Review:**` sang `Resolved`) khi chưa có xác nhận tường minh từ người dùng.
   - **CẤM hạ cấp `NON-BLOCKING` để lách cổng (No Downgrade Bypass):** Mọi điểm mờ ảnh hưởng đến **quy tắc nghiệp vụ (business rules), công thức tính toán (formulas), hoặc trường hợp biên (edge cases)** BẮT BUỘC phải gắn nhãn **`OPEN (BLOCKING)`** (cấm hạ xuống `OPEN (NON-BLOCKING)` để bỏ qua) và phải được **surface trực tiếp cho user trong chat / qua `ask_question` ít nhất một lần** trước khi chuyển sang thiết kế / lập plan (`ops-solution-design` / `plan-agent`).
   - **BẮT BUỘC Surface trực tiếp cho User ngay lập tức:** Khi phát hiện bất kỳ mục `OPEN (BLOCKING)` nào, **KHÔNG CHỈ** ghi vào file markdown rồi kết thúc im lặng — agent BẮT BUỘC **trình bày trực tiếp** các câu hỏi `OPEN (BLOCKING)` (kèm phương án đề xuất & trade-off để chọn nhanh) cho user ngay trong chat hoặc qua công cụ `ask_question`, và DỪNG chờ user phản hồi.
   - Chỉ bàn giao qua **Mechanical Clarification Gate** sang `ops-solution-design` / `plan-agent` khi mọi mục `BLOCKING` đã được user xác nhận chuyển thành `RESOLVED` và `**Spec Review:** Resolved`.
5. **Adaptive Scope (Tránh phình tài liệu vô ích)**:
   - Không ép cả 5 trục nặng nề lên các bước CRUD đơn giản (như xem chi tiết, đổi tên danh mục không đụng tính toán/tài nguyên dùng chung). Xem Bảng Adaptive Scope bên dưới để bật đúng trục cần thiết tại mỗi bước.
6. **Khóa Mục Tiêu & Chống Trôi Ngữ Cảnh (Goal Alignment Gate — Anti-Goal Drift)**:
   - Ngay trước khi bắt đầu rà soát bất kỳ bước nào, BẮT BUỘC đối chiếu **`Goal`** (mục tiêu cốt lõi) và **`Done means`** (tiêu chí hoàn thành) của spec/requirement với **prompt gốc của user**.
   - Nếu đang làm nối tiếp trong hội thoại/nhánh cũ và phát hiện ngữ cảnh chat trước thuộc một tính năng/chủ đề/slug khác hoặc spec có dấu hiệu trượt phạm vi (**Goal Drift**) → **DỪNG LẠI NGAY**, chỉ rõ điểm lệch giữa ngữ cảnh cũ với prompt gốc và **đề xuất tách phiên chat mới / worktree mới** (hoặc chờ user xác nhận lại scope) thay vì tiếp tục làm lan sang tính năng khác.

---

## 2. Adaptive Scope Gate (Bật Đúng Trục Theo Độ Phức Tạp Của Bước)

| Dấu hiệu nhận biết tại bước đang xét | Trục bắt buộc kích hoạt | Trục có thể ghi `N/A` ngắn |
| :--- | :--- | :--- |
| Bước CRUD đơn giản, không công thức, không tài nguyên dùng chung | Trục 1 (Nghiệp vụ/Biên/Quyền) | Trục 2, 3, 4 (ghi 1 dòng lý do `N/A`) |
| Có công thức tính toán, xếp hạng, chia tỷ lệ, trạng thái nhiều nhánh | Trục 1 + Trục 2 + Trục 5 (Test công thức cô lập) | Trục 4 nếu không ghi đồng thời nhiều bản ghi |
| Xử lý hàng loạt, nhiều chiều (`đối tượng × ngày × khung giờ`), có CRUD tính lại | **Đủ 5 trục** (đặc biệt Incremental CRUD & Lock Granularity) | Không bỏ sót trục nào |
| Nhiều chiến dịch / đơn hàng / luồng cùng tranh chấp tài nguyên hạn chế | **Đủ 5 trục** (bắt buộc SFMEA + Global Lock Ordering + Reconciliation) | Không bỏ sót trục nào |

---

## 3. Ba Chế Độ Thực Thi (Execution Modes)

- **Mode A — Rà soát & Bổ sung tài liệu BA/Spec có sẵn**:
  - Đọc từng bước trong tài liệu hiện có; **giữ nguyên cấu trúc các bước**, không trộn vấn đề các bước lại với nhau.
  - Ở mỗi bước: kiểm tra lỗ hổng qua 5 trục $\rightarrow$ bổ sung *Decision Table* / *Bảng quy đổi Scale* (nếu bước có công thức/vòng lặp) $\rightarrow$ chèn **`### Vấn đề cần làm rõ và thảo luận`** ngay cuối bước đó.
- **Mode B — Đồng thiết kế BA–Dev–QC từ đầu (Three Amigos + Example Mapping)**:
  - Chạy khi tính năng có thuật toán phân bổ, lịch biểu, tính tiền/hạn mức phức tạp mà `flow-requirements-elicitation` cần góc nhìn kỹ thuật phản biện sớm.
  - Với mỗi bước: chốt Rule (Blue) $\rightarrow$ thử Ví dụ số cụ thể & biên (Green) $\rightarrow$ soi Big-O / Lock / Ripple Effect $\rightarrow$ xuất câu hỏi chặn (Red) ở cuối bước.
- **Mode C — Kiểm tra Sẵn Sàng Trước Lập Plan (`Pre-Plan Readiness Gate`)**:
  - Tổng hợp các vấn đề `OPEN (BLOCKING)` còn sót rải ở từng bước (chỉ lập bảng **mục lục trỏ ngược về đúng bước**, vẫn giữ nguyên nội dung chi tiết ở cuối mỗi bước) để PO/BA/Tech Lead ký chốt trước khi chạy `plan-agent`.

---

## 3b. Vị Trí Ghi Output & Trạng Thái Bàn Giao (Handoff Contract)

- **Ghi trực tiếp vào tài liệu nguồn**: các khối `### Vấn đề cần làm rõ và thảo luận` đặt cuối từng Feature/bước trong `docs/requirements/<artifact-group-slug>-requirement.md` (hoặc file BA gốc user chỉ định). Không tạo file review riêng trừ khi user yêu cầu.
- **Cập nhật dòng trạng thái** ở header và phase trong requirement: `**Spec Review:** Not reviewed | Has OPEN (BLOCKING) | Resolved`. Đây là tín hiệu cơ học (cùng `**Clarification Rounds:**`) mà `plan-agent` (Intake Gate) và `orchestrator-agent` đọc tại **Mechanical Clarification Gate** để quyết định có được lên plan hay không.
  - Còn ít nhất 1 mục `OPEN (BLOCKING)` → cập nhật `Has OPEN (BLOCKING)`, liệt kê lại mã vấn đề trong "Câu hỏi còn tồn đọng", VÀ **surface trực tiếp ngay các câu hỏi `OPEN (BLOCKING)` cho user trong chat / qua `ask_question`** (kèm lựa chọn đề xuất) để user chốt thay vì chỉ để trong file markdown. Mọi điểm mờ về business rules, formulas, hoặc edge cases BẮT BUỘC là `OPEN (BLOCKING)` (cấm hạ `OPEN (NON-BLOCKING)`).
  - Mọi mục BLOCKING đã được **user xác nhận tường minh** là `RESOLVED` (cấm agent tự đánh `RESOLVED`) → `Resolved`.
- **Ai chạy skill này**: không có agent riêng. Main assistant nạp skill trực tiếp (do `orchestrator-agent` chọn `spec-review` hoặc user gọi `/flow-spec-review`). `ba-analyst` KHÔNG tự thực hiện phản biện kỹ thuật; nó chỉ bàn giao sang đây.
- **Thứ tự bắt buộc trong Nhánh 1**: `flow-requirements-elicitation` → `flow-spec-review` (nếu rơi vào dấu hiệu ở bảng Adaptive Scope) → `ops-solution-design` → `plan-agent`.

---

## 4. Quy Trình Thực Thi (Bước 0 → Bước 4) & 5 Trục Kiểm Định

Nạp file chi tiết [references/5-axes-audit-rubric.md](references/5-axes-audit-rubric.md) và [references/step-output-template.md](references/step-output-template.md) trước khi xuất phân tích.

0. **Bước 0 — Khóa Goal Alignment (Đối Chiếu Prompt Gốc & Chống Goal Drift — BẮT BUỘC chạy đầu tiên)**:
   - Trích xuất và đối chiếu trực tiếp **`Goal`** (mục tiêu cần đạt) và **`Done means`** (tiêu chí hoàn thành cụ thể) của tài liệu spec/requirement với **prompt gốc của user**.
   - Kiểm tra ngữ cảnh phiên hiện tại: nếu phiên chat cũ đang xoay quanh một tính năng, module hoặc `artifact-group-slug` khác, hoặc spec đang kéo thêm phạm vi không nằm trong prompt gốc (**Goal Drift**) → **DỪNG LẠI NGAY**, nêu rõ 2 điểm lệch (`Ngữ cảnh cũ` vs `Prompt gốc của user`) và **đề xuất tách phiên chat mới / worktree mới** thay vì trộn lẫn hoặc làm lan sang tính năng khác.
   - Chỉ đi tiếp sang Bước 1 khi `Goal` & `Done means` khớp 100% với prompt gốc (hoặc đã được user xác nhận scope mới bằng lời).
1. **Bước 1 — Phân rã theo từng bước quy trình (Per-Step Decomposition)**:
   - Liệt kê các bước theo đúng trình tự luồng nghiệp vụ. Áp **Adaptive Scope Gate** cho từng bước để xác định mức độ rà soát.
2. **Bước 2 — Soi 5 Trục Kiểm Định (Đọc chi tiết trong `references/5-axes-audit-rubric.md`)**:
   - **Trục 1 (Nghiệp vụ & Công thức — *ISO 29148 + Specification by Example*)**: Tìm từ ngữ mơ hồ, mâu thuẫn rule, thiếu biên/ngoại lệ; dựng **Decision Table** và ví dụ số **Given–When–Then** để phơi bày ô trống.
   - **Trục 2 (Thuật toán & Độ phức tạp — *Back-of-the-Envelope Estimation*)**: Đo Big-O, phát hiện vòng lặp lồng / tính lặp thừa; **quy đổi ra số phép toán và thời gian ước lượng (ms/giây)** dựa trên chi phí RAM/SSD/DB để BA & QC hiểu trực quan.
   - **Trục 3 (Hiệu năng & Mở rộng — *Incremental vs Full Recomputation + SEI ATAM*)**: Kiểm tra kịch bản `×2 / ×5 / ×10`; so sánh *tính lại toàn bộ* vs *cập nhật gia tăng (`Dirty-Range Delta`)*; chỉ ra **Sensitivity Point** và **Tradeoff Point**; kiểm tra nguy cơ CRUD khóa chéo thực thể khác.
   - **Trục 4 (Nhất quán & Dây chuyền — *Software FMEA + Contention Control*)**: Vẽ đường lan truyền nếu lệch $\pm 1$ đơn vị; xét **Lock Granularity**, **Global Lock Ordering** (chống deadlock), **OCC (`RowVersion`)**, **Idempotency** và **Reconciliation Job** tự kiểm/khôi phục.
   - **Trục 5 (Triển khai & Bảo trì — *RFC / Design Doc Checklist*)**: Đánh giá **Alternatives Considered**, tách **Pure Formula Kernel** khỏi DB để test độc lập từng bước/công thức, xét **Feature Flag** & **Expand-and-Contract Migration**.
3. **Bước 3 — Viết phân tích + Khối `Vấn đề cần làm rõ và thảo luận` vào cuối từng bước**:
   - Tuân thủ đúng template trong [references/step-output-template.md](references/step-output-template.md). Mọi giả định kỹ thuật chưa có nguồn xác thực phải gắn nhãn `[Cần xác nhận]`.
4. **Bước 4 — Chốt Gate, Interactive Surfacing & Bàn giao**:
   - Nếu còn mục `OPEN (BLOCKING)` (bao gồm mọi điểm mờ về business rules, formulas, edge cases — không được hạ xuống `OPEN (NON-BLOCKING)` hay tự đánh `RESOLVED`): Cập nhật `**Spec Review:** Has OPEN (BLOCKING)`, **surface trực tiếp toàn bộ câu hỏi `OPEN (BLOCKING)` (kèm phương án đề xuất) lên chat / `ask_question` ít nhất một lần ngay lập tức**, và DỪNG chờ user/BA/Dev/QC xác nhận tường minh trước khi thiết kế DB/plan/code.
   - Chỉ sau khi user đã xác nhận chốt mọi mục `BLOCKING` thành `RESOLVED`: Cập nhật `**Spec Review:** Resolved`, bàn giao các quyết định đã chốt qua **Mechanical Clarification Gate** sang `ops-solution-design` / `plan-agent`, và chuyển các mục `OPEN (NON-BLOCKING)` cần theo dõi dài hạn sang `flow-risk` (nếu cần).

---

## 5. Đối Chiếu Chất Lượng (Bad vs Good)

### Bad (Phân tích chung chung, gom cuối file, không giải thích tác động)

> - Thuật toán phân bổ chạy `O(n²)` nên có thể chậm khi dữ liệu lớn.
> - Cần kiểm tra lại công thức tính phân bổ và xử lý đồng thời khi nhiều người sửa cùng lúc. *(Gom 1 dòng chung cuối tài liệu, BA/QC không biết chậm bao nhiêu, chậm ở bước nào, sai lệch sẽ hỏng gì và phải chốt câu hỏi gì).*

### Good (Phân tích gắn đúng bước, có ví dụ số cho BA/QC & cấu trúc 3 phần)

> *(Đặt ngay cuối **Bước 3: Lưu và tính lại lịch phân bổ theo chu kỳ**)*
>
> **Đánh giá quy mô & độ phức tạp cho BA/QC:**
> Hiện tại hệ thống duyệt qua `D` ngày × `R` tài nguyên × `S` khung đơn vị theo vòng lặp lồng (`O(R × D × S²)`), và mỗi lần sửa 1 bản ghi lại xóa/tính lại toàn bộ chu kỳ.
> - Ở mức hiện tại (`50` tài nguyên × `30` ngày × `20` đơn vị/ngày): `~600,000` phép so sánh; kèm truy vấn kiểm tra từng ô (`150 µs`/lần đọc ngẫu nhiên) mất khoảng `~1.2 giây`.
> - Khi tăng **×10** (`500` tài nguyên × `90` ngày × `40` đơn vị/ngày): khối lượng tăng lên **~72 triệu phép tính** (tăng ~120 lần, không phải 10 lần), thao tác bấm Lưu dự kiến vượt **15–40 giây** và giữ khóa ghi suốt thời gian đó.
>
> #### Vấn đề cần làm rõ và thảo luận
>
> **Vấn đề 3.1 — Xóa và tính lại toàn bộ chu kỳ khi chỉnh sửa một phần dữ liệu**
> 1. **Vấn đề:** Khi người dùng chỉ đổi cấu hình cho `2 ngày` trong chu kỳ `90 ngày`, quy tắc hiện tại yêu cầu tính lại toàn bộ `90 ngày` và giữ khóa trên toàn bộ tài nguyên liên quan, làm nghẽn thao tác CRUD của các bản ghi khác dùng chung tài nguyên trong `88 ngày` còn lại.
> 2. **Câu hỏi cần thảo luận:**
>    - `[BA]` Khi chỉnh sửa cục bộ (chỉ đổi ngày $t_1..t_2$ hoặc tăng/giảm một phần hạn mức), nghiệp vụ có bắt buộc phải phân bổ lại những ngày trước ngày sửa hoặc các ngày ngoài phạm vi sửa không?
>    - `[QC]` Nếu cho phép tính lại cục bộ theo `Dirty-Range (t1..t2)`, biên chứng minh toàn vẹn tổng chu kỳ cần đối soát theo quy tắc nào?
>    - `[Dev]` Hệ thống có chấp nhận khóa theo hạt `(ResourceId, Date)` sắp theo thứ tự ID tăng dần thay vì khóa toàn bộ chiến dịch/thực thể cha không?
> 3. **Đề xuất giải pháp:** Chuyển sang **Incremental Dirty-Range Recalculation** — chỉ tính lại đúng tập `(ResourceId, Date)` bị tác động kèm **Global Lock Ordering** theo `(ResourceId, Date)` để loại trừ deadlock. *Trade-off:* Code điều phối phức tạp hơn bản xóa-làm-lại toàn bộ khoảng 20%, nhưng đưa thời gian CRUD từ hàng chục giây về mức dưới `200 ms` và cô lập hoàn toàn ảnh hưởng sang các ngày không đổi.
> 4. **Trạng thái:** `OPEN (BLOCKING)`

---

## Done when

- **Goal Alignment Gate đạt**: `Goal` và `Done means` của spec đã được đối chiếu khớp với prompt gốc của user; không có dấu hiệu Goal Drift từ ngữ cảnh chat/tính năng cũ (hoặc đã dừng và đề xuất tách phiên/worktree mới).
- Từng bước quy trình đều đã qua kiểm tra theo **Adaptive Scope Gate** và có mục **`### Vấn đề cần làm rõ và thảo luận`** đặt ngay cuối chính bước đó.
- Mọi phân tích thuật toán/hiệu năng đều có **con số ước lượng cụ thể bằng ngôn ngữ dễ hiểu cho BA/QC** (không chỉ ghi Big-O trừu tượng).
- Toàn bộ mục `OPEN (BLOCKING)` được liệt kê rõ người chịu trách nhiệm chốt (`[BA]`/`[Dev]`/`[QC]`) VÀ đã được **surface trực tiếp cho user trong chat / qua `ask_question`** ngay lập tức (không chỉ ghi trong markdown) trước khi chuyển sang `ops-solution-design` hoặc `plan-agent`.
- Dòng `**Spec Review:**` ở header và phase trong requirement đã được cập nhật đúng (`Has OPEN (BLOCKING)` hoặc `Resolved`).

## Next step

- `**Spec Review:** Resolved` → qua **Mechanical Clarification Gate** bàn giao `ops-solution-design`, sau đó `plan-agent` (Intake Gate sẽ đọc `**Clarification Rounds:**` và `**Spec Review:**`).
- `Has OPEN (BLOCKING)` → DỪNG; surface trực tiếp câu hỏi `OPEN (BLOCKING)` trong chat / `ask_question` để user chốt ngay, sau đó chạy lại skill này ở Mode C để chuyển trạng thái.
- Mục `OPEN (NON-BLOCKING)` cần theo dõi dài hạn → ghi `flow-risk`.
