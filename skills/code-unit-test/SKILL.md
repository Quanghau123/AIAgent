---
name: code-unit-test
description: "Cẩm nang Unit Test thực chiến: tối giản số lượng bài test, test trúng bản chất theo tư duy ngược, bảo vệ bất biến nghiệp vụ, kiểm tra biên và tính lũy đẳng."
---

# Lean High-Leverage Unit Testing

Skill này hướng dẫn xây dựng các bài Unit Test chất lượng cao, tối ưu thời gian thực thi và chi phí token. Mục tiêu cốt lõi: **Viết ít test nhưng bắt trúng lỗi thật, bảo vệ đúng bất biến nghiệp vụ, tránh bẫy brittle test.**

> **Liên kết nơ-ron:** Skill này là thành phần thực thi Unit Test trong kiến trúc Cổng Kép. Trước khi code hoặc viết test, Agent bắt buộc kích hoạt Gate 1 của `skills/aiagent-test-crafting` để quét sạch Bán Kính Vỡ Lan (Blast Radius) và rà soát Bộ Lọc Bắt Bệnh Nghiệp Vụ 6 Chiều.

---

## 1. Nỗi đau cần loại bỏ: "AI Test Slop"

Khi viết test tự động, AI thường mắc các sai lầm nghiêm trọng sau:
- **Test lại Mock thay vì Test Logic**: Đi assert `_repo.Received(1).GetById(...)` cho mọi dòng code nội bộ. Khi refactor code sạch hơn, toàn bộ test vỡ dù logic đúng.
- **Viết hàng chục test vụn vặt vô giá trị**: Test getter, setter, test null check hiển nhiên, tốn thời gian chạy `dotnet test` mà bỏ lọt bug nghiêm trọng.
- **Bỏ quên các trường hợp tai họa**: Không test khi có tranh chấp số dư, không test trạng thái đơn hàng bị nhảy cóc, không test dữ liệu bị sửa đổi ngoài ý muốn.

**Quy tắc vàng:** Một chức năng thông thường chỉ cần **3 đến tối đa 5 bài test chất lượng cao**, đại diện cho các góc nhìn sống còn.

---

## 2. Cổng bắt buộc: "Test Objective Matrix"

Trước khi viết bất kỳ file test nào, Agent bắt buộc phải xác định 3 yếu tố sau:

```text
1. Target Invariant (Bất biến nghiệp vụ sống còn):
   Quy tắc nghiệp vụ nào KHÔNG BAO GIỜ được phép bị vi phạm?
   Ví dụ: Số dư tài khoản không được âm; Đơn hàng đã hủy không được phép thanh toán.

2. Catastrophic Failure Mode (Điểm gãy thảm họa):
   Nếu lập trình viên sửa ẩu, kịch bản tai hại nhất trên Production là gì?
   Ví dụ: Khách bị trừ tiền 2 lần khi mạng lag; Khách dùng lại voucher đã hết hạn.

3. Black-Box Assertion (Khẳng định hộp đen):
   Khẳng định nào chứng minh kết quả đúng mà KHÔNG quan tâm bên trong hàm viết thế nào?
   Ví dụ: Assert giá trị trả về, assert State của Entity, assert Domain Event phát ra.
```

---

## 3. Chiến lược 4 góc kiểm thử (The 4-Angle Testing Strategy)

Thay vì viết 10-15 test dàn trải, chỉ chọn tối đa 4 bài test tương ứng với 4 góc nhìn:

```text
                     ┌──────────────────────────────────────────────┐
                     │ 1. Core Invariant (Hạnh phúc & Toàn vẹn)     │
                     │    Nghiệp vụ tính đúng, state cuối chuẩn xác │
                     └──────────────────────┬───────────────────────┘
                                            │
        ┌───────────────────────────────────┼───────────────────────────────────┐
        │                                   │                                   │
┌───────▼──────────────────────────┐ ┌──────▼──────────────────────────┐ ┌──────▼──────────────────────────┐
│ 2. Tư duy ngược (Inversion)      │ │ 3. Đột biến biên (Boundary)      │ │ 4. Idempotency & Rollback        │
│    Cố tình bẻ gãy: chặn đứng     │ │    0, số âm, max limit, off-by-1 │ │    Gọi lặp lại 2 lần (retry),    │
│    trạng thái sai, giữ sạch state│ │    khoảng cách 1 giây/1 đồng xu  │ │    lỗi downstream không để rác    │
└──────────────────────────────────┘ └─────────────────────────────────┘ └──────────────────────────────────┘
```

### Góc 1: Core Invariant (Nghiệp vụ cốt lõi)
- Đưa input hợp lệ vào.
- Kiểm tra kết quả tính toán chính xác và trạng thái Entity biến đổi đúng cam kết.

### Góc 2: Tư duy ngược (Inversion / Negative Guardrail - Quan trọng nhất)
- Đặt câu hỏi: *"Hành vi nào là bất hợp pháp mà hệ thống bắt buộc phải từ chối?"*.
- Đưa vào: User A cố sửa dữ liệu User B (vi phạm sở hữu), đơn đã hủy cố thanh toán (sai state machine), dữ liệu gian lận giá.
- **Yêu cầu nghiệm thu**: Ném đúng Custom Business Exception và **toàn bộ dữ liệu của Entity phải nguyên vẹn (Unmutated)**, không bị sửa đổi dở dang.

### Góc 3: Đột biến biên (Boundary Mutation)
- Đánh trúng các lỗi `off-by-one` (`>` thay vì `>=`, `<` thay vì `<=`).
- Các điểm gãy: Giá trị bằng đúng 0, số dư vừa đủ chi trả, voucher còn đúng 1 lượt dùng cuối cùng, thời điểm vừa hết hạn đúng 1 giây.

### Góc 4: Idempotency & Fault Injection (Lũy đẳng & Kháng lỗi)
- **Lũy đẳng**: Gọi hàm 2 lần liên tiếp với cùng dữ liệu (mô phỏng client retry do mạng lag). Kết quả lần 2 phải nhất quán, không trừ tiền hay cộng dồn 2 lần.
- **Kháng lỗi**: Khi một external service bị timeout hoặc lỗi nửa chừng, kiểm tra xem nghiệp vụ có dừng lại an toàn và không lưu rác vào cơ sở dữ liệu.

---

## 4. Nguyên tắc "Black-Box Assertions"

- **CẤM**: `_repo.Received(1).Update(Arg.Any<Entity>())` cho logic nội bộ. Mock chỉ dùng làm Stub cung cấp dữ liệu giả (`_repo.GetByIdAsync(...).Returns(...)`).
- **CHỈ ASSERT**:
  - Giá trị trả về (`result.Value.Should().Be(...)`).
  - Trạng thái cuối của Entity (`order.Status.Should().Be(OrderStatus.Paid)`).
  - Side-effect thực sự ra thế giới bên ngoài (`_emailSender.Received(1).SendAsync(...)` hoặc `_messageBus.Published(...)`).

---

## 5. Cú pháp & Mẫu Code C# 12 / .NET 8 Thực Chiến

### 5.1. Cấu trúc một bài test hoàn chỉnh

Sử dụng bộ ba: **xUnit + FluentAssertions + NSubstitute**.

```csharp
public class OrderServiceTests
{
    private readonly IOrderRepository _orderRepo = Substitute.For<IOrderRepository>();
    private readonly IPaymentGateway _paymentGateway = Substitute.For<IPaymentGateway>();
    private readonly OrderService _sut; // System Under Test

    public OrderServiceTests()
    {
        _sut = new OrderService(_orderRepo, _paymentGateway);
    }

    // Góc 1: Core Invariant
    [Fact]
    public async Task Checkout_WithValidOrder_ShouldDeductAmountAndSetStatusToPaid()
    {
        // Arrange
        var order = new OrderBuilder().WithPendingStatus().WithTotalAmount(100_000).Build();
        _orderRepo.GetByIdAsync(order.Id, Arg.Any<CancellationToken>()).Returns(order);
        _paymentGateway.ChargeAsync(order.TotalAmount, Arg.Any<CancellationToken>())
                       .Returns(PaymentResult.Success());

        // Act
        var result = await _sut.CheckoutAsync(order.Id, CancellationToken.None);

        // Assert - Black-box: Kiểm tra kết quả và state của entity
        result.IsSuccess.Should().BeTrue();
        order.Status.Should().Be(OrderStatus.Paid);
        order.PaidAt.Should().NotBeNull();
    }

    // Góc 2: Tư duy ngược (Inversion Guardrail)
    [Fact]
    public async Task Checkout_WhenOrderAlreadyCancelled_ShouldThrowAndNeverMutateState()
    {
        // Arrange: Cố tình đưa đơn hàng đã hủy vào luồng thanh toán
        var order = new OrderBuilder().WithCancelledStatus().Build();
        _orderRepo.GetByIdAsync(order.Id, Arg.Any<CancellationToken>()).Returns(order);

        // Act
        var act = () => _sut.CheckoutAsync(order.Id, CancellationToken.None);

        // Assert: Bắt buộc từ chối và không bao giờ gọi payment gateway
        await act.Should().ThrowAsync<InvalidOrderStateException>();
        order.Status.Should().Be(OrderStatus.Cancelled); // State không bị vấy bẩn
        await _paymentGateway.DidNotReceiveWithAnyArgs().ChargeAsync(default, default);
    }

    // Góc 3: Đột biến biên (Boundary Mutation)
    [Theory]
    [InlineData(0, false)]      // Đơn giá 0 đồng không hợp lệ
    [InlineData(1, true)]       // 1 đồng là giá trị nhỏ nhất hợp lệ
    [InlineData(500_000, true)] // Ngưỡng thanh toán bình thường
    public async Task Checkout_BoundaryAmounts_ShouldValidateCorrectly(decimal amount, bool expectedSuccess)
    {
        // Arrange
        var order = new OrderBuilder().WithTotalAmount(amount).Build();
        _orderRepo.GetByIdAsync(order.Id, Arg.Any<CancellationToken>()).Returns(order);

        // Act & Assert
        if (!expectedSuccess)
        {
            var act = () => _sut.CheckoutAsync(order.Id, CancellationToken.None);
            await act.Should().ThrowAsync<InvalidAmountException>();
        }
        else
        {
            var result = await _sut.CheckoutAsync(order.Id, CancellationToken.None);
            result.IsSuccess.Should().BeTrue();
        }
    }

    // Góc 4: Tính lũy đẳng (Idempotency)
    [Fact]
    public async Task Checkout_WhenCalledTwiceConcurrently_ShouldOnlyChargePaymentOnce()
    {
        // Arrange
        var order = new OrderBuilder().WithPendingStatus().Build();
        _orderRepo.GetByIdAsync(order.Id, Arg.Any<CancellationToken>()).Returns(order);
        _paymentGateway.ChargeAsync(Arg.Any<decimal>(), Arg.Any<CancellationToken>())
                       .Returns(PaymentResult.Success());

        // Act: Gọi đồng thời 2 lần để kiểm tra race condition thật.
        var (firstCall, secondCall) = await Task.WhenAll(
            _sut.CheckoutAsync(order.Id, CancellationToken.None),
            _sut.CheckoutAsync(order.Id, CancellationToken.None));

        // Assert: Cả hai request thành công nhưng chỉ được trừ tiền một lần.
        firstCall.IsSuccess.Should().BeTrue();
        secondCall.IsSuccess.Should().BeTrue();
        await _paymentGateway.Received(1).ChargeAsync(Arg.Any<decimal>(), Arg.Any<CancellationToken>());
    }
}
```

---

### 5.2. Mẫu dựng Test Data Builder (Tránh Setup Dài Dòng)

Không tạo đối tượng thủ công lặp đi lặp lại trong từng test. Dùng Builder pattern ngắn gọn:

```csharp
public class OrderBuilder
{
    private Guid _id = Guid.NewGuid();
    private OrderStatus _status = OrderStatus.Draft;
    private decimal _totalAmount = 50_000;

    public OrderBuilder WithPendingStatus() { _status = OrderStatus.Pending; return this; }
    public OrderBuilder WithCancelledStatus() { _status = OrderStatus.Cancelled; return this; }
    public OrderBuilder WithTotalAmount(decimal amount) { _totalAmount = amount; return this; }

    public Order Build()
    {
        return new Order
        {
            Id = _id,
            Status = _status,
            TotalAmount = _totalAmount,
            CreatedAt = DateTime.UtcNow
        };
    }
}
```

---

### 5.3. Test FluentValidation & AutoMapper Đúng Chuẩn

#### Test FluentValidation (Dùng `TestValidate` từ thư viện chính chủ)
```csharp
public class CreateOrderValidatorTests
{
    private readonly CreateOrderValidator _validator = new();

    [Fact]
    public void Validate_WhenAmountIsZeroOrNegative_ShouldHaveValidationError()
    {
        var command = new CreateOrderCommand(TotalAmount: 0);

        var result = _validator.TestValidate(command);

        result.ShouldHaveValidationErrorFor(x => x.TotalAmount)
              .WithErrorMessage("Total amount must be greater than zero.");
    }
}
```

#### Test AutoMapper Configuration (Chỉ 1 test duy nhất cho toàn bộ Profile)
```csharp
public class AutoMapperConfigurationTests
{
    [Fact]
    public void MapperConfiguration_ShouldBeValidAcrossAllProfiles()
    {
        var config = new MapperConfiguration(cfg =>
        {
            cfg.AddMaps(typeof(OrderMappingProfile).Assembly);
        });

        // Bắt lỗi thiếu mapping, mismatch property type ngay khi build
        config.AssertConfigurationIsValid();
    }
}
```

---

## 6. Checklist Tự Nghiệm Thu Trước Khi Chạy Test

- [ ] Bài test có mục tiêu rõ ràng (`Target Invariant`) thay vì test hình thức?
- [ ] Số lượng test có được tinh gọn trong khoảng 3 - 5 bài test chất lượng cao không?
- [ ] Đã có test theo **Tư duy ngược (Inversion)** để chặn đứng hành vi bất hợp pháp chưa?
- [ ] Đã kiểm tra điểm gãy biên (`Boundary Mutation`) cho các phép so sánh số lượng/thời gian chưa?
- [ ] Không assert mock vụn vặt (`Received` trên repository nội bộ)?
- [ ] Tên test thể hiện rõ hành vi: `Method_Condition_ExpectedResult`?

## Done when:
- Các bài test focused được viết xong, phản ánh đúng bất biến nghiệp vụ và pass 100%.

## Next step:
- Chạy verify focused qua lệnh `dotnet test` và tiến hành self-review chất lượng mã nguồn.
