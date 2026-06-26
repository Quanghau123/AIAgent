name: automapper
description: >
Pattern tạo AutoMapper/mapping giữa entity/domain model và DTO/Response cho project hiện tại, gồm `ProjectTo` theo convention khi query/list/search.
Load khi tạo/sửa response DTO, mapping profile, projection, mapper extension, hoặc khi task có các cụm như
"map entity sang response", "tạo map", "thêm mapping", "tạo DTO", "tạo response", "map X sang Y",
"ProjectTo", "ApplyFilter", "ApplySort", "ApplySearch", "ToPagedListAsync", "filter/search không ra dữ liệu".

# Mapping / DTO / Response Pattern

> Nếu repo có `Infrastructure/Facades/Mapping`, `Common/Extensions` hoặc query/mapping facade tương tự, đọc thêm `agent/skills/facade-reuse/SKILL.md` trước khi implement để dùng đúng `MappingProfile`, `ProjectTo`, `ApplyFilter/ApplySort/ApplySearch/ToPagedListAsync` convention.

## 0. Mục tiêu

File này hướng dẫn cách tạo DTO/Response và mapping thống nhất trong project.

Nguyên tắc chính:

- Mapping phải theo convention hiện có của project.
- Response/DTO phải bám đúng contract cần trả ra ngoài.
- Không trả entity/domain model thô ra API nếu project dùng DTO/Response.
- Không tạo mapping framework mới nếu project đã có pattern mapping.
- Không hard-code tên entity/domain cụ thể từ dự án khác.

> Các tên như `<Entity>`, `<Response>`, `<BaseResponse>`, `<ReferenceResponse>`, `<MappingProfile>`, `<Mapper>` là placeholder. Khi implement phải thay bằng tên thật của module/feature trong repo hiện tại.

---

## 1. Portability Rules

File này dùng được cho nhiều dự án, nhưng vẫn giữ khuôn thiết kế mapping nhất quán.

- Không hard-code tên domain cụ thể như `Device`, `Voucher`, `Customer`, `Brand`, `FuelTransferInfo`.
- Không assume project nào cũng dùng AutoMapper.
- Không assume project nào cũng dùng `Profile`, `CreateMap`, `ProjectTo`, hoặc `.ForMember(...)`.
- Không assume response folder luôn là `Responses/`.
- Không assume profile luôn đặt cùng file với response nếu project hiện tại có convention khác.
- Không assume mỗi entity luôn phải có `<Entity>BaseResponse` nếu project không dùng pattern đó.
- Không flatten reference entity nếu project quy định dùng nested reference response.
- Không tự tạo DTO/reference response mới cho module khác nếu module đó đã có response phù hợp.
- Nếu project hiện tại có mapping framework, mapping extension, factory method, projection, hoặc manual mapper riêng thì dùng đúng pattern đó.
- Nếu không chắc, inspect response/mapping tương tự trong module gần nhất trước khi tạo mới.
- Phần duy nhất được ghi tên hard-code của từng project là `Project Binding Section`.

---

## 2. Nguyên tắc cốt lõi

- Response/DTO chỉ chứa dữ liệu cần trả cho caller/client.
- Mapping phải rõ source of truth của từng field.
- Derived/computed field phải có rule mapping rõ ràng.
- Reference entity nên dùng response/DTO do module sở hữu entity đó cung cấp nếu project có rule ownership.
- Không đưa navigation/reference lớn vào response nếu requirement không cần.
- Không tạo circular response graph.
- Không map field nhạy cảm như password, token, secret, internal note, private metadata nếu không có requirement rõ.
- Với list/query lớn, ưu tiên projection ở query/database layer nếu stack hỗ trợ.
- Với write request/input, không dùng cùng DTO với response nếu project tách input/output model.


---

## AutoMapper ProjectTo Convention

Nếu repo hiện tại dùng AutoMapper và đã có convention `ProjectTo<TResponse>` cho list/search/query:

- Bắt buộc dùng `ProjectTo<TResponse>` hoặc projection tương đương ngay trên `IQueryable` trước khi materialize dữ liệu.
- Không `.ToList()`/load entity đầy đủ rồi mới `_mapper.Map<List<TResponse>>` cho list/search nếu có thể project ở database layer.
- Mapping profile phải đủ cho response DTO được dùng bởi `ProjectTo` và phải compile được với expression projection.
- Derived/computed field trong `ProjectTo` chỉ dùng logic có thể translate an toàn; nếu không translate được, tách rõ phần query projection và phần post-processing nhỏ có lý do.
- Không gọi service, repository, external API, `DateTime.Now` tùy tiện, hoặc logic side-effect trong mapping profile.
- Với detail/get-by-id, vẫn ưu tiên projection DTO nếu convention repo đang làm vậy; chỉ load entity khi cần domain behavior/tracking rõ ràng.
- Nếu project có query extension generic như `ApplyFilter`, `ApplySort`, `ApplySearch`, `ToPagedListAsync`, phải kiểm tra convention thứ tự chain hiện có. Với pattern kiểu be-booking/UserService, chain chuẩn là `Find(...)` → optional `IgnoreHardRule()`/`Where(...)`/`Include(...)` → `ProjectTo<TResponse>(mapper.ConfigurationProvider)` → `ApplyFilter(...)` → `ApplySort(...)` → `ApplySearch(...)` → `ToPagedListAsync(...)`.
- Không tự viết filter/sort/search riêng sau khi đã materialize dữ liệu nếu project đã có generic query extensions. Sai thứ tự mapping/filter có thể làm filter/search không ra dữ liệu hoặc chạy lệch expression.
- Với detail cần field bổ sung không phù hợp trong projection, project DTO trước bằng `ProjectTo`, materialize một response, sau đó post-process tối thiểu trên response; không nhồi service call vào mapping profile.

Nếu repo không dùng AutoMapper, áp dụng cùng nguyên tắc ở mapping/projection framework hiện có: map ở query layer khi có thể, không load dư entity rồi map thủ công.

### ProjectTo chain mẫu từ be-booking/UserService

Khi project giống `D:\optimized\sb\be-booking` và service đang dùng `IMapper mapper`, `repositoryWrapper.Repository<TEntity>().Find()`, `AutoMapper.QueryableExtensions`, `Infrastructure.Facades.Persistence.Extensions`, hãy ưu tiên mẫu này:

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

Detail/get-by-id theo cùng convention:

```csharp
TResponse response = await repositoryWrapper.Repository<TEntity>()
    .Find(x => x.Id == id)
    .Include(x => x.<Navigation>)
    .ProjectTo<TResponse>(mapper.ConfigurationProvider)
    .FirstOrDefaultAsync(cancellationToken)
    ?? throw new BadRequestException(Messages<TEntity>.NotFound());

response.<ExtraField> = await <service>.Get...(...).ToListAsync(cancellationToken);
return response;
```

Rules rút ra từ mẫu:

- `ProjectTo` dùng `mapper.ConfigurationProvider`, không dùng `_mapper.Map` cho list/search.
- `ApplyFilter/ApplySort/ApplySearch` chạy trên response projection, nên field filter/search phải tồn tại hoặc map được trong `TResponse`.
- Default sort dùng field entity/source ổn định theo convention, ví dụ `CreatedAt desc`, và phải kiểm tra tên field có được query extension hiểu đúng.
- `Include` chỉ thêm khi projection/detail cần navigation; không include navigation lớn nếu `ProjectTo` đã map được bằng expression.
- Post-processing chỉ dành cho phần không thể translate hoặc cần service khác, và phải chạy sau khi đã lấy đúng một response/tập nhỏ.

---

## Serializer / Contract Awareness

Serializer không nên là lớp “cứu hộ” cho DTO thiết kế kém.

Rules:

- Không dựa vào serializer reference-loop handling để biện minh cho response graph vòng tròn.
- Không reuse internal DTO làm public API contract nếu semantics khác nhau.
- Enum/date/timezone/nullability nên theo contract của project, không để mapper vô tình làm mơ hồ output.
- Nếu project có rule rõ về `JsonIgnore`, naming policy, enum string/number, phải tôn trọng contract đó khi thiết kế response.

---

## 3. Khi nào cần tạo Response / DTO mới

Tạo response/DTO mới khi:

- API/use case cần trả shape dữ liệu mới.
- Existing response không đủ field theo requirement.
- Existing response có quá nhiều field hoặc reference không phù hợp.
- Cần response riêng cho list/detail/summary/reference.
- Cần derived field hoặc computed field mới.
- Cần tách response cho actor khác nhau, ví dụ admin vs current user.

Không tạo response/DTO mới khi:

- Existing response đã đáp ứng đúng contract.
- Chỉ cần reuse reference response của module khác.
- Requirement không thay đổi output contract.
- Có thể dùng projection/anonymous/internal object theo convention hiện có và không lộ ra public API.

---

## 4. Xác định source và target mapping

Trước khi tạo mapping, xác định rõ:

| Concern              | Giá trị                                                               |
| -------------------- | --------------------------------------------------------------------- |
| Source model/entity  | `<Entity / DomainModel / View / QueryResult>`                         |
| Target DTO/Response  | `<Response / DTO / ViewModel / Resource>`                             |
| Mapping direction    | `<Entity -> Response / Request -> Entity / QueryResult -> Response>`  |
| Module/feature owner | `<Module/Feature>`                                                    |
| Output use case      | `<List / Detail / Create result / Update result / Export / Internal>` |
| Actor/consumer       | `<Admin / Customer / System / External API>`                          |

Rule:

- Source phải là model thực tế trong codebase.
- Target name phải theo naming convention của project.
- Nếu source thuộc module khác, kiểm tra module đó đã có response/reference DTO chưa.
- Nếu target dùng cho public API, không include field internal-only.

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

## 7. Tạo Response / DTO class

Pattern generic:

public class <EntityBaseResponse>
{
public Guid Id { get; set; }

    // Các property thuộc chính entity/model nguồn

}

Response có reference:

public class <EntityResponse> : <EntityBaseResponse>
{
public <ReferenceResponse>? <Reference> { get; set; }

    public ICollection<<ChildReferenceResponse>>? <Children> { get; set; }

}

Rule:

- Base response, nếu project dùng, chỉ chứa property của chính entity đó.
- Response có reference mới thêm nested response/reference response.
- Không flatten reference entity thành nhiều property phẳng nếu project quy định dùng nested response.
- Không include navigation collection lớn nếu requirement không cần.
- Không include entity object thô trong response.
- Nullable/non-null/default value phải theo convention project.
- Response class nên là `class`, `record`, immutable DTO, hoặc schema type theo convention hiện có.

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

## 17. Project Binding Section

Khi đưa template này vào một dự án cụ thể, team nên fill phần dưới đây một lần.

| Concern                     | Project value                                                           |
| --------------------------- | ----------------------------------------------------------------------- |
| Mapping framework           | `<AutoMapper / Mapster / Manual / Projection / N/A>`                    |
| Mapping base class          | `<Profile / IRegister / N/A>`                                           |
| Mapping method              | `<CreateMap / Adapt / ToResponse / Select projection / N/A>`            |
| Projection method           | `<ProjectTo / Select / Adapt / N/A>`                                    |
| Response folder             | `<Responses / Dtos / Contracts / Resources / project path>`             |
| Mapping folder              | `<Mappings / same file as DTO / project path / N/A>`                    |
| Base response pattern       | `<Entity>BaseResponse / N/A>`                                           |
| Full response pattern       | `<Entity>Response / <Entity>DetailResponse / project pattern>`          |
| List response pattern       | `<Entity>ListItemResponse / <Entity>SummaryResponse / project pattern>` |
| Reference response pattern  | `<Entity>BaseResponse / <Entity>ReferenceResponse / project pattern>`   |
| Mapping class naming        | `<ResponseName>Mapping / <ResponseName>Profile / project pattern>`      |
| One class per file          | `<Yes / No / With exceptions>`                                          |
| Request to entity mapping   | `<Same file as request / mapping folder / manual / N/A>`                |
| Entity to response mapping  | `<Same file as response / mapping folder / manual / projection>`        |
| Derived field rule location | `<Mapping / service / response factory / query projection>`             |

Ví dụ khi áp dụng vào project dùng AutoMapper:

| Mapping framework | `AutoMapper` |
| Mapping base class | `Profile` |
| Mapping method | `CreateMap` |
| Projection method | `ProjectTo` |
| Response folder | `Responses/` |
| Mapping folder | Same file as response |
| Base response pattern | `<Entity>BaseResponse` |
| Mapping class naming | `<ResponseName>Mapping` |
| Query source pattern | `repositoryWrapper.Repository<TEntity>().Find(...)` |
| Mapper config access | `mapper.ConfigurationProvider` |
| Query extension chain | `ProjectTo` → `ApplyFilter` → `ApplySort` → `ApplySearch` → `ToPagedListAsync` |
| Detail pattern | `ProjectTo<TResponse>` → `FirstOrDefaultAsync` → optional response post-processing |

> Bảng trên là nơi duy nhất nên ghi tên hard-code của từng project. Phần guideline bên trên giữ generic để tái sử dụng.

---

## 18. Checklist khi tạo/sửa mapping

Trước khi hoàn tất mapping mới, kiểm tra:

- [ ] Đã xác định đúng source model/entity.
- [ ] Đã xác định đúng target response/DTO.
- [ ] Response/DTO đặt đúng folder convention.
- [ ] Mapping đặt đúng vị trí convention.
- [ ] Tên response/DTO đúng naming convention.
- [ ] Không trả entity/domain model thô ra API nếu project dùng DTO.
- [ ] Không include field nhạy cảm.
- [ ] Không include reference/navigation ngoài requirement.
- [ ] Reference entity dùng response/DTO của module sở hữu nếu có.
- [ ] Derived field có rule mapping rõ ràng.
- [ ] Status derived không persist nếu requirement không yêu cầu.
- [ ] Mapping list/query không gây N+1 hoặc load full dataset không cần thiết.
- [ ] Với list/search, đã dùng `ProjectTo<TResponse>(mapper.ConfigurationProvider)` trên `IQueryable` trước khi materialize nếu repo dùng AutoMapper.
- [ ] Nếu có `ApplyFilter/ApplySort/ApplySearch/ToPagedListAsync`, đã dùng đúng generic extension theo thứ tự convention hiện có, không tự viết filter/search riêng.
- [ ] Field cần filter/search đã tồn tại trong response DTO hoặc được map trong profile để query extension xử lý được.
- [ ] Request/input mapping không overwrite field do server quản lý.
- [ ] Runtime parameter, nếu có, được truyền đúng và document rõ.
- [ ] Không hard-code tên/pattern của dự án khác.

---

## 19. Things to Avoid

| Rule                                                                         | Why                                              |
| ---------------------------------------------------------------------------- | ------------------------------------------------ |
| Không tạo mapping framework mới nếu project chưa dùng                        | Tránh tăng dependency và phá convention          |
| Không đặt profile/mapping sai vị trí convention                              | Giữ codebase nhất quán                           |
| Không trả entity/domain model thô nếu project dùng response DTO              | Tránh leak field và coupling API với persistence |
| Không map field nhạy cảm ra response                                         | Tránh lộ dữ liệu                                 |
| Không flatten reference entity nếu project quy định dùng nested response     | Giữ object graph nhất quán                       |
| Không tự tạo DTO cho entity module khác nếu đã có response phù hợp           | Tránh duplicate contract                         |
| Không gọi service/external API trong mapping profile                         | Mapping phải deterministic và nhẹ                |
| Không để business rule phức tạp trong mapper                                 | Business logic thuộc service/use case/domain     |
| Không dùng `.ToList()` rồi mới filter/sort/map khi có thể projection ở query | Tránh performance issue                          |
| Không tự viết filter/search/paging khi project đã có generic extension       | Tránh lệch convention và sai behavior query      |
| Không đảo thứ tự `ProjectTo`/`ApplyFilter` so với service mẫu của project     | Tránh filter/search không match field projection |
| Không tạo circular reference response                                        | Tránh serialize lỗi và response quá lớn          |
| Không copy ví dụ domain cũ làm tên thật trong project mới                    | Tránh hard-code sai context                      |

Nếu project hiện tại vẫn dùng AutoMapper đúng như file gốc, bạn chỉ cần fill `Project Binding Section` như sau:

| Mapping framework | `AutoMapper` |
| Mapping base class | `Profile` |
| Mapping method | `CreateMap` |
| Projection method | `ProjectTo` |
| Response folder | `Responses/` |
| Mapping folder | Same file as response |
| Base response pattern | `<Entity>BaseResponse` |
| Full response pattern | `<Entity>Response` |
| Mapping class naming | `<ResponseName>Mapping` |
| One class per file | Yes |
| Query source pattern | `repositoryWrapper.Repository<TEntity>().Find(...)` |
| Mapper config access | `mapper.ConfigurationProvider` |
| Query extension chain | `ProjectTo` → `ApplyFilter` → `ApplySort` → `ApplySearch` → `ToPagedListAsync` |
