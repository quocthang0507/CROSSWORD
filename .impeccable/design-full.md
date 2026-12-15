---
name: "DLU AI Chatbot Platform"
description: "Bilingual academic portal, semantic Q&A assistant, and Syncfusion operational console for Dalat University."
colors:
  dlu-primary: "#0B4EA2"
  dlu-primary-hover: "#083D82"
  dlu-primary-deep: "#062D60"
  dlu-tint: "#F0F6FE"
  pine-accent: "#0D7A5F"
  pine-tint: "#F0FDF6"
  surface-light: "#F5F7FB"
  surface-card: "#FFFFFF"
  surface-subtle: "#EEF2F7"
  surface-dark: "#090E1A"
  surface-dark-card: "#111827"
  surface-dark-subtle: "#1E293B"
  ink-primary: "#0F172A"
  ink-secondary: "#475569"
  ink-dark-primary: "#F1F5F9"
  ink-dark-secondary: "#94A3B8"
typography:
  display:
    fontFamily: "\"Be Vietnam Pro\", \"Inter\", system-ui, -apple-system, sans-serif"
    fontSize: "2.375rem"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "\"Be Vietnam Pro\", \"Inter\", system-ui, -apple-system, sans-serif"
    fontSize: "1.625rem"
    fontWeight: 700
    lineHeight: 1.3
  title:
    fontFamily: "\"Be Vietnam Pro\", \"Inter\", system-ui, -apple-system, sans-serif"
    fontSize: "1.1875rem"
    fontWeight: 600
    lineHeight: 1.45
  body:
    fontFamily: "\"Be Vietnam Pro\", \"Inter\", system-ui, -apple-system, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "\"Be Vietnam Pro\", \"Inter\", system-ui, -apple-system, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.45
  mono:
    fontFamily: "\"JetBrains Mono\", ui-monospace, SFMono-Regular, monospace"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  sm: "6px"
  md: "8px"
  lg: "12px"
  xl: "16px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.dlu-primary}"
    textColor: "{colors.surface-card}"
    typography: "{typography.label}"
    rounded: "{rounded.lg}"
    padding: "10px 16px"
  button-primary-hover:
    backgroundColor: "{colors.dlu-primary-hover}"
    textColor: "{colors.surface-card}"
  button-secondary:
    backgroundColor: "{colors.surface-card}"
    textColor: "{colors.ink-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.lg}"
    padding: "8px 14px"
  chip-filter:
    backgroundColor: "{colors.surface-card}"
    textColor: "{colors.ink-secondary}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "8px 14px"
  chip-filter-active:
    backgroundColor: "{colors.dlu-primary}"
    textColor: "{colors.surface-card}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "8px 14px"
  card-surface:
    backgroundColor: "{colors.surface-card}"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.xl}"
    padding: "20px"
  input-field:
    backgroundColor: "{colors.surface-card}"
    textColor: "{colors.ink-primary}"
    typography: "{typography.body}"
    rounded: "{rounded.lg}"
    padding: "10px 12px"
---

# Design System: DLU AI Chatbot Platform

## Overview

**Creative North Star: "The Highland Academic Desk"**

Giao diện được xây dựng theo tinh thần bàn làm việc học thuật vùng cao nguyên: nền giấy sáng mát (`#F5F7FB`), điểm nhấn xanh lam đặc trưng của Trường Đại học Đà Lạt (`#0B4EA2`) và sắc xanh thông Đà Lạt (`#0D7A5F`), viền mảnh rõ ràng và nhịp chữ tiếng Việt thoáng, dễ đọc ở mọi độ tuổi. Tùy bề mặt mà áp dụng đúng chế độ Impeccable: **Operate** (chặt chẽ, dễ quét, mật độ thông tin cao) cho 15 menu Admin và không gian biên tập của Manager; **Read** cho cổng Hỏi - Đáp `/`, `/faq`; **Experience** cho thư viện Cẩm nang Tuyển sinh `/admissions`.

**Key Characteristics:**
- Bố cục Tailwind CSS v3 kết hợp 100% control tương tác từ Syncfusion EJ2 React (theme `tailwind3`) qua các lớp bọc chuẩn hóa trong `src/frontend/src/components/syncfusion/`.
- Thang cỡ chữ được nâng cấp cho đọc tiếng Việt có dấu (nội dung từ `1rem–1.0625rem`, nhãn từ `0.9375rem`).
- Hỗ trợ đồng bộ Dark Mode theo `prefers-color-scheme` khi người dùng chưa tự chọn, kèm tương phản WCAG 2.1 AA cho cả nền sáng và nền tối.

## Colors

Bảng màu kết hợp xanh lam học thuật DLU làm màu chủ đạo với sắc xanh thông Đà Lạt làm điểm nhấn trạng thái tích cực, đặt trên hệ nền trung tính có độ tương phản cao.

### Primary
- **DLU Academic Blue** (`#0B4EA2` / hover `#083D82` / deep `#062D60`): Màu thương hiệu chính, nút hành động chính, liên kết tương tác, vòng focus (`#0B4EA2`), thanh chọn lọc đang bật và viền tiêu điểm Syncfusion (`--color-sf-primary`).
- **DLU Tint** (`#F0F6FE` / `dlu-100 #DCEBFC`): Nền chip câu hỏi gợi ý, nền biểu tượng tài liệu và vùng nhấn nhẹ trên nền sáng.

### Secondary
- **Dalat Pine Green** (`#0D7A5F` / deep `#0A604B` / tint `#F0FDF6`): Trạng thái xác nhận tích cực (đánh giá hữu ích, chương trình chất lượng, tín hiệu trực tuyến/hoạt động).

### Neutral
- **Paper Cool Light** (`#F5F7FB`), **Pure Card** (`#FFFFFF`), **Subtle Border Surface** (`#EEF2F7`): Hệ nền sáng (`surface-light`, `surface-card`, `surface-subtle`).
- **Night Slate** (`#090E1A`), **Dark Card** (`#111827`), **Dark Subtle** (`#1E293B`): Hệ nền tối (`surface-dark`, `surface-darkCard`, `surface-darkSubtle`) đồng bộ với biến `--color-sf-*` trong `src/frontend/src/styles/index.css`.
- **Ink Slate** (`#0F172A` chữ chính, `#475569` chữ phụ sáng; `#F1F5F9` chữ chính, `#94A3B8` chữ phụ tối): Luôn giữ tương phản tối thiểu `4.5:1` cho văn bản thường và placeholder (`placeholder:text-slate-500` trở lên).

### Named Rules
**The Bilingual Contrast & Semantic Token Rule.** Văn bản nội dung và placeholder luôn đạt tối thiểu `4.5:1`; không dùng lớp màu xám nhạt (`text-slate-400` cho chữ nội dung trên nền trắng). Biến `--color-sf-*` trong `index.css` là cầu nối duy nhất đồng bộ màu chủ đạo và chế độ tối vào component Syncfusion.

## Typography

**Display Font:** `"Be Vietnam Pro"` (fallback `"Inter", system-ui, -apple-system, sans-serif`)
**Body Font:** `"Be Vietnam Pro"` (fallback `"Inter", system-ui, -apple-system, sans-serif`)
**Label/Mono Font:** `"JetBrains Mono"` (fallback `ui-monospace, SFMono-Regular, monospace`)

**Character:** Chọn `"Be Vietnam Pro"` làm mặt chữ chủ đạo để hiển thị dấu thanh tiếng Việt cân đối ở cỡ lớn lẫn cỡ nhỏ, kết hợp `"JetBrains Mono"` cho mã ngành, mã tài liệu và bảng dữ liệu có `tabular-nums`.

### Hierarchy
- **Display** (`700`, `2.375rem` / `38px`, `line-height: 1.15`): Tiêu đề khu vực lớn, có `text-wrap: balance`.
- **Headline** (`700`, `1.625rem` / `26px`, `line-height: 1.3`): Tiêu đề trang hoặc hộp thông tin chính, có `text-wrap: balance`.
- **Title** (`600`, `1.1875rem` / `19px`, `line-height: 1.45`): Tiêu đề thẻ khoa/chương trình hoặc tiêu đề hộp thoại, dùng `text-wrap: pretty`.
- **Body** (`400`, `1.0625rem` / `17px`, `line-height: 1.6`): Nội dung chính; đoạn văn trong `.prose-answer` dùng `1rem`, `line-height: 1.65`, `text-wrap: pretty`.
- **Label** (`600`, `0.9375rem` / `15px`, `line-height: 1.45`): Nhãn trường nhập, nút bấm, chip gợi ý và bảng điều khiển.
- **Thang cỡ chữ & phóng đại `A+` (WCAG 1.4.4):** Trang công khai cho phép người dùng chọn mức `100% / 125% / 150% / 200%` qua nút `A+` trên thanh đầu trang (`src/frontend/src/core/textScale.ts` chỉnh `font-size` gốc, lưu `dlu_text_scale`); Widget dùng biến CSS `--dlu-fs` (lưu `dlu_widget_text_scale`) và nhãn truy cập chứa chữ hiển thị (`A+ Cỡ chữ: N%`) đạt WCAG 2.5.3.

## Layout

- **Khung công khai (`PublicLayout`):** Thanh đầu trang dính trên cùng (`sticky top-0`) tách biệt rõ `<nav aria-label="...">` chuyển trang với cụm nút tiện ích (đổi ngôn ngữ `VI/EN`, bật/tắt giao diện tối, `Đăng nhập`/`Đăng xuất`). Chân trang giữ khoảng đệm đáy `pb-24 sm:pb-5 sm:pr-24` khi hiển thị `FloatingChatWidget` để không bị nút chat nổi che khuất.
- **Khung toàn màn hình di động:** Luôn đặt `100vh` làm dự phòng trước `100dvh` (`h-[100vh] h-[100dvh]`) và `pb-[env(safe-area-inset-bottom)]` cho cửa sổ `FloatingChatWidget` và hộp thoại lightbox; đồng thời dùng `useVisualViewportBox` để `FloatingChatWidget` co theo vùng nhìn thấy khi bàn phím ảo di động bật lên (Task 16.4).
- **Khoảng cách chạm (Touch Targets):** Mọi điều khiển tương tác chính, nút đóng/thu gọn, nút chuyển trang carousel và nút điều hướng trên di động đạt tối thiểu `44×44px` (`h-11 w-11` / `min-h-[44px]`).

## Elevation & Depth

Hệ thống kết hợp viền mảnh `1px` (`border-slate-200/90` sáng, `border-slate-700/80` tối) với 4 mức bóng mờ trung tính từ `src/frontend/tailwind.config.js`:

### Shadow Vocabulary
- **Subtle (`2xs`):** `0 1px 2px 0 rgba(15, 23, 42, 0.04)` — dùng cho badge biểu tượng nhỏ hoặc khung phụ.
- **Card (`card`):** `0 1px 3px 0 rgba(15, 23, 42, 0.05), 0 1px 2px -1px rgba(15, 23, 42, 0.03)` — thẻ nội dung, khung tin nhắn trợ lý.
- **Floating (`soft`):** `0 4px 16px -4px rgba(15, 23, 42, 0.06), 0 2px 6px -2px rgba(15, 23, 42, 0.03)` — thẻ hover, thanh công cụ nổi.
- **Modal / Panel (`panel`):** `0 12px 32px -8px rgba(11, 78, 162, 0.08), 0 4px 12px -4px rgba(15, 23, 42, 0.05)` — cửa sổ `FloatingChatWidget` và hộp thoại phóng to.

## Shapes

- Nền bo góc phân tầng rõ ràng: `rounded-md` / `rounded-lg` (`6–8px`) cho nút điều khiển nhỏ, nhãn phụ và input; `rounded-xl` / `rounded-2xl` (`12–16px`) cho thẻ nội dung, hộp chat và cửa sổ nổi; `rounded-full` cho pill lọc, biểu tượng nút tròn `44×44px` và nút FAB chat nổi.
- Tin nhắn người dùng bo vát góc phải dưới (`rounded-2xl rounded-br-sm`), tin nhắn hệ thống/trợ lý bo vát góc trái trên (`rounded-2xl rounded-tl-sm`).

## Components

### Syncfusion Wrapper Contract (`src/frontend/src/components/syncfusion/`)
- **`ModalDialog`:** Bắt buộc bọc `DialogComponent` (portal vào `#root` để giữ listener React 18 và ghim `position: fixed`). Khi gắn `aria-label`, phải chọn đúng `.e-dialog[role="dialog"]` vì Syncfusion gán `cssClass` lên cả `.e-dlg-container` lẫn `.e-dialog`.
- **`TabPanels`, `DataGrid`, `FilePicker`, `LabeledChipList`:** Không dùng callback tạo DOM mới mỗi render làm mất focus; giữ props ổn định.
- **Độ rộng cột `DataGrid`:** wrapper tự đo cột theo nội dung (`src/frontend/src/core/gridColumns.ts`) và cho kéo đổi độ rộng; trang chỉ cần đặt `width` cho cột `template`, có thể giới hạn bằng `minWidth`/`maxWidth`. Chuỗi ISO ngày giờ tự hiển thị `dd/MM/yyyy HH:mm:ss` — không tự định dạng lại ở trang.
- **Bảng có thể lớn dần (nhật ký, danh sách chặn, thùng rác...) dùng `server` của `DataGrid`:** API trả `X-Total-Count` (hoặc `total`), nhận `limit`/`offset`/`q`/`sort`; bộ lọc cột ở máy chủ khai báo qua `filterableFields` + `filters` + `onFilterChange`. Không tải toàn bộ rồi lọc ở trình duyệt.
- **`ChatUIComponent` trong `UserChatPanel`:** Syncfusion so sánh nông/sâu `{ id, text, author }` trước khi chạy lại `messageTemplate`. Mọi nút phản hồi có trạng thái động (như `AnswerFeedbackButtons` dùng `useAnswerFeedback` cập nhật `aria-pressed` cho *Hữu ích* / *Chưa hữu ích* và `AnswerShareButtons`) phải tách thành React component con đọc trực tiếp `usePublicChat()` Context bên trong portal React.

### BrochureGallery & BrochureLightboxDialog (`/admissions`)
- Chế độ **Experience Mode** không chữ trong vùng hiển thị: dải thu nhỏ 16 trang đồng bộ với `CarouselComponent`, lazy-load `BrochureLightboxDialog` (chunk tách riêng khi mở phóng to), hỗ trợ phím mũi tên/`+`/`-`/`0`/`Escape` và trả focus về nút phóng to khi đóng; riêng trong hộp thoại phóng to có nút `44×44px` *"Xem nội dung dạng chữ"* (`aria-pressed`, `aria-controls`) để đọc bản chữ 16 trang với bảng `<caption>`/`th scope` cuộn ngang được bằng bàn phím mà không đưa chữ ra `<main>`.

### FloatingChatWidget
- Mở khung chat nổi trên các trang ngoài `/`, đồng bộ cùng `PublicChatProvider`, có focus trap + khóa cuộn nền ở chế độ toàn màn hình mobile, `useVisualViewportBox` tránh bàn phím ảo, nút Cuộc trò chuyện mới, nút Thử lại khi lỗi & báo mất mạng `ChatConnectionNotice`, gợi ý câu hỏi đang gõ `QuestionSuggestionList`, `AnswerFeedbackButtons` + `AnswerShareButtons`, `AnnouncementsBanner`, nhập giọng nói tùy chọn `VoiceInputButton` (chỉ hiện khi trình duyệt hỗ trợ & Admin bật), dẫn nguồn `CitationDrawer` lazy-load và liên kết `tel:`/`mailto:`/`https:`.

### Khu cán bộ (Operate Mode)
- **Nút & hộp thoại kiểu Windows/Office (`src/frontend/src/core/officeIcons.ts`, `src/frontend/src/core/useOfficeUi.ts`, `src/frontend/src/styles/office-ui.css`):** khi AppShell có menu chức năng, `body` mang lớp `dlu-staff-ui`; mọi nút Syncfusion (`button.e-btn`, trừ Ribbon/Grid/Toolbar/Pager) được gắn `data-office-icon` theo nhãn (Lưu → đĩa, Xóa → thùng rác đỏ, Duyệt → dấu tích xanh thông, Xuất → tải xuống...) và vẽ biểu tượng mặt nạ SVG nét `2` trước nhãn; nhãn "Đang ..." giữ biểu tượng cũ, nhãn bắt đầu bằng `+` không thêm biểu tượng. Nút bo `4px`; hộp thoại bo `8px`, hàng nút cuối thành chân hộp thoại nền `surface-light` kẻ trên (`src/frontend/src/core/dialogFooter.ts` gắn `data-dialog-footer` chỉ cho hàng mà mọi chữ nằm trong nút; lời nhắn hay ô nhập ở hàng cuối thì không dựng chân). Nút mới tự có biểu tượng nếu nhãn bắt đầu bằng động từ trong bảng quy tắc; thêm động từ mới vào `RULES` kèm test `src/frontend/src/test/officeUi.test.tsx`; muốn bỏ thì gắn `data-no-office-icon`.
- **Ribbon kiểu Office (`RibbonNav`, Syncfusion Ribbon):** từ `1024 px` điều hướng Admin/Manager nằm trên thanh Ribbon dưới thanh đầu trang (thẻ = nhóm menu, nút lớn = trang, nhóm menu con = nút *Tổng quan* + nút con xếp 3 dòng); trang đang mở dùng nền `dlu-100` + viền đủ 4 cạnh (không dùng vạch một bên). Biểu tượng là mặt nạ SVG nét `1.75` trong `src/frontend/src/styles/ribbon-nav.css` (`dlu-ri-<tên>`), khai báo qua trường `icon` của `NavItem`. Dưới `1024 px` dùng menu thả `SidebarComponent`.
- Thanh đầu trang `AppShell` hỗ trợ bảng lệnh nhanh `CommandPalette` (`Ctrl+K`/`⌘+K`, dựng bằng `ModalDialog` + `combobox`/`listbox`, lọc không dấu và mở thẳng Q&A theo UUID); mọi `DataGrid` chính dùng khung xương tải lần đầu và gợi ý hành động bước tiếp khi trống (Task 16.8).

## Do's and Don'ts

### Do:
- **Do** chạy `sh .agent/skills/impeccable/scripts/impeccable context`, đọc `PRODUCT.md`, `DESIGN.md` và `.agent/skills/impeccable/reference/craft-floor.md` trước mọi chỉnh sửa UI; chạy `impeccable detect --json --changed` sau khi sửa xong.
- **Do** dùng ảnh `.webp` kèm `width`, `height`, `decoding="async"`, phân biệt `loading="eager"` cho ảnh đầu màn hình và `loading="lazy"` cho ảnh bên dưới.
- **Do** hỗ trợ đầy đủ song ngữ Việt/Anh (`useI18n`), trạng thái Lỗi kèm khôi phục (`Retry`), trạng thái Rỗng rõ ràng và `@media (prefers-reduced-motion: reduce)`.
- **Do** tái sử dụng wrapper trong `src/frontend/src/components/syncfusion/` và biểu tượng SVG thống nhất nét trong `src/frontend/src/components/ui/Icons.tsx`.

### Don't:
- **Don't** hiển thị chỉ số kỹ thuật (cache hit, ms, %) trong khung chat người dùng, kể cả với Admin/Manager (`CONSTRAINTS.md` E1).
- **Don't** thêm chữ hiển thị, số bước hoặc kicker/eyebrow tiếp thị vào vùng `<main>` của `/admissions`, khôi phục trang `/about`/`/faculties` đã bỏ, hoặc khôi phục lại banner/thẻ thống kê đã chốt bỏ.
- **Don't** đặt nhãn placeholder màu xám dưới `4.5:1`, đặt `<button>` tương tác nhỏ hơn `44×44px` trên mobile, hay dùng emoji/ký tự Unicode thay cho hệ thống SVG icon.
- **Don't** đưa Tailwind v4 syntax, `@ts-ignore`, `eslint-disable`, hoặc hard-code màu/license Syncfusion vào bundle.
