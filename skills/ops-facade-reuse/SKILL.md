---
name: ops-facade-reuse
description: "Discover and reuse existing facades and shared infrastructure before creating new implementations."
---

# Facade / Dynamic Infrastructure Reuse Pattern

Skill này dùng để bắt buộc agent tìm và dùng lại các hạ tầng động đã thiết kế sẵn trước khi tạo code mới.

Trước khi áp dụng, tìm lớp facade/shared infrastructure và một consumer gần nhất trong repository hiện tại để xác nhận naming, lifetime và composition root.

---

## 1. Nguyên Tắc Bắt Buộc

- Không tự tạo service/helper/base class mới nếu `Infrastructure/Facades` đã có abstraction hoặc extension tương ứng.
- Không gọi thẳng thư viện/framework bên dưới nếu facade đã wrap sẵn. Ví dụ không gọi Redis/ES/S3/Hangfire/DbContext trực tiếp khi đã có facade/service/extension.
- Trước khi implement, tìm theo keyword kỹ thuật trong `Infrastructure/Facades`: `Repository`, `Mapping`, `RedisStreams`, `ElasticSearch`, `Cache`, `FileStorage`, `BackgroundJobs`, `Validations`, `Common/Extensions`.
- Đọc 1-2 file mẫu đang dùng facade trong module gần nhất trước khi viết code.
- **Kiểm tra thân hàm trước khi gọi (Verify Before Reuse):** Không tái sử dụng mù quáng theo tên hàm/interface; phải đọc implementation thực tế của hàm/facade để soi side-effect, transaction/UoW boundary, tracking, concurrency, nullability và giả định ngầm.
- **Bắt buộc công bố rủi ro code cũ (Latent Defect Disclosure):** Nếu phát hiện hàm/facade có sẵn đang chứa bug logic hoặc rủi ro tiềm ẩn (không đạt chuẩn an toàn cho luồng mới hoặc có thể gây lỗi cho caller cũ), tuyệt đối không lẳng lặng dùng bừa hoặc tự ý refactor lan ngoài scope; phải ghi nhận rõ trong report cuối task/phase (và thông báo trực tiếp trong chat) gồm: vị trí hàm, vấn đề tiềm ẩn, cách đã tránh/giảm thiểu và khuyến nghị xử lý.
- Nếu không chắc facade nào là source of truth, dừng ở plan hoặc hỏi user; không tạo implementation song song.

---

## 2. Discovery Checklist

Khi task chạm hạ tầng, chạy discovery theo thứ tự:

1. Tìm facade folder: `Infrastructure/Facades/<Concern>` hoặc shared infrastructure tương đương.
2. Tìm interface/base/abstract: `I*Service`, `*Base`, `*Wrapper`, `*Mapper`, `*Worker`, `*Storage`, `Startup`.
3. Tìm extension method: `ApplyFilter`, `ApplySort`, `ApplySearch`, `ToPagedListAsync`, validator/file/query/cache extensions.
4. Tìm module đang dùng pattern đó để copy cách gọi, không copy nguyên logic nghiệp vụ.
5. Đọc implementation của hàm/extension sắp tái sử dụng để kiểm tra side-effect, edge case, error handling và transaction scope; nếu phát hiện lỗi/rủi ro tiềm ẩn, ghi chú ngay để báo cáo khi bàn giao.
6. Ghi trong plan/report: facade nào được reuse, file mẫu nào đã đọc, phần nào phải tạo mới và lý do, kèm danh sách vấn đề tiềm ẩn (nếu có) trong code tái sử dụng.

---

## 3. Project Binding

Khi repository đã cung cấp các abstraction tương đương, ưu tiên các điểm reuse sau thay vì thêm implementation song song:

| Concern | Reuse point | Cách dùng đúng |
| --- | --- | --- |
| Database access | `IRepositoryWrapper`, `IRepositoryBase<T>`, `RepositoryWrapper.Repository<T>()` | Service lấy repository qua wrapper, không inject `DbContext` trực tiếp. |
| Query/filter/page | `QueryContainer`, `ApplyFilter`, `ApplySort`, `ApplySearch`, `ToPagedListAsync` | Dùng extension chain có sẵn, không tự viết filter/search/paging. |
| Mapping | `Infrastructure.Facades.Mapping.MappingProfile`, AutoMapper `ProjectTo` | Mapping profile/DTO theo convention, list/search dùng projection trước paging. |
| Redis Streams | `IRedisStreamService`, `RedisStreamService`, `StreamWorker`, message models | Publish/consume qua service/worker base, không tự thao tác Redis stream raw. |
| ElasticSearch | `IIndexSettingsMapper`, `IndexSettingsMapper<T>` | Tạo mapper kế thừa abstract mapper, không tự setup mapping rải rác. |
| Cache | `CacheKeys`, `CacheSettings`, infra-cache startup | Dùng key helper/settings hiện có, không hard-code key format mới. |
| File storage | `S3AWSFileStorageService`, `FileStorage`, `S3FilePath`, `S3AwsExtensions` | Upload/delete qua storage service/extensions, cleanup khi DB transaction fail. |
| Excel Processing | `ExcelExtension`, `MiniExcel`, `BuildEmptyFilter<T>()` | Đọc stream, lọc dòng trống biên dịch động, tra cứu set-based, không load toàn bộ RAM. |
| Background jobs | `AddBackgroundJobs`, `UseBackgroundJobs`, Hangfire settings | Đăng ký qua startup/settings có sẵn, không tự cấu hình Hangfire mới. |
| Validation | `ValidatorExtension`, `ValidatorMessageExtention` | Dùng extension/message convention, không duplicate validation helper. |
| Message/response/error | `Messages<T>`, `SuccessResultWrapper<T>`, `ErrorResultWrapper`, typed exceptions | Dùng provider/wrapper/exception chuẩn, không hard-code message hoặc tự tạo response shape. |

---

## 4. Repository / Query Dynamic Pattern

Pattern đúng theo facade:

```csharp
return await repositoryWrapper.Repository<TEntity>()
    .Find(isAsNoTracking: true)
    .Where(<domain predicate>)
    .ProjectTo<TResponse>(mapper.ConfigurationProvider)
    .ApplyFilter(request.Filter)
    .ApplySort($"{nameof(TEntity.CreatedAt)} {OrderTypeAcronym.Desc}", request.SortQuery)
    .ApplySearch(request.SearchKeyword, request.SearchFields, request.Filter?.Keys.ToArray())
    .ToPagedListAsync(request.Current, request.PageSize, cancellationToken: cancellationToken);
```

Rules:

- Dùng `Repository<T>()` thay vì tự tạo repository riêng cho mỗi entity nếu generic wrapper đã đủ.
- Dùng transaction qua `BeginTransactionAsync`/`CommitTransactionAsync`/`RollbackTransactionAsync` của wrapper.
- Không `.ToListAsync()` rồi mới filter/search/sort/map trong memory.
- Nếu cần custom query extension, chỉ thêm vào extension layer phù hợp khi nhiều nơi thật sự cần; không nhét helper cục bộ vào service.

---

## 5. Redis Streams Dynamic Pattern

Nếu task chạm publish/consume/sync qua Redis Stream:

- Dùng `IRedisStreamService.XAddAsync<T>()`, `ReadGroupAsync<T>()`, `XAckAsync<T>()`, `MoveToDlqAsync<T>()`, `AutoClaimAsync<T>()`.
- Dùng message model trong `RedisStreams/Models` hoặc tạo model mới theo cùng convention nếu là stream type mới.
- Nếu là worker mới, kế thừa/copy structure từ `StreamWorker` hoặc worker cụ thể gần nhất; giữ cancellation, batch size, retry/DLQ, ack semantics.
- Không tự serialize payload, tự đặt key/group/DLQ format, hoặc thao tác `IDatabase.Stream*` trực tiếp trong business service nếu `IRedisStreamService` đã cover.

---

## 6. ElasticSearch Dynamic Pattern

Nếu task chạm ES/index mapping:

- Kiểm tra `IIndexSettingsMapper` và `IndexSettingsMapper<T>` trước.
- Tạo mapper mới bằng cách kế thừa `IndexSettingsMapper<T>` và implement `Configure(TypeMappingDescriptor<T>)`.
- Không cấu hình `ConnectionSettings.DefaultMappingFor<T>` hoặc `PutMapping` rải rác trong service/module nếu mapper abstraction đã có.
- Mapping/index sync phải đi qua service/job/facade hiện có nếu repo đã định nghĩa boundary.

---

## 7. File Storage / Cache / Background Job / Excel Pattern

- File storage: dùng storage service/extension/path helper hiện có; nếu DB write fail sau upload, cleanup file giống pattern service hiện có.
- Cache: dùng `CacheKeys`/settings convention; không hard-code key string mới nếu có helper generic.
- Background jobs: dùng `AddBackgroundJobs`/`UseBackgroundJobs` và settings binding; job class nên mỏng, gọi service nghiệp vụ.
- Xử lý Excel hiệu năng cao:
  - Dùng `ExcelExtension` (MiniExcel) đọc stream: `stream.Query<T>(sheetName: "...", startCell: "A2")`.
  - Dùng `BuildEmptyFilter<T>()` biên dịch Expression Tree để loại bỏ dòng trống có format, tránh nạp dữ liệu rác.
  - Tuyệt đối không query DB từng dòng; gom toàn bộ mã/phone/email chạy 1 query set-based duy nhất.
  - Dùng `Dictionary<string, TEntity>(StringComparer.Ordinal)` tra cứu O(1) và cập nhật lookup trong bộ nhớ.
  - Khi trả danh sách lỗi: echo nguyên vẹn chuỗi người dùng đã nhập (không Trim/chuẩn hóa) để FE tô đỏ chính xác.

---

## 8. Khi Được Tạo Mới

Chỉ tạo class/facade mới khi:

- Facade hiện có không cover concern sau khi đã đọc interface/base gần nhất.
- Có requirement mới cần extension point rõ ràng.
- Đã ghi lý do trong plan/report.
- Tên/folder/lifetime/DI/Startup bám convention facade hiện có.

Nếu tạo mới, ưu tiên mở rộng layer facade/shared infrastructure thay vì tạo helper lẻ trong module nghiệp vụ.

---

## 9. Review Checklist

- [ ] Đã tìm `Infrastructure/Facades` theo concern liên quan.
- [ ] Đã đọc interface/base/abstract/extension tương ứng.
- [ ] Đã đọc ít nhất 1 service/worker/module mẫu đang dùng facade.
- [ ] Đã đọc implementation của hàm/facade tái sử dụng (kiểm tra side-effect, transaction, edge case) thay vì gọi theo tên hàm.
- [ ] Code mới gọi lại/kế thừa facade thay vì tự wrap framework.
- [ ] Không inject `DbContext`, Redis `IDatabase`, ES client, S3 client, Hangfire config trực tiếp nếu đã có facade phù hợp.
- [ ] Query/filter/search/page dùng extension chain có sẵn.
- [ ] Mapping dùng AutoMapper/ProjectTo convention nếu repo đang dùng.
- [ ] Plan/report ghi rõ facade reused, lý do tạo mới (nếu có) và các bug/rủi ro tiềm ẩn phát hiện trong hàm cũ tái sử dụng (hoặc xác nhận không có).

---

## 10. Things To Avoid

| Tránh | Vì sao |
| --- | --- |
| Tự viết Redis stream service mới | Phá key/group/DLQ/retry convention |
| Tự cấu hình ES mapping trong service | Mapping phân tán, khó update index |
| Inject `DbContext` trực tiếp vào service nghiệp vụ | Bỏ qua Unit of Work/repository convention |
| Tự viết filter/search/paging | Dễ sai behavior query và không đồng nhất API |
| Tự tạo S3 helper riêng | Dễ thiếu cleanup, path convention, settings |
| Tự đăng ký Hangfire/worker mới ngoài startup pattern | Dễ lệch config, dashboard, storage |
| Query DB từng dòng khi import Excel | Gây ra bão N+1 roundtrip làm sập database |
| Cắt gọt chuỗi lỗi người dùng nhập | FE không thể tô đỏ đúng ô Excel bị lỗi |

---

## Done when:
- Các thao tác hạ tầng động (Repository, Redis, ES, S3, Hangfire, Excel) đều ưu tiên tái sử dụng facade có sẵn.
- Import Excel stream qua MiniExcel, có filter dòng trống và tra cứu set-based an toàn.

## Next step:
- Kiểm tra tính tương thích của facade trong module thực tế bằng bài test tích hợp.

