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

### 4.1. Cài Đặt Toàn Cục Ăn Toàn Bộ Dự Án (Global / User Level - Khuyên Dùng)

Để cài đặt 1 lần duy nhất cho toàn bộ máy tính, mọi thư mục và dự án C# mở lên đều tự động có sẵn AIAgent:

#### Trên Claude Code:
Cài đặt trực tiếp vào scope người dùng toàn cục:
```bash
claude plugin install aiagent --marketplace Quanghau123/AIAgent --scope user
```
*(Hoặc gõ trực tiếp trong cửa sổ Claude Code: `/plugin install aiagent --marketplace Quanghau123/AIAgent --scope user`)*

#### Trên Codex:
Codex sử dụng lệnh `plugin marketplace add` và `plugin add`:
```bash
codex plugin marketplace add Quanghau123/AIAgent
codex plugin add aiagent@aiagent
```
*(Lệnh này tải marketplace và cài đặt plugin `aiagent` vào cache người dùng tại `~/.codex/plugins/cache/`, áp dụng cho toàn bộ workspace).*

---

### 4.2. Cài Đặt Riêng Lẻ Cho Từng Dự Án (Project Level)

- **Claude Code**: Chạy lệnh tại thư mục dự án:
  ```bash
  /plugin install aiagent --marketplace Quanghau123/AIAgent
  ```
  *(Dùng thử local: `claude --plugin-dir /path/to/AIAgent`)*
- **Codex**: Thêm vào `.agents/plugins/marketplace.json` của workspace hiện tại:
  ```json
  {
    "plugins": [{ "name": "aiagent", "source": { "type": "git", "url": "https://github.com/Quanghau123/AIAgent.git" } }]
  }
  ```

---

### 4.3. Quản lý phiên bản cố định (Version pin)

Luôn ghim mã release tag hoặc commit hash cố định (`version pin`) trong cấu hình của dự án. Kiểm thử phiên bản mới trên môi trường thử nghiệm trước khi nâng phiên bản chính thức.

---

## 5. Hướng Dẫn Sử Dụng (Usage Guide)

### 5.1. Sử dụng Slash Commands (Trên Claude Code)

Khi plugin đã được kích hoạt, bạn có thể gõ trực tiếp các lệnh sau trên cửa sổ chat:

- `/aiagent-flow [yêu cầu]`: Tự động phân tích và đưa yêu cầu vào đúng nhánh xử lý trong 6 nhánh của `FLOW.md`.
- `/aiagent-review [phạm vi]`: Thực hiện rà soát chất lượng mã nguồn 5 chiều trên working diff hoặc pull request.
- `/aiagent-setup`: Hướng dẫn kiểm tra và cấu hình nhanh Project Binding cho dự án hiện tại.

### 5.2. Hướng dẫn tích hợp nhanh 5 phút (Quickstart)

Xem chi tiết hướng dẫn cài đặt và cấu hình cấp quyền tự động cho dự án C# tại:
👉 [QUICKSTART_INTEGRATION.md](docs/QUICKSTART_INTEGRATION.md)

### 5.3. Nâng cấp phiên bản mới (Update Guide)

Khi repository AIAgent có các tính năng hoặc cải tiến mới được push lên GitHub, chạy các lệnh sau để cập nhật phiên bản mới nhất trên máy:

#### Trên Claude Code:
1. Cập nhật cache marketplace:
   ```bash
   claude plugin marketplace update aiagent
   ```
2. Cập nhật plugin lên bản mới:
   ```bash
   claude plugin update aiagent --scope user
   ```
   *(Hoặc gõ trực tiếp trong cửa sổ chat: `/plugin update aiagent`)*

#### Trên Codex:
1. Kéo bản cập nhật mới nhất từ Git marketplace:
   ```bash
   codex plugin marketplace upgrade aiagent
   ```
2. Cập nhật plugin đã cài đặt:
   ```bash
   codex plugin add aiagent@aiagent
   ```

#### Hoàn tác an toàn (rollback):
Khi cần quay về phiên bản cũ, chỉ cần chỉ định release tag hoặc commit hash cố định (`version pin`) trong cấu hình để đưa plugin về bản ổn định mà không ảnh hưởng tới mã nguồn dự án. Lệnh diff và đối soát được quản lý an toàn qua Git.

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
