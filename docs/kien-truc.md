# Hồ sơ kiến trúc AIAgent — BẢN DỰ THẢO

Tình trạng: ĐÃ CHỐT · Ngày: 2026-11-09

## Tầng

- Plugin core: source dùng chung gồm skill, rule, workflow, agent template, script bootstrap/diff và test; không chứa dữ liệu, secret hoặc nghiệp vụ của dự án cài đặt.
- Adapter host: manifest/cấu hình riêng cho Codex và Claude Code; chỉ trỏ tới core, khai báo entrypoint host và không sao chép logic core.
- Project copy: bản sao template/rule/skill được bootstrap vào repository đích; là nơi dự án tùy biến architecture, stack và nghiệp vụ.
- Runtime state: state/log/cache của workflow theo từng project hoặc người dùng; không được phát hành cùng plugin hay tự động stage vào Git.

## Luật gọi

- Adapter host chỉ tham chiếu Plugin core; không được gọi trực tiếp Project copy — giữ plugin portable và không mang context dự án vào bản phát hành.
- Plugin core chỉ sinh/so sánh Project copy qua command rõ ràng; không tự ghi đè file dự án — tránh mất custom rule.
- Project copy có thể tham chiếu Plugin core theo version pin và metadata bootstrap, nhưng không được sửa bản core cài đặt — tránh fork vô hình.
- Hook host chỉ gọi script portable từ bản plugin đã cài, không dùng đường dẫn cache tuyệt đối; khi thiếu dependency phải fail-safe, ghi chẩn đoán và không phá workflow không liên quan.
- Runtime state không là dependency của core hay adapter, và phải nằm trong ignore policy của project — tránh state local thành artifact phát hành.

## Hub

Không có graph source: `graphify-out/graph.json` chưa tồn tại và repository hiện không chứa mã nguồn được graphify hỗ trợ. Hub sẽ được thay bằng kiểm tra dependency manifest/test sau khi có core/adapters:

1. Plugin core package — degree chưa đo được.
2. Codex adapter — degree chưa đo được.
3. Claude Code adapter — degree chưa đo được.
4. Bootstrap/diff script — degree chưa đo được.
5. Project metadata manifest — degree chưa đo được.

## Đã chốt

- 2026-11-09: Phát hành public GitHub marketplace; core chỉ chứa tài sản generic, không chứa secret hay nghiệp vụ khách hàng.
- 2026-11-09: Hỗ trợ Codex và Claude Code bằng source core chung cùng adapter mỏng theo host.
- 2026-11-09: Plugin dùng semantic version; dự án pin version để nâng cấp/rollback có kiểm soát.
- 2026-11-09: Bootstrap tạo bản copy template/rule/skill cho dự án; upgrade sinh diff/report để người dùng merge thủ công, không tự ghi đè.
