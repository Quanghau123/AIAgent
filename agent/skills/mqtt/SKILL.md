name: mqtt
description: Pattern tích hợp MQTT trong backend .NET: managed client, hosted service, subscribe/publish, topic routing, QoS, retain, reconnect, scope per message, và khi nào MQTT phù hợp hơn queue/API polling. Load khi thêm MQTT wrapper, hosted subscriber, publisher, hoặc topic utility.

# MQTT Pattern

## Project Binding Section

| Placeholder | Project-specific value |
|---|---|
| `<MqttWrapper>` | MQTT abstraction |
| `<MqttHostedService>` | Hosted subscriber service |
| `<MqttSettings>` | Options/settings |
| `<TopicUtility>` | Topic helper/router |
| `<MessageHandler>` | Application handler / mediator |

---

## Nguyên tắc cốt lõi

- MQTT phù hợp cho pub/sub nhẹ, device telemetry, state topic, near-real-time integration.
- Không phải mọi async integration đều nên dùng MQTT; queue/message broker bền vững hơn có thể phù hợp hơn cho business command quan trọng.

---

## Khi nào MQTT phù hợp

- thiết bị publish trạng thái/telemetry
- lightweight pub/sub
- topic-based fanout
- retained state cho subscriber mới

## Khi nào cân nhắc giải pháp khác

- cần durability mạnh kiểu queue/job processing
- cần exactly-once business processing end-to-end
- payload lớn hoặc workflow orchestration phức tạp

---

## Client Boundary

- Tách `wrapper`/adapter cho connect, subscribe, publish
- Hosted service chịu trách nhiệm wiring event loop
- Business handler nên nằm ở service/mediator/use-case riêng

---

## Scope per Message

Khi nhận message:

- tạo scope riêng cho mỗi message nếu handler cần scoped dependencies
- parse payload và route theo topic
- không giữ scoped service sống xuyên suốt client lifetime

---

## Topic Design

- Topic phải theo convention rõ
- Có helper để build/parse topic nếu topic có params
- Không hard-code topic string rải rác khắp codebase

---

## QoS / Retain / Expiry

Không có một cấu hình đúng cho mọi topic.

- QoS cao hơn phù hợp khi cần đảm bảo delivery hơn
- retain phù hợp cho current state topic
- retain không phù hợp cho mọi event-like message
- expiry interval phù hợp cho state tạm thời hoặc signal ngắn hạn

Rules:

- Đừng bật retain mặc định cho mọi publish nếu semantics là event nhất thời.
- Exactly-once QoS ở MQTT không đồng nghĩa business processing exactly-once end-to-end.

---

## Reconnect & Resubscribe

- Client nên có reconnect strategy
- Sau reconnect, resubscribe cần rõ ràng nếu broker/client flow yêu cầu
- Log connect/disconnect/failure quan trọng

---

## Error Handling

- Parse/validation error: log và drop/quarantine theo use case
- Handler exception: log có context topic/message id nếu có
- Không để một message hỏng làm sập cả subscriber loop nếu framework cho phép cô lập

---

## Security

- Credentials/cert/key lấy từ config/secret store
- Không log credential
- Topic access nên theo role/prefix/security model nếu system yêu cầu

---

## Nếu project dùng stack cụ thể

### Nếu dùng MQTTnet Managed Client

- Phù hợp cho reconnect tự động, subscribe lại, và publish queue nhẹ.
- Hosted service + wrapper là pattern dễ maintain.

### Nếu project chỉ publish, không subscribe

- Có thể chỉ cần publisher abstraction, không cần hosted subscriber service đầy đủ.

### Nếu project có topic regex/route utility

- Nên giữ utility riêng để parse/build topic.
- Không để callback business tự regex topic string rải rác.

---

## Mẫu code

### Mẫu registration

```csharp
services.AddOptions<MqttSettings>()
    .BindConfiguration(nameof(MqttSettings))
    .ValidateDataAnnotationsRecursively()
    .ValidateOnStart();

services.AddSingleton<IMqttWrapper, MqttWrapper>();
services.AddHostedService<MqttHostedService>();
```

### Mẫu hosted subscriber tạo scope per message

```csharp
public sealed class DeviceMessageHostedService(
    IMqttWrapper mqttWrapper,
    IServiceScopeFactory scopeFactory) : IHostedService
{
    public async Task StartAsync(CancellationToken cancellationToken)
    {
        mqttWrapper.ReceivedMessages(async eventArgs =>
        {
            using IServiceScope scope = scopeFactory.CreateScope();
            IMediator mediator = scope.ServiceProvider.GetRequiredService<IMediator>();

            DeviceTelemetry payload = eventArgs.GetPayload<DeviceTelemetry>()!;
            await mediator.Send(new DeviceTelemetryRequest(payload), cancellationToken);
        });

        await mqttWrapper.ConnectAsync();
    }

    public Task StopAsync(CancellationToken cancellationToken)
        => mqttWrapper.DisconnectAsync();
}
```

### Mẫu publish

```csharp
await mqttWrapper.PublishAsync(
    topic: topicUtility.DeviceStatus(deviceId),
    payload: JsonSerializer.Serialize(message),
    expiryInterval: 60,
    retain: false);
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Nhét business logic vào event callback của client | Khó test và khó maintain |
| Giữ scoped dependency xuyên suốt MQTT client lifetime | Sai lifetime |
| Hard-code topic string khắp nơi | Dễ lệch convention |
| Dùng retain cho mọi message | Sai semantics |
| Coi QoS là đủ để giải quyết duplicate business side effect | Không đúng ở tầng nghiệp vụ |
