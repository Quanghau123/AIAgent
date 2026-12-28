# Phụ lục AIAgent Test Crafting (Code Mẫu Thực Chiến Đối Lập — Bad vs Good Pattern)

> Phụ lục tách ra từ `skills/aiagent-test-crafting/SKILL.md` để phần bắt buộc nằm gọn trong giới hạn 21.000–24.000 byte mà Antigravity nạp. Nội dung giữ nguyên đầy đủ 4 góc nhìn kiểm thử hộp đen, không rút gọn.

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
