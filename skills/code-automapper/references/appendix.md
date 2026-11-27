# Phụ lục Code AutoMapper (pattern & ví dụ mở rộng)

> Phụ lục tách ra từ `skills/code-automapper/SKILL.md` để phần bắt buộc nằm gọn trong giới hạn 24.000 byte mà Antigravity nạp. Nội dung giữ nguyên, không rút gọn.

## 6. Vị trí file

Không assume luôn có folder `Responses/`.

Điền theo project hiện tại:

<ModuleOrFeatureRoot>/
├── <ResponsesOrDtosFolder>/
├── <MappingsFolderOrCoLocatedFile>
└── ...

Rule chung:

- Đặt response/DTO theo folder convention hiện có của module.
- Nếu project co-locate mapping cùng response, đặt mapping cùng file.
- Nếu project dùng folder mapping/profile riêng, đặt đúng folder đó.
- Nếu project dùng vertical slice, response và mapping có thể nằm cùng feature folder.
- Không tạo folder mới nếu folder tương đương đã tồn tại.
- Không gom nhiều response lớn vào một file nếu project dùng one-class-per-file.
- Không tách mapping ra file riêng nếu project quy định co-location.

---

## 8. Base Response và Reference Response

Nếu project dùng pattern Base Response / Reference Response, áp dụng rule sau.

### Base Response

`<Entity>BaseResponse` chứa toàn bộ hoặc tập property cơ bản của **chính entity đó**, không bao gồm navigation property hoặc reference đến entity khác.

public class <EntityBaseResponse>
{
public Guid Id { get; set; }
public string? Name { get; set; }

    // Các property primitive/value của chính entity

}

### Full / Detail Response

`<Entity>Response` hoặc `<Entity>DetailResponse` kế thừa base response và thêm reference response nếu cần.

public class <EntityResponse> : <EntityBaseResponse>
{
public <OwnerReferenceResponse>? Owner { get; set; }
public ICollection<<ChildReferenceResponse>>? Children { get; set; }
}

### Reference Response

Khi cần reference đến entity khác:

- Ưu tiên dùng response/reference response của module sở hữu entity đó.
- Không tự tạo DTO mới cho entity của module khác nếu đã có DTO phù hợp.
- Nếu response hiện có quá nặng, dùng base/reference response nhẹ hơn nếu project có.
- Không tạo circular reference.

Ví dụ placeholder:

public class <EntityResponse> : <EntityBaseResponse>
{
public <OtherEntityBaseResponse>? OtherEntity { get; set; }
}

---

## 9. Mapping Pattern Options

Chọn pattern mapping theo project hiện tại.

### Option A — Mapping framework profile

Dùng nếu project đang có AutoMapper/Mapster/profile-style mapping.

public class <ResponseName>Mapping : <MappingProfileBase>
{
public <ResponseName>Mapping()
{
CreateMap<<SourceEntity>, <ResponseName>>();
}
}

Rule:

- Mapping class name phải theo convention project.
- Mapping đặt cùng file hay folder riêng theo convention project.
- Nếu có derived response, cấu hình include/derived mapping theo framework hiện có.
- Nếu mapping có computed field, viết rõ rule `.ForMember` hoặc equivalent.
- Không dùng mapping framework mới nếu project chưa dùng.

### Option B — Manual mapping method

Dùng nếu project mapping bằng method/factory.

public static <ResponseName> To<ResponseName>(this <SourceEntity> source)
{
return new <ResponseName>
{
Id = source.Id,
Name = source.Name,
};
}

Rule:

- Extension/factory đặt theo convention project.
- Null handling phải rõ.
- Không duplicate mapping logic nếu đã có mapper reusable.

### Option C — Projection expression

Dùng nếu project ưu tiên query projection.

public static Expression<Func<<SourceEntity>, <ResponseName>>> Projection =>
source => new <ResponseName>
{
Id = source.Id,
Name = source.Name,
};

Rule:

- Chỉ dùng expression/projection nếu stack hỗ trợ translate sang query.
- Tránh gọi method không translate được trong database query.
- Derived field phức tạp nên cân nhắc compute sau query nếu không translate được.

### Option D — Framework-native serializer/schema

Dùng nếu project dùng serializer/schema response trực tiếp.

Rule:

- Giữ schema theo framework hiện có.
- Không thêm mapper layer mới nếu project không dùng.

---

## 10. Mapping computed / derived fields

Derived field phải ghi rõ rule.

Ví dụ generic với mapping framework:

CreateMap<<SourceEntity>, <ResponseName>>()
.ForMember(
x => x.<DerivedProperty>,
opt => opt.MapFrom(src => <derive-from-source>));

Ví dụ generic với manual mapping:

private static <StatusType> ResolveStatus(<SourceEntity> source)
{
if (<conditionA>)
{
return <StatusType>.A;
}

    if (<conditionB>)
    {
        return <StatusType>.B;
    }

    return <StatusType>.C;

}

Rule:

- Derived field không được persist nếu requirement nói chỉ derive ở response.
- Thứ tự ưu tiên mapping status phải đúng business rule.
- Nếu derived field dùng current time, timezone, current user, hoặc runtime parameter, phải ghi rõ source.
- Không để client tự suy diễn status nếu backend đã có rule thống nhất.

---

## 11. Mapping collection / many-to-many / join entity

Nếu source có join entity hoặc collection reference, map theo relationship thật.

Pattern placeholder:

CreateMap<<ParentEntity>, <ParentResponse>>()
.ForMember(
x => x.<Children>,
opt => opt.MapFrom(src => src.<JoinEntities>.Select(join => join.<ChildEntity>)));

Manual mapping placeholder:

Children = source.JoinEntities?
.Select(join => join.ChildEntity.ToChildResponse())
.ToList();

Rule:

- Không expose join entity nếu client cần child entity.
- Nếu join entity có business data riêng, tạo response riêng cho join relationship.
- Không load collection lớn nếu requirement không cần.
- Với query lớn, tránh N+1; dùng projection/include theo convention project.

---

## 12. Runtime parameters trong mapping

Dùng runtime parameter khi response cần giá trị ngoài entity, ví dụ:

- Current user id.
- Default value từ config.
- Permission/capability flag.
- Current time.
- External computed value.

Pattern placeholder với projection/mapping framework:

var runtimeParameter = <value>;

query.ProjectTo<<ResponseName>>(
mapper.ConfigurationProvider,
new { runtimeParameter });

Trong mapping/profile:

<RuntimeParameterType> runtimeParameter = default;

CreateMap<<SourceEntity>, <ResponseName>>()
.ForMember(
x => x.<Property>,
opt => opt.MapFrom(src => runtimeParameter));

Rule:

- Tên property trong anonymous/runtime parameter object phải khớp với tên biến mapping nếu framework yêu cầu.
- Không dùng runtime parameter ẩn nếu có thể lấy từ source model.
- Không gọi service/external API trực tiếp trong mapping profile.
- Nếu runtime value không translate được trong query provider, compute sau khi materialize theo convention project.
- Runtime parameter phải được document trong mapping nếu không rõ.

---

## 13. Mapping Request/Input sang Entity

Nếu project dùng mapping cho request/input → entity:

CreateMap<<CreateRequest>, <Entity>>();
CreateMap<<UpdateRequest>, <Entity>>();

Hoặc manual:

public static void ApplyTo(this <UpdateRequest> request, <Entity> entity)
{
entity.Name = request.Name;
}

Rule:

- Không map client-provided field nhạy cảm như `Id`, `CreatedAt`, `CreatedBy`, `OwnerId`, `TenantId`, status hệ thống nếu field đó phải do server quyết định.
- Với update, không overwrite field ngoài request contract.
- Với partial update, phân biệt rõ absent value và null value nếu project hỗ trợ PATCH.
- Business rule không nên đặt trong mapper.
- Mapper chỉ chuyển dữ liệu; service/use case quyết định logic nghiệp vụ.

---

## 15. Full Generic Example — Mapping framework

Chỉ dùng nếu project hiện tại dùng mapping framework/profile-style mapping.

// <ModuleOrFeatureRoot>/<ResponsesOrDtosFolder>/<EntityBaseResponse>.cs

public class <EntityBaseResponse>
{
public Guid Id { get; set; }
public string? Name { get; set; }
public DateTimeOffset CreatedAt { get; set; }
}

public class <EntityBaseResponse>Mapping : <MappingProfileBase>
{
public <EntityBaseResponse>Mapping()
{
CreateMap<<Entity>, <EntityBaseResponse>>()
.IncludeAllDerived();
}
}

// <ModuleOrFeatureRoot>/<ResponsesOrDtosFolder>/<EntityResponse>.cs

public class <EntityResponse> : <EntityBaseResponse>
{
public <OtherEntityBaseResponse>? OtherEntity { get; set; }
public ICollection<<ChildEntityBaseResponse>>? Children { get; set; }
}

public class <EntityResponse>Mapping : <MappingProfileBase>
{
public <EntityResponse>Mapping()
{
CreateMap<<Entity>, <EntityResponse>>()
.ForMember(
x => x.OtherEntity,
opt => opt.MapFrom(src => src.OtherEntity))
.ForMember(
x => x.Children,
opt => opt.MapFrom(src => src.JoinEntities.Select(join => join.ChildEntity)));
}
}

---

## 16. Full Generic Example — Manual mapping

Chỉ dùng nếu project hiện tại dùng manual mapping.

public class <EntityResponse>
{
public Guid Id { get; set; }
public string? Name { get; set; }
public <StatusType> Status { get; set; }
}

public static class <Entity>MappingExtensions
{
public static <EntityResponse> ToResponse(this <Entity> source)
{
return new <EntityResponse>
{
Id = source.Id,
Name = source.Name,
Status = ResolveStatus(source),
};
}

    private static <StatusType> ResolveStatus(<Entity> source)
    {
        if (<conditionA>)
        {
            return <StatusType>.A;
        }

        if (<conditionB>)
        {
            return <StatusType>.B;
        }

        return <StatusType>.C;
    }

}

---

## 5. Naming Convention

Không áp một naming convention cố định cho mọi project. Dùng convention hiện có.

Pattern đề xuất nếu project chưa có rule khác:

| Loại                    | Pattern                                                       |
| ----------------------- | ------------------------------------------------------------- |
| Base response           | `<Entity>BaseResponse`                                        |
| Full/detail response    | `<Entity>Response` hoặc `<Entity>DetailResponse`              |
| List item response      | `<Entity>ListItemResponse` hoặc `<Entity>SummaryResponse`     |
| Reference response      | `<Entity>ReferenceResponse` hoặc reuse `<Entity>BaseResponse` |
| Mapping class/profile   | `<ResponseName>Mapping` hoặc `<ResponseName>Profile`          |
| Manual mapper extension | `<Entity>MappingExtensions`                                   |
| Mapper method           | `To<ResponseName>()` hoặc `MapTo<ResponseName>()`             |

Rule:

- Tên response nên mô tả mục đích sử dụng.
- Không đặt tên response quá chung như `DataResponse`, `InfoResponse` nếu không rõ nghĩa.
- Không đặt tên mapping theo công nghệ nếu repo không làm vậy.
- Không đổi tên response hiện có nếu không cần thiết.

---

## 14. Query projection và performance

Nếu mapping dùng trong query/list endpoint:

- Ưu tiên projection trực tiếp sang response nếu stack hỗ trợ.
- Không `.ToList()` toàn bộ entity rồi mới filter/sort/map nếu có thể push xuống database.
- Nếu project có generic `ApplyFilter/ApplySort/ApplySearch/ToPagedListAsync`, không tự code lại các bước này; inspect service mẫu gần nhất để đặt `ProjectTo` đúng vị trí trong chain.
- Với convention kiểu `UserService.SearchAsync`, thứ tự query nên là source/domain predicate trước `ProjectTo`, sau đó filter/sort/search/page trên projected response. Không đảo sang `ApplyFilter` trên entity nếu extension/pattern của project đang kỳ vọng response DTO.
- Không include navigation lớn nếu chỉ cần vài field.
- Không tạo N+1 query trong mapping.
- Không gọi method không thể translate trong database query nếu dùng LINQ provider/ORM.
- Với computed field phức tạp, cân nhắc static expression/projection hoặc compute sau query trên tập nhỏ đã phân trang.

Pattern placeholder cho project có `ProjectTo` + paging/filter extension:

```csharp
var response = await query
    .Where(<domain predicate>)
    .ProjectTo<<ResponseName>>(<mapper-config>)
    .ApplyFilter(request.Filter)
    .ApplySort(<default-sort>, request.SortQuery)
    .ApplySearch(request.SearchKeyword, request.SearchFields, request.Filter?.Keys.ToArray())
    .ToPagedListAsync(request.Current, request.PageSize, cancellationToken: cancellationToken);
```

Nếu project không dùng `ProjectTo`, dùng projection/manual select theo convention:

```csharp
var response = await query
    .Select(source => new <ResponseName>
    {
        Id = source.Id,
        Name = source.Name,
    })
    .ToListAsync(cancellationToken);
```

---
