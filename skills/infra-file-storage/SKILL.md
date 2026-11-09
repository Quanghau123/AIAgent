---
name: infra-file-storage
description: "Guide local and object file storage, uploads, downloads, cleanup, and database consistency."
---

# File Storage Pattern

> Nếu repo có `Infrastructure/Facades/FileStorage` hoặc storage facade tương tự, đọc thêm `skills/ops-facade-reuse/SKILL.md` trước khi implement; ưu tiên storage service/path helper/extension có sẵn và cleanup pattern khi DB/storage lệch trạng thái.

## Project Binding Section

| Placeholder | Project-specific value |
|---|---|
| `<FileStorageService>` | Storage abstraction |
| `<ObjectStorageSettings>` | S3/Blob/MinIO settings |
| `<StorageKeyBuilder>` | Key/path helper nếu có |
| `<MetadataEntity>` | DB entity lưu metadata nếu có |

---

## Nguyên tắc cốt lõi

- File/object storage và DB metadata thường có consistency boundary riêng.
- Không phải mọi file đều nên đi qua app server theo cùng cách.
- Cần tách rõ storage key, public URL, pre-signed URL, và metadata nghiệp vụ.

---

## Chọn chiến lược upload

### Server-side upload

Phù hợp khi:

- file nhỏ/vừa
- cần validate nội dung ngay ở backend
- flow đơn giản

### Direct-to-object-storage / pre-signed upload

Phù hợp khi:

- file lớn
- muốn giảm tải app server
- client có thể upload trực tiếp

### Multipart upload

Phù hợp khi:

- file lớn
- mạng không ổn định
- cần resume/retry từng part

---

## DB Metadata và Storage Consistency

Không có một transaction ACID chung giữa DB và object storage trong hầu hết trường hợp.

Các hướng thường gặp:

- upload file xong rồi mới ghi metadata
- ghi metadata trạng thái pending rồi finalize sau khi upload xong
- async recovery/cleanup cho orphan file hoặc orphan metadata

Rules:

- Nếu upload thành công nhưng DB fail, cần strategy cleanup hoặc recovery.
- Nếu DB tạo trước mà upload fail, phải mark failed/pending hoặc rollback phù hợp.

---

## Storage Key Design

- Key nên deterministic hoặc có naming policy rõ
- Include tenant/module/date/uuid nếu cần
- Không tin raw filename của client làm key chính

---

## URL Strategy

- Public URL: chỉ dùng cho object được phép public
- Pre-signed URL: phù hợp cho private object cần access tạm thời
- Không trả permanent public URL cho dữ liệu lẽ ra private

---

## Validation & Security

- validate mime/type/size theo use case
- sanitize filename nếu có hiển thị
- không tin client-provided content type hoàn toàn
- không log secret/access key

### Xác Thực Nội Dung Tệp Bằng Magic Bytes (File Signatures)

Chỉ kiểm tra đuôi file hoặc MIME type rất dễ bị giả mạo (ví dụ đổi đuôi `.exe` hay `.sh` thành `.png`).
Bắt buộc đọc 12 bytes đầu tiên (`header[12]`) của Stream để kiểm tra chữ ký nhị phân:
- **PNG:** Bắt đầu bằng `89 50 4E 47 0D 0A 1A 0A`
- **JPEG:** Bắt đầu bằng `FF D8 FF`
- **WEBP:** Chứa chuỗi ASCII `RIFF` và `WEBP`
- **MP4:** Chứa chuỗi ASCII `ftyp` tại offset 4

Quy tắc an toàn:
1. **Không buffer toàn bộ file vào RAM:** Chỉ đọc đúng 12 bytes đầu tiên.
2. **Reset Stream Position:** Sau khi kiểm tra xong, nếu Stream hỗ trợ seek, phải reset về đầu (`stream.Position = 0`) để các tác vụ upload tiếp theo đọc được toàn bộ nội dung.
3. **Cảnh báo SVG:** Tuyệt đối không xếp file `.svg` vào nhóm ảnh an toàn thông thường nếu thiếu bộ lọc SVG Sanitizer, vì SVG là XML text và có thể chứa script gây tấn công Stored XSS.

---

## Delete / Move / Cleanup

- Delete nhiều file nên batch/chunk nếu provider hỗ trợ
- Move thường là copy + delete ở object storage; không xem nó là atomic rename
- Với thư mục logic lớn, nên có cleanup worker nếu flow dễ sinh orphan

---

## Streaming & Memory

- Không đọc full file vào memory nếu stream được và file lớn
- Với byte[] hoặc memory stream chỉ phù hợp cho file nhỏ/vừa hoặc khi API bắt buộc

---

## Observability

- Log storage key/bucket/container khi cần trace
- Không log nội dung file hoặc secret
- Đo duration/size với flow upload lớn

---

## Nếu project dùng stack cụ thể

### Nếu dùng S3 / MinIO / object storage tương thích S3

- `pre-signed URL`, multipart upload, batch delete là pattern rất tự nhiên.
- Move thường là copy + delete, không phải atomic rename.

### Nếu dùng Azure Blob / GCS

- Giữ cùng nguyên tắc boundary và consistency.
- Provider API khác nhau, nhưng tư duy key/path/metadata/recovery giống nhau.

### Nếu project có tenant-specific path/prefix

- Nên tách helper attach tenant key/path builder.
- Không để mọi service tự nối chuỗi prefix bằng tay.

---

## Mẫu code

### Mẫu upload stream

```csharp
public async Task<FileUploadResponse> UploadAsync(
    Stream stream,
    string key,
    CancellationToken cancellationToken = default)
{
    await storageService.UploadAsync(stream, key, cancellationToken: cancellationToken);

    return new FileUploadResponse
    {
        Key = key,
        Url = storageService.GetPublicUrl(key),
    };
}
```

### Mẫu save metadata sau upload

```csharp
string key = fileKeyBuilder.Build("products", file.FileName);
FileUploadResponse upload = await fileStorageService.UploadAsync(file.OpenReadStream(), key, cancellationToken);

ProductAttachment attachment = new()
{
    Key = upload.Key,
    Url = upload.Url,
    FileName = file.FileName,
    Size = file.Length,
};

await repositoryWrapper.Repository<ProductAttachment>().AddAsync(attachment, cancellationToken);
```

### Mẫu cleanup khi flow fail

```csharp
try
{
    // upload + save metadata
}
catch
{
    await fileStorageService.DeleteAsync(key, cancellationToken);
    throw;
}
```

---

## Things to Avoid

| Rule | Why |
| --- | --- |
| Dùng filename client làm key chính | Dễ collision và bẩn path |
| Coi move trong object storage là atomic | Thực tế thường là copy + delete |
| Đọc file lớn full vào memory không cần thiết | Tốn RAM |
| Trả public URL cho object private | Lộ dữ liệu |
| Không có strategy xử lý orphan file/metadata | Khó dọn và sai trạng thái |

## Done when:
- Các thao tác upload, download và xóa file sử dụng Storage Key an toàn, hỗ trợ stream và có cơ chế xử lý file mồ côi.

## Next step:
- Kiểm tra tính hợp lệ của pre-signed URL hoặc tích hợp vào API endpoint upload file của controller.
