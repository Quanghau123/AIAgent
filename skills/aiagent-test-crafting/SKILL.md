---
name: aiagent-test-crafting
description: Nhạc trưởng thiết kế kiểm thử 2 cổng (Dual-Gate Testing) & Săn lỗi nghiệp vụ (Business Omission Hunter). Rào trước kịch bản lỗi, quét vỡ lan và làm rõ nghiệp vụ ở Gate 1 (Pre-Code), nghiệm thu hộp đen thực chứng ở Gate 2 (Pre-QC).
---

# Bulletproof Test Crafting & Dual-Gate Verification

Skill chuyên trách đóng vai trò **Nhạc trưởng thiết kế kiểm thử & Săn lỗi** (Test Architect & Bug Hunter) trong hệ sinh thái AIAgent. Skill giải quyết triệt để 3 nỗi đau kinh niên của lập trình viên:
1. **Lọt lỗi nghiệp vụ ngầm (Business Omissions)** do chỉ test Happy Path, không bao quát các bất biến sống còn, cỗ máy trạng thái, phân quyền hay thất bại dở dang.
2. **Vỡ lan ngoài ý muốn (Blast Radius Neglect)** do sửa code cục bộ mà quên quét các bên liên quan (API callers, background jobs, DB triggers/foreign keys, cache, message consumers).
3. **Thử nghiệm cảm tính & "AI Test Slop"** do chỉ assert mock nội bộ vô nghĩa (`Received(1)`), tự tin báo xong nhưng sang QC hoặc lên Production vẫn chết lỗi.

---

## 1. Triết Lý Cốt Lõi: Kiến Trúc Cổng Kép (Dual-Gate Testing Framework)

Để không lãng phí thời gian viết code sai giả định rồi phải đập đi xây lại, quy trình kiểm thử bắt buộc phải chia làm **2 nhịp độc lập**:

```text
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ NHỊP 1: CỔNG ĐẦU (GATE 1 - PRE-CODE GATE) — "RÀO TRƯỚC LỖI & CHỐT NGHIỆP VỤ"          │
│ 1. Blast Radius Scan (LSP / Call Chain: Ai gọi? DB? Queue? Cache?)                    │
│ 2. Bộ Lọc Bắt Bệnh Nghiệp Vụ 6 Chiều (Invariants, State, Boundary, Limits, Saga)       │
│ 3. Ambiguity Gate (đồng bộ Clarification Synapse): Surface câu hỏi qua ask_question/chat! │
│ 4. Sinh Ma Trận Test Case (Unit + Integration + E2E Scenarios)                         │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
                                            ▼ (Lập trình viên thi công code bám sát ma trận)
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ NHỊP 2: CỔNG CUỐI (GATE 2 - PRE-QC GATE) — "NGHIỆM THU HỘP ĐEN THỰC CHỨNG"             │
│ 1. Chạy thực thi 100% Test Suite tự động (Unit Test + Integration Test)               │
│ 2. Triệt tiêu Mock Slop: Assert State thực tế của Entity, dữ liệu DB thật, Outbox Event │
│ 3. Xác minh tính Lũy đẳng (Idempotency) & Hoàn tác sạch dữ liệu (Atomic Rollback)      │
│ 4. Xuất bản QC Handoff Checklist kèm evidence log thực tế sang `docs/Test/`            │
│    (Fast-Track: evidence được xuất trực tiếp trong chat, không tạo file)                │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 1.1. Cơ Chế Phản Xạ Thích Ứng (Adaptive Latency Reflex / Tiered Throttle Gate)

Để đảm bảo an toàn tuyệt đối mà **không làm chậm các tình huống khẩn cấp (Hotfix/P0/P1)**, hệ thống kích hoạt cơ chế phân tầng phản xạ kiểm thử tự động:

- **Chế độ Toàn phần (Full-Scan Mode / Deep Probing)**:
  - *Phạm vi:* Áp dụng cho Nhánh 1 (New Feature), Nhánh 2 (Delta Expansion), Nhánh 4 (Refactor) và Bugfix phức tạp.
  - *Giao thức:* Kích hoạt toàn bộ 6 trục Bộ Lọc Nghiệp Vụ, phân tích giá trị biên (BVA), xây dựng ma trận SFDIPOT, chặn cổng làm rõ điểm mù và nghiệm thu hộp đen hai cổng đầy đủ.
- **Chế độ Phản xạ Siêu tốc (Rapid-Synapse Mode / Micro-Gate)**:
  - *Phạm vi:* Dành riêng cho `Fast-Track` (Hotfix khẩn cấp production/staging) và micro-feature cục bộ.
  - *Giao thức:* 
    1. *Quick Callers Probing (≤ 30s):* Quét nhanh callers qua LSP (`mcp__lsp__find_callers`) để đảm bảo không gãy API contract. Nếu môi trường không có công cụ LSP, **fallback ngay sang `Grep` / `rg` / `Select-String`** tìm toàn bộ tham chiếu symbol trong `src/` và `tests/`.
    2. *Surgical Repro Test:* Viết duy nhất 1 failing test case tái hiện chính xác lỗi (Red) $\rightarrow$ sửa code $\rightarrow$ verify xanh (Green).
    3. *Zero-Doc Footprint:* Bỏ qua toàn bộ ma trận 6 chiều và file trung gian, báo cáo nghiệm thu trực tiếp trong chat, triệt tiêu hoàn toàn độ trễ quy trình.

---

## 2. Gate 1 — Cổng Đầu: Rào Trước Kịch Bản Lỗi & Chốt Nghiệp Vụ

**Thời điểm kích hoạt:** BẮT BUỘC chạy ngay khi bắt đầu bất kỳ task nào có can thiệp hoặc sửa đổi mã nguồn (Feature mới, Sửa bug/Hotfix, Refactor luồng cũ, Đổi logic nghiệp vụ).

### Bước 1.1: Quét Bán Kính Vỡ Lan (Blast Radius & Call Chain Analysis)
Trước khi chạm vào 1 file/hàm:
1. Gọi LSP `blast_radius` hoặc `find_callers`, `find_references` trên tất cả exported symbols sắp sửa. *(Fallback khi không có LSP: dùng `Grep` / `rg` / `Select-String` quét callers, interface implementations, DI registrations và test references liên quan.)*
2. Trả lời bảng **Cross-Impact Matrix**:
   - **Direct Callers**: Ai đang gọi trực tiếp hàm/API này? (Controller, Handler, Service).
   - **Indirect / Background Consumers**: Có Background Job (Hangfire/Quartz), Worker, hoặc Message Consumer (RabbitMQ/MQTT/Kafka) nào đang tiêu thụ model/event này không?
   - **Data Layer Constraints**: Bảng DB có Foreign Key cascade, Index unique, Trigger, hay Computed Column nào bị ảnh hưởng không?
   - **Cache & Downstream**: Redis cache key có bị phân kỳ (divergence) hoặc quên invalidate không? Downstream API đối tác có bị đổi contract không?

### Bước 1.2: Bộ Lọc Bắt Bệnh Nghiệp Vụ 6 Chiều (The 6-Dimension Business Hunter)
Đưa yêu cầu qua 6 lăng kính nghiệp vụ để săn tìm các kịch bản bị bỏ quên:

1. **Trục 1: Bất biến nghiệp vụ sống còn (Core Domain Invariants)**
   - *Câu hỏi:* Quy tắc nào TUYỆT ĐỐI KHÔNG ĐƯỢC PHÉP vi phạm trong bất kỳ hoàn cảnh nào?
   - *Ví dụ:* Số dư ví không được âm; Đơn đã xuất kho không được hủy trực tiếp; Không được giảm giá vượt quá 70% giá trị đơn hàng.
2. **Trục 2: Ma trận cỗ máy trạng thái toàn diện (State Machine Matrix)**
   - Lập ma trận Trạng thái hiện tại $\times$ Hành động:
     - Với mỗi ô, xác định rõ: `Hợp lệ (Allowed)` hay `Bị cấm (Illegal Transition)`.
     - *Bắt lỗi:* Đơn `Cancelled` cố thanh toán; Đơn `Delivered` cố đổi địa chỉ nhận hàng; Vé đã `CheckedIn` cố hoàn vé.
3. **Trục 3: Đa chủ thể, phân quyền & sở hữu dữ liệu (Multi-Actor & Authorization)**
   - User A dùng ID của User B để sửa đổi/xem thông tin (IDOR).
   - Quyền hạn theo vai trò: Khách hàng vs Thu ngân vs CSKH vs Quản trị viên (Admin).
   - Quyền hạn theo thời gian: Đơn sau 24h chỉ Admin mới có quyền mở lại để xử lý.
4. **Trục 4: Tiền tệ, số học làm tròn & hạn mức (Limits, Currency & Concurrency)**
   - Bài toán làm tròn tiền tệ (Rounding errors): Chia 100.000đ cho 3 người có bị hụt 1đ không?
   - Giới hạn biên: Số dư bằng đúng 0, voucher còn đúng 1 lượt dùng cuối cùng, giỏ hàng đạt số lượng tối đa cho phép.
   - Race condition: 2 yêu cầu bấm thanh toán cùng 1 mili-giây có trừ tiền 2 lần hay nhân đôi số lượng không?
5. **Trục 5: Thất bại dở dang & Bù trừ (Saga Compensation & Partial Failure)**
   - Chuỗi xử lý gồm Bước 1 $\rightarrow$ Bước 2 $\rightarrow$ Bước 3.
   - Nếu Bước 3 bị lỗi hoặc timeout: Dữ liệu ở Bước 1 và Bước 2 có được Rollback sạch sẽ không, hay bị treo ở trạng thái dở dang (dirty state)?
6. **Trục 6: Cổng phát hiện điểm mù & thảo luận trước (Pre-Code Ambiguity Gate — đồng bộ Clarification & Ambiguity Synapse)**
   - Phát hiện các giả định ngầm mà tài liệu chưa nêu rõ.
   - **QUY TẮC BẮT BUỘC (Interview-First Alignment):** Nếu phát hiện câu hỏi nghiệp vụ chưa có câu trả lời rõ ràng, **DỪNG LẠI NGAY LẬP TỨC** và **surface trực tiếp** câu hỏi (kèm lựa chọn đề xuất) tới User/PO qua `ask_question` hoặc chat để chốt phương án trước khi bắt đầu code — đồng bộ cùng **Clarification & Ambiguity Synapse** ở Stage 1!

### Bước 1.3: Kỹ Thuật Sinh Ma Trận Test Case Chuẩn Hóa
Áp dụng các kỹ thuật chính thống:
- **Equivalence Partitioning & Boundary Value Analysis (BVA):** Min, Min-1, Min+1, Max, Max-1, Max+1, 0, Null, Empty.
- **SFDIPOT Heuristic (James Bach):**
  - *Structure:* Code, DB schema, thư mục.
  - *Function:* Tính năng, logic tính toán.
  - *Data:* Input hợp lệ, input dị thường, chuỗi Unicode, SQL injection payload.
  - *Interfaces:* API, message queue, webhooks.
  - *Platform:* Môi trường OS, cấu hình môi trường staging vs prod.
  - *Operations:* Thao tác của người dùng thực, retry liên tục.
  - *Time:* Concurrency, timeout, hết hạn token, chênh lệch múi giờ UTC.
- **Ma Trận Đối Xứng, Feature Flag & Batch (Khi sửa logic đa nguồn / nhánh PR):**
  - *Bi-directional Symmetry & Feature Flag:* Bao quát cả 2 chiều tương tác (`A -> B` và `B -> A`) dưới cả hai trạng thái cờ (`Flag = true` và `Flag = false`), gồm cả edge case khi tắt cờ và tài nguyên đã kín 100%.
  - *Same-Source / Same-Tier Guard:* Khóa thêm test chứng minh bản sửa không làm thủng các luật chặn trùng hợp lệ cũ.
  - *Query Filter & Batch Resilience:* Kiểm tra filter đọc dữ liệu (`GetAsync` vs `Inspect`) và xử lý batch hỗn hợp (mixed invalid + live items) vs batch toàn bộ stale.
  - *Toàn bộ phạm vi nhánh/PR:* Liệt kê mọi commit/thay đổi cùng nhánh để không bỏ sót luồng đi kèm.

---

## 3. Gate 2 — Cổng Cuối: Nghiệm Thu Hộp Đen Thực Chứng (2 Cấp)

**Thời điểm kích hoạt:** Sau khi code xong và trước khi tuyên bố hoàn thành hoặc bàn giao sang đội ngũ QC.

Phân loại đúng cấp thực chứng theo vùng chạm — **tuyệt đối không dùng Unit Test mock/in-memory để thay thế cho Live E2E khi luồng đụng hạ tầng thật**:
- **Cấp 1 — Unit / Domain Gate (`skills/code-unit-test`):** Áp dụng cho pure domain logic, validator, calculation, mapper.
- **Cấp 2 — Live E2E / Integration Gate (`skills/infra-e2e-verification`):** Bắt buộc khi task chạm Worker, Redis Stream/Queue, Background Job, Query Filter phức tạp, Feature Flag, hoặc tái hiện bug production.

### Bước 2.1: Triệt Tiêu "AI Test Slop" (Anti-Slop Testing Rules)
- **CẤM:** Viết test chỉ để assert mock gọi hàm nội bộ (ví dụ: `_repo.Received(1).GetById(...)`). Đây là bài test giòn (brittle test), code refactor sạch là test gãy dù logic đúng.
- **BẮT BUỘC Assert Hộp Đen (Black-Box Assertions):**
  - Assert State biến đổi của Domain Entity (ví dụ: `order.Status.ShouldBe(OrderStatus.Paid)`).
  - Assert Database thật (hoặc Testcontainers / DB clone cô lập cho E2E; lưu ý In-Memory không thay được SQL constraint, query filter hay stream consumer): Record có được lưu đúng schema không?
  - Assert Outbox Event: Event `OrderPaidIntegrationEvent` có được publish ra outbox table với payload chính xác không?
  - Assert Atomic Rollback: Khi ném Exception, kiểm tra entity không bị mutated dở dang.
- **Quy tắc riêng cho Cấp 2 (Live E2E — xem chi tiết `skills/infra-e2e-verification/SKILL.md`):**
  - Cô lập hoàn toàn bằng env vars (`ConnectionStrings`, `RedisStreams__Prefix/Group`, `CacheSettings__InstanceName`), **không sửa `appsettings*.json` trong repo**.
  - Với bug production: chạy **Before Baseline** trước khi verify **After Fix**.
  - Áp dụng **3-Way Truth Check**: mọi case E2E chỉ đạt PASS khi khớp đồng thời **(a) Output Stream/API**, **(b) DB Commit thật**, và **(c) Server Log**.
  - Nếu UI bị khóa SSO ngoài: không giả mạo JWT/bypass auth; verify API/Worker + DB/Log và render báo cáo HTML từ dữ liệu thật ở `scratch/` để chụp ảnh bằng chứng.

### Bước 2.2: Kiểm Thử Lũy Đẳng & Chống Đua (Idempotency & Race Condition)
- Gửi 2 request giống hệt nhau cùng lúc (hoặc liên tiếp):
  - Request 1: Thành công, xử lý nghiệp vụ.
  - Request 2: Trả về kết quả của Request 1 hoặc báo `Conflict`, TUYỆT ĐỐI không thực hiện trừ tiền hoặc nhân bản record lần 2.
- Trên Redis Stream/Queue E2E: dọn DB + `XTRIM MAXLEN 0` trước khi bật worker (tránh *Stale Pending Drain Bug*), và chờ kết quả theo tập `IdempotencyKey`/`CorrelationId` thay vì `XLEN` hay `sleep` cứng.

### Bước 2.3: Bộ Hồ Sơ Nghiệm Thu Bàn Giao QC (QC Handoff Checklist)
Xuất bản nội dung nghiệm thu vào `docs/Test/<slug>-test-guide.md` (hoặc nhúng trực tiếp vào hội thoại chat nếu ở chế độ Fast-Track / Rapid-Synapse Mode) với đầy đủ:
1. Ma trận đối chiếu: Yêu cầu AC $\rightarrow$ Mã Test Case $\rightarrow$ Trạng thái PASS.
2. Log bằng chứng thực thi (Evidence Output) từ test runner thật (`dotnet test`, `pytest`, `npm test`).
3. Danh sách các vùng ảnh hưởng (Blast Radius) đã kiểm tra an toàn.

### Bước 2.4: Khóa Ràng Buộc Hộp Đen Cơ Học (Mechanical Black-Box Enforcement Gate)
- Dây thần kinh chuyển tiếp sang kỹ năng `flow-test-guide-output` bị **khóa cưỡng bức (hard-locked)**:
  - Nếu thiếu log thực chứng từ test runner thật hoặc thiếu snapshot kiểm tra Entity/DB state biến đổi, hệ thống BỊ CHẶN xuất bản test guide.
  - Ngăn chặn tuyệt đối tình trạng lập trình viên/agent sinh tài liệu bàn giao QC dựa trên giả định hoặc suy luận cảm tính.
  - **Ngoại lệ Fast-Track (Zero-Doc Footprint)**: Khi ở chế độ Fast-Track, bằng chứng thực chứng của Gate 2 (lệnh chạy, kết quả pass/fail, log thực thi) được xuất trực tiếp trong tin nhắn chat (chat-embedded evidence). Khóa cứng này KHÔNG ép buộc tạo file vật lý `docs/Test/` trong các tình huống hotfix/micro-patch khẩn cấp.

### Bước 2.5: Vòng Lặp Phản Hồi Hai Chiều (Bidirectional Neural Synapse Loop)
- **Kết nối hai chiều với `aiagent-review`**:
  - Khi reviewer phát hiện defect ở mức `Critical` hoặc `High` (nghi vấn Race Condition, IDOR, rò rỉ bộ nhớ, hoặc vi phạm Domain Invariant) $\rightarrow$ Không chỉ dừng lại ở nhận xét bằng lời.
  - Lập tức phóng xung thần kinh kích hoạt `aiagent-test-crafting` thiết kế một **Proof-of-Concept Failing Test (Repro Test)** nhằm thực chứng lỗi trên môi trường kiểm thử thực tế. Nếu test pass, nghi vấn được giải tỏa; nếu test fail, lỗi được chứng minh 100% bằng chứng cứ kỹ thuật.

---

## 4. Code Mẫu Thực Chiến Đối Lập (Bad vs Good Pattern)

### Kịch bản: Xử lý thanh toán đơn hàng có áp dụng Voucher

#### ❌ BAD PATTERN: "AI Test Slop" — Test cảm tính, phụ thuộc Mock
```csharp
[Fact]
public async Task PayOrder_ShouldCallRepository_WhenCalled()
{
    // SAI LẦM 1: Mock toàn bộ từ đầu đến cuối
    var repoMock = Substitute.For<IOrderRepository>();
    var handler = new PayOrderHandler(repoMock);
    var command = new PayOrderCommand(Guid.NewGuid());

    repoMock.GetByIdAsync(command.OrderId).Returns(new Order { Id = command.OrderId });

    await handler.Handle(command, CancellationToken.None);

    // SAI LẦM 2: Đi assert xem mock có được gọi không, hoàn toàn bỏ lọt:
    // - Đơn đã hủy có thanh toán được không? (State Machine)
    // - Voucher hết hạn có bị trừ không? (Boundary)
    // - Khách bấm thanh toán 2 lần cùng lúc thì sao? (Idempotency)
    await repoMock.Received(1).SaveChangesAsync(Arg.Any<CancellationToken>());
}
```

#### ✅ GOOD PATTERN: Bulletproof Black-Box Test — Bắt Trọn 4 Góc Nhìn
```csharp
public class OrderPaymentTests
{
    // GÓC 1: Core Invariant & State Transformation
    [Fact]
    public async Task PayOrder_WithValidPendingOrder_ShouldTransitionToPaidAndRaiseOutboxEvent()
    {
        // Arrange
        var order = Order.CreateDraft(customerId: Guid.NewGuid(), totalAmount: 100_000);
        order.SubmitForPayment(); // State: PendingPayment

        // Act
        var result = order.ApplyPayment(paymentReference: "PAY_123456", paidAmount: 100_000);

        // Assert Hộp Đen:
        result.IsSuccess.ShouldBeTrue();
        order.Status.ShouldBe(OrderStatus.Paid);
        order.DomainEvents.ShouldContain(e => e is OrderPaidDomainEvent);
    }

    // GÓC 2: Tư duy ngược (Negative Guardrail) & State Protection
    [Fact]
    public async Task PayOrder_WhenOrderAlreadyCancelled_ShouldThrowBusinessExceptionAndKeepStateUnmutated()
    {
        // Arrange: Đơn hàng đã bị hủy
        var order = Order.CreateDraft(customerId: Guid.NewGuid(), totalAmount: 100_000);
        order.Cancel(reason: "Customer changed mind");

        // Act & Assert: Chặn đứng hành vi bất hợp pháp
        var ex = Should.Throw<BusinessRuleValidationException>(() =>
            order.ApplyPayment(paymentReference: "PAY_ILLEGAL", paidAmount: 100_000));

        ex.ErrorCode.ShouldBe("ORDER_ALREADY_CANCELLED");
        // Bắt buộc State không bị sửa đổi dở dang
        order.Status.ShouldBe(OrderStatus.Cancelled);
        order.PaidAt.ShouldBeNull();
    }

    // GÓC 3: Đột biến biên (Boundary Value) & Tiền tệ
    [Theory]
    [InlineData(99_999)]  // Thiếu 1 đồng
    [InlineData(100_001)] // Thừa 1 đồng
    public void PayOrder_WhenPaidAmountDoesNotMatchExactTotal_ShouldReject(decimal invalidAmount)
    {
        var order = Order.CreateDraft(customerId: Guid.NewGuid(), totalAmount: 100_000);
        order.SubmitForPayment();

        Should.Throw<InvalidPaymentAmountException>(() =>
            order.ApplyPayment("PAY_MISMATCH", invalidAmount));
    }

    // GÓC 4: Lũy đẳng (Idempotency & Concurrent Retries)
    [Fact]
    public async Task PayOrder_WhenCalledTwiceWithSamePaymentRef_ShouldBeIdempotentWithoutDoubleCharge()
    {
        var order = Order.CreateDraft(customerId: Guid.NewGuid(), totalAmount: 100_000);
        order.SubmitForPayment();

        // Lần 1: Thành công
        order.ApplyPayment("PAY_DUP_REF", 100_000);

        // Lần 2: Client retry do lag mạng -> Phải xử lý an toàn
        var secondAttempt = order.ApplyPayment("PAY_DUP_REF", 100_000);
        
        secondAttempt.IsSuccess.ShouldBeTrue();
        order.Status.ShouldBe(OrderStatus.Paid);
        order.PaymentTransactions.Count.ShouldBe(1); // Không nhân đôi giao dịch
    }
}
```

---

## 5. Bảng Tự Kiểm Soát Chất Lượng Test (Self-Audit Checklist)

Trước khi chuyển task sang done hoặc đẩy sang QC, Agent tự kiểm tra:
- [ ] Đã quét Blast Radius chưa? Có bên liên quan nào (Queue, DB, Cache) bị bỏ sót không?
- [ ] Đã rà soát Bộ Lọc Nghiệp Vụ 6 Chiều chưa? Có bất biến hoặc cỗ máy trạng thái nào bị bỏ ngỏ không?
- [ ] Đã thảo luận và chốt các câu hỏi nghiệp vụ mơ hồ TRƯỚC KHI CODE chưa?
- [ ] Test có rơi vào bẫy Mock Slop không? Đã assert State Entity và DB thật chưa?
- [ ] Đã có test case cho Lũy đẳng (Idempotency) và Atomic Rollback khi gặp exception chưa?
- [ ] Toàn bộ test suite đã chạy thật và PASS 100% kèm evidence log chưa?
- [ ] (Nếu có Live E2E) Đã cô lập DB/Redis prefix qua env vars, đối chiếu 3-Way Truth Check (Stream/API + DB + Log), kiểm tra Feature Flag `true/false`, dọn sạch background tasks và `git status -s` chưa?

## Done when:
- Cả Gate 1 (Blast Radius + 6 chiều nghiệp vụ + chốt điểm mờ) và Gate 2 (test suite chạy thật pass 100% + assert DB/State) đều hoàn tất.
- Tài liệu QC Handoff sẵn sàng (hoặc evidence chat nếu ở Rapid-Synapse Mode).

## Next step:
- Bàn giao artifact `docs/Test/<artifact-group-slug>-test-guide.md` qua `flow-test-guide-output`, hoặc chuyển sang `flow-delivery-report` / `aiagent-review`.
