# AIAgent - Bộ Kỹ Năng Kỹ Thuật & Workflow Đa Nền Tảng

AIAgent là bộ giải pháp toàn diện bao gồm kỹ năng kỹ thuật, quy tắc kiến trúc, agent chuyên trách và công cụ phân phối luồng công việc cho **Codex** và **Claude Code**. Cả hai nền tảng cùng nạp chung một lõi tri thức tại `skills/`; các adapter của từng nền tảng chỉ đóng vai trò khai báo giao tiếp mỏng.

---

## 1. Giới Thiệu Tổng Quan

AIAgent được thiết kế nhằm chuẩn hóa quy trình kỹ nghệ phần mềm chuyên nghiệp cho hệ sinh thái .NET và hệ thống phân tán. Hệ thống tập trung vào tính thực chiến, khả năng chống lỗi cao và tối ưu hóa chi phí token.

Hệ thống hoạt động độc lập với TDQ Workflow. TDQ có thể được cài đặt song hành như một công cụ hỗ trợ quy trình nếu cần.

---

## 2. Hệ Thống Có Gì? (Thành Phần Cốt Lõi)

Kho tài nguyên của AIAgent được cấu trúc thành các khối module độc lập và di động:

- **35 Kỹ Năng Kỹ Thuật (`skills/`)**:
  - *Operating Procedure (5)*: Khảo sát dự án (`ops-project-discovery`), tái sử dụng hạ tầng (`ops-facade-reuse`), thiết kế giải pháp (`ops-solution-design`), quy ước thông điệp (`ops-message-convention`), checklist kiểm duyệt (`ops-code-review-checklist`).
  - *Coding Techniques (10)*: Chuẩn viết code (`code-clean-pragmatic`), API (`code-api-design`), cấu trúc module (`code-module-structure`), DI (`code-dependency-injection`), Repository & UnitOfWork (`code-repository`), EF Core (`code-ef-core`), Validation (`code-validations`), Concurrency (`code-concurrency-patterns`), AutoMapper (`code-automapper`), Unit Test (`code-unit-test`).
  - *Infrastructure & Multi-Node (9)*: Background Jobs (`infra-background-jobs`), Caching (`infra-cache`), Redis (`infra-redis`), đồng bộ đa cụm (`infra-distributed-sync`), Elasticsearch (`infra-elasticsearch`), File Storage (`infra-file-storage`), Logging (`infra-logging`), MQTT (`infra-mqtt`), phục hồi build (`infra-dotnet-build-recovery`).
  - *Flow & Artifacts (11)*: Thu thập yêu cầu, phân rã task, phân tích luồng cũ, xuất đặc tả, kế hoạch, hướng dẫn kiểm thử và báo cáo bàn giao.
- **5 Agent Chuyên Trách (`agents/`)**:
  - `orchestrator-agent`: Điều phối và định tuyến tổng thể workflow.
  - `ba-analyst`: Thu thập, chất vấn và làm rõ yêu cầu nghiệp vụ.
  - `plan-agent`: Thiết kế giải pháp kiến trúc và lập kế hoạch thực thi theo phase.
  - `implement-agent`: Viết mã nguồn kèm unit test bám sát kế hoạch.
  - `old-flow-analyst`: Dò vết chuỗi gọi hàm và phân tích luồng thực thi kế thừa.
- **3 Lệnh Slash Command Trực Tiếp (`commands/`)**:
  - `/aiagent-flow`: Kích hoạt định tuyến theo cây quyết định động 6 nhánh.
  - `/aiagent-review`: Khởi chạy review code 5 chiều ở chế độ Read-Only.
  - `/aiagent-bootstrap`: Tự động khởi tạo bộ quy tắc vào dự án mục tiêu.
- **Quy Chuẩn Kiến Trúc & Định Tuyến (`rules/`)**:
  - `rules/architecture.md`: Khung kiến trúc phân tầng kèm Project Binding Section.
  - `rules/coding_conventions.md`: Quy chuẩn đặt tên, xử lý bất đồng bộ và an toàn bộ nhớ.
  - `rules/skills-routing.md`: Bảng chỉ mục nạp kỹ năng tiết kiệm token.
- **Công Cụ Quản Lý Bản Sao Dự Án (`scripts/`)**:
  - `scripts/aiagent_project.py`: Script CLI hỗ trợ khởi tạo và đối soát an toàn.
  - `templates/project/`: Bản mẫu cấu hình tối thiểu dành riêng cho dự án con.

---

## 3. Sơ Đồ Luồng Hoạt Động (System Flow)

### 3.1. Cây Quyết Định Động 6 Nhánh (Dynamic Routing Tree)

Hệ thống từ bỏ quy trình thác nước cồng kềnh để vận hành linh hoạt theo bản chất yêu cầu:

```text
                           ┌──────────────────────────────────────────────┐
                           │          BƯỚC 0: INTAKE & ROUTING            │
                           │   Phân loại chính xác bản chất yêu cầu       │
                           └──────────────────────┬───────────────────────┘
                                                  │
         ┌──────────────────┬─────────────────────┼─────────────────────┬──────────────────┐
         │                  │                     │                     │                  │
    ┌────▼─────────────┐ ┌──▼───────────────┐ ┌───▼───────────────┐ ┌───▼──────────────┐ ┌─▼────────────────┐
    │     NHÁNH 1      │ │     NHÁNH 2      │ │     NHÁNH 3       │ │     NHÁNH 4      │ │  NHÁNH 5 & 6       │
    │  TÍNH NĂNG MỚI   │ │ MỞ RỘNG (DELTA)  │ │ SỬA LỖI (BUGFIX)  │ │ REFACTOR & CLEAN │ │ REVIEW & KHẢO SÁT  │
    └────┬─────────────┘ └──┬───────────────┘ └───┬───────────────┘ └───┬──────────────┘ └─┬──────────────────┘
         │                  │                     │                     │                  │
         ▼                  ▼                     ▼                     ▼                  ▼
    • Elicitation BA   • Blast Radius Scan   • Repro Failing Test  • Safety Net Tests  • Read-Only Audit
    • Solution Design  • Delta Spec (Đổi)    • Root Cause (RCA)    • Invariant Protect • 5-Dimension Check
    • Full Spec & Plan • Mini Plan (1-2)     • Surgical Fix        • Step Refactoring  • Severity Ranking
    • Gate Review      • Implement & Test    • Zero Regression     • Report Cấu Trúc   • RCA / Feasibility
    • Code & Delivery  • Sync Delivery Doc   • 3-line RCA Note     • Clean Architecture• (Không sinh doc ảo)
```

### 3.2. Cơ Chế Xử Lý Đồng Thời & Đồng Bộ Đa Cụm (Multi-Node Safety)

```text
 [Client / POS Offline]                     [Cloud Cluster / Hangfire]
         │                                               │
         ▼                                               ▼
┌───────────────────────────────┐               ┌─────────────────────────────────┐
│  CAP Quota Partitioning       │               │  Dual-Bound Lock Protection     │
│  - Giao hạn ngạch độc lập     │               │  - Linked Cts (30s từng item)   │
│  - Trừ Atomic CAS tại chỗ     │               │  - Run Budget (thoát trước lock)│
└──────────────┬────────────────┘               └────────────────┬────────────────┘
               │                                                 │
               ▼                                                 ▼
┌───────────────────────────────┐               ┌─────────────────────────────────┐
│  Air-Gapped Stream (.jsonl.gz)│               │  True Bulk Network Transport    │
│  - Raw UTF-8 bytes SHA-256    │──────────────>│  - 1 payload NDJSON thay N+1    │
│  - Constant-time HMAC verify  │               │  - Dưới 250ms cho cả batch      │
└───────────────────────────────┘               └────────────────┬────────────────┘
                                                                 │
                                                                 ▼
                                                ┌─────────────────────────────────┐
                                                │  Causal Dependency Staging      │
                                                │  - Giữ Redeem chờ Earn đến      │
                                                │  - Triệt tiêu thu hồi quà oan   │
                                                └─────────────────────────────────┘
```

---

## 4. Hướng Dẫn Cài Đặt (Installation Guide)

### 4.1. Cài đặt trên Claude Code

Cài đặt thông qua marketplace với phiên bản phát hành cố định:

```text
/plugin install aiagent --marketplace Quanghau123/AIAgent
```

Dùng trực tiếp từ thư mục mã nguồn khi đang phát triển:

```text
claude --plugin-dir .
```

### 4.2. Cài đặt trên Codex

Thêm repository này vào danh mục marketplace của Codex, sau đó cài đặt plugin `aiagent` theo phiên bản phát hành được tổ chức quy định. Adapter Codex trỏ trực tiếp đến `skills/` dùng chung và không tạo bản sao thừa.

### 4.3. Quản lý phiên bản cố định (Version pin)

Luôn ghim mã release tag hoặc commit hash cố định (`version pin`) trong cấu hình của dự án. Kiểm thử phiên bản mới trên môi trường thử nghiệm trước khi nâng phiên bản chính thức.

---

## 5. Hướng Dẫn Sử Dụng (Usage Guide)

### 5.1. Sử dụng Slash Commands (Trên Claude Code)

Khi plugin đã được kích hoạt, bạn có thể gõ trực tiếp các lệnh sau trên cửa sổ chat:

- `/aiagent-flow [yêu cầu]`: Tự động phân tích và đưa yêu cầu vào đúng nhánh xử lý trong 6 nhánh của `FLOW.md`.
- `/aiagent-review [phạm vi]`: Thực hiện rà soát chất lượng mã nguồn 5 chiều trên working diff hoặc pull request.
- `/aiagent-bootstrap <thư-mục-dự-án>`: Khởi tạo an toàn cấu trúc quy tắc vào dự án đích.

### 5.2. Khởi tạo bản sao cho dự án con (Project Bootstrap)

Để tích hợp AIAgent vào một repository mới mà không làm xáo trộn mã nguồn hiện có:

```bash
python scripts/aiagent_project.py bootstrap <target-project>
```

Lệnh này sao chép an toàn các file cấu hình mẫu và ghi nhận phiên bản gốc. Lệnh sẽ từ chối ghi đè nếu phát hiện file đã tồn tại.

### 5.3. So sánh và kiểm tra khác biệt (Diff Check)

Trước khi nâng cấp phiên bản plugin, kiểm tra các thay đổi giữa bản sao dự án và bản mẫu mới bằng lệnh `diff`:

```bash
python scripts/aiagent_project.py diff <target-project>
```

Mã trả về: `0` là hoàn toàn đồng nhất, `1` là có thay đổi cần đối soát thủ công, `2` là không thể kiểm tra an toàn. Lệnh diff hoạt động ở chế độ chỉ đọc.

### 5.4. Gộp thủ công và hoàn tác (Rollback)

- Xem xét kỹ các khác biệt được báo cáo, chỉ gộp các thay đổi phù hợp vào dự án.
- Để thực hiện `rollback`, chỉ cần khôi phục lại giá trị `version pin` trước đó trong cấu hình và giữ nguyên bản sao dự án hiện tại.

---

## 6. Thư Viện Vận Hành & Chính Sách Bảo Mật

- **Thư viện tham khảo kỹ thuật**: Các hướng dẫn xử lý sự cố Git, .NET, EF Core và PostgreSQL được lưu trữ tại [developer reference library](docs/references/README.md).
- **Chính sách dữ liệu công khai**: Kho lưu trữ này tuân thủ nghiêm ngặt [public data policy](docs/PUBLIC_DATA_POLICY.md), không chứa secret, thông tin nội bộ hay đường dẫn máy cục bộ.
- **Kiểm thử tự động**:

```bash
python -m unittest discover -s tests -p "test_*.py"
claude plugin validate .
```

---

## Giấy Phép (License)

Phát hành theo giấy phép [MIT](LICENSE).
