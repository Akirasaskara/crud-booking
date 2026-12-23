"""Generate the Day 16 journal (DOCX) and weekly learning log (XLSX)."""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

BASE_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = BASE_DIR / "docs" / "journal"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY_HEX = "1F3A5F"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x5A, 0x6B, 0x7F)


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_bullets(doc, items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = ""
        run = cell.paragraphs[0].add_run(header)
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = WHITE
        shade_cell(cell, NAVY_HEX)

    for values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cells[index].text = ""
            run = cells[index].paragraphs[0].add_run(value)
            run.font.size = Pt(9.5)

    for row in table.rows:
        for index, width in enumerate(widths):
            row.cells[index].width = width

    return table


def build_docx():
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for name, size in (("Heading 1", 14), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = NAVY
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("JURNAL HARIAN — HARI 16")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = NAVY

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Refresh & Konsolidasi Materi Backend Laravel 13 (Hari 12–15)")
    run.italic = True
    run.font.size = Pt(11)
    run.font.color.rgb = GREY

    meta_rows = [
        ("Tanggal", "11 Desember 2026"),
        ("Materi", "Refresh Materi Backend Laravel 13 dalam seminggu ini"),
        ("Bukti Pengerjaan", "Gambar 1 (terlampir)"),
        ("Status", "Selesai"),
    ]

    meta = doc.add_table(rows=0, cols=2)
    meta.style = "Table Grid"
    for label, value in meta_rows:
        cells = meta.add_row().cells
        cells[0].text = ""
        label_run = cells[0].paragraphs[0].add_run(label)
        label_run.bold = True
        label_run.font.size = Pt(9.5)
        shade_cell(cells[0], "EEF3F9")
        cells[1].text = ""
        value_run = cells[1].paragraphs[0].add_run(value)
        value_run.font.size = Pt(9.5)

    for row in meta.rows:
        row.cells[0].width = Cm(4.0)
        row.cells[1].width = Cm(12.0)

    doc.add_heading("Catatan Pembelajaran", level=1)
    doc.add_paragraph(
        "Hari ini saya melakukan refresh dan konsolidasi materi pengembangan Backend Laravel 13 "
        "yang telah dipelajari dari Hari 12 hingga Hari 15 untuk memastikan seluruh konsep keamanan, "
        "arsitektur bersih, dan kontrak abstraksi masih terhubung utuh."
    )

    doc.add_heading("1. Dynamic Permissions RBAC — 7 Desember 2026", level=2)
    add_bullets(doc, [
        "Mereview peningkatan sistem otorisasi dari Multi-Role menjadi Dynamic Permissions "
        "(User ↔ Role ↔ Permission) agar kontrol akses tidak lagi bergantung pada hardcode nama role.",
        "Mereview skema tabel permissions dan tabel pivot permission_role dengan composite primary key, "
        "relasi belongsToMany pada Model Role dan Permission, serta helper hasPermission() dan "
        "hasAnyPermission() di Model User.",
        "Mereview alur middleware CheckPermission (alias 'permission' di bootstrap/app.php), proteksi "
        "route GET /api/users dengan permission:view-users, pembaruan PostPolicy (update-any-post, "
        "delete-any-post), dan Gate (view-admin-stats).",
        "Hasil verifikasi: RbacTest 6/6 passed dengan 22 assertions.",
    ])

    doc.add_heading("2. Role Management API & Security Best Practices — 8 Desember 2026", level=2)
    add_bullets(doc, [
        "Mereview penyelesaian Modul 4 (API Authentication & Security) berupa endpoint manajemen role "
        "dan penugasan permission/role secara dinamis di RoleController yang diproteksi permission manage-roles.",
        "Rate Limiting: maksimal 5 percobaan login/register per menit per kombinasi email dan IP, "
        "dengan respons HTTP 429 untuk mencegah brute-force.",
        "CORS Hardening: pembatasan origin frontend melalui config/cors.php dan FRONTEND_URL di .env "
        "pada jalur api/*.",
        "Input Sanitization melalui FormRequest (StorePostRequest) untuk membersihkan tag HTML/script "
        "sebagai pencegahan XSS.",
        "Hasil verifikasi: RbacTest dan SecurityBestPracticesTest 10/10 passed.",
    ])

    doc.add_heading("3. Clean Backend Architecture — 9 Desember 2026", level=2)
    add_bullets(doc, [
        "Mereview penerapan Modul 5 (OOP & Clean Backend Architecture) sesuai prinsip SOLID.",
        "API Resources (PostResource dan RoleResource berbasis JsonResource) menstandarkan format respons "
        "JSON dan mencegah N+1 query dengan $this->whenLoaded().",
        "Logika bisnis dipisahkan dari HTTP layer ke Service Layer (RoleService) dan disuntikkan ke "
        "RoleController (thin controller) menggunakan constructor injection.",
        "Hasil verifikasi: zero regression 10/10 passed dengan 40 assertions.",
    ])

    doc.add_heading("4. Abstraction & Interface Contract — 10 Desember 2026", level=2)
    add_bullets(doc, [
        "Mereview Repository Pattern dan Dependency Inversion Principle melalui kontrak "
        "RoleRepositoryInterface yang memisahkan definisi operasi dari implementasi query database "
        "di EloquentRoleRepository, dihubungkan via binding di AppServiceProvider.",
        "Mengulang perilaku syncPermissions() dan syncUserRoles() untuk mengganti relasi secara presisi "
        "serta mengembalikan model dengan relasi yang sudah di-eager load.",
        "Strategi pengujian berlapis: Unit Test dengan mock untuk menguji RoleService tanpa database, "
        "serta Integration/Repository Test untuk memastikan binding Laravel, penyimpanan role, eager "
        "loading, dan sinkronisasi relasi berjalan akurat.",
    ])

    doc.add_heading("Kesimpulan & Keterkaitan Arsitektur (Hari 12–16)", level=2)
    doc.add_paragraph(
        "Alur request API Laravel 13 terpetakan secara utuh: Request masuk → proteksi CORS dan Rate "
        "Limiting → autentikasi Sanctum dan otorisasi dinamis (CheckPermission, Gate, Policy) → sanitasi "
        "dan validasi (FormRequest) → Thin Controller → Service Layer (RoleService) → kontrak Repository "
        "Interface (EloquentRoleRepository) → format respons terstandar via API Resources (JsonResource), "
        "dengan seluruh lapisan terjaga kualitasnya melalui pengujian otomatis PHPUnit."
    )

    placeholder = doc.add_paragraph()
    placeholder.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = placeholder.add_run("[ Sisipkan Gambar 1 di sini ]")
    run.italic = True
    run.font.color.rgb = GREY

    caption = doc.add_paragraph("Gambar 1. Dokumentasi pengerjaan Hari 16")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_page_break()

    doc.add_heading("Lampiran Praktik — Booking Engine (14–15 Desember 2026)", level=1)
    doc.add_paragraph(
        "Fondasi Coworking Room Booking Engine dari commit c15edee kini telah dilengkapi hingga Phase 4 "
        "dan Phase 5: autentikasi Sanctum, routing API, pemetaan exception 422, penguncian konkurensi "
        "pada room row, seluruh endpoint HTTP, serta pengujian otomatis Feature dan Unit."
    )

    doc.add_heading("Cakupan yang Sudah Diimplementasikan", level=2)
    add_bullets(doc, [
        "Phase 0 (selesai): config/booking.php, BookingServiceProvider, bootstrap/app.php (mengaktifkan "
        "routes/api.php dan memetakan SlotUnavailableException, CancellationNotAllowedException, serta "
        "BookingNotModifiableException ke HTTP 422), laravel/sanctum (HasApiTokens & migrasi token), "
        "serta migrasi users.is_admin dan state factory member()/admin().",
        "Phase 1: migrasi rooms/bookings dengan foreign key restrict dan indeks, users.is_member dan "
        "users.is_admin, BookingStatus, model/relasi, factories, serta seeder tiga room, test@example.com, "
        "dan admin@example.com.",
        "Phase 2: StoreBookingRequest, RescheduleBookingRequest, AvailableSlotsRequest, serta DTO "
        "BookingData, RescheduleData, dan PricingContext.",
        "Phase 3 (termasuk concurrency hardening): availability check (termasuk guard room.is_active), "
        "kalkulasi harga (PeakHourRule, MemberDiscountRule), aksi create/cancel/reschedule/complete, "
        "pembuatan daftar slot, kebijakan pembatalan via interface, serta lockForUpdate() pada baris Room "
        "dalam transaksi CreateBookingAction dan RescheduleBookingAction.",
        "Phase 4: RoomResource, BookingResource, AvailableSlotResource, BookingPolicy (view/update/cancel/"
        "complete), AuthController, RoomController, BookingController, dan 13 endpoint routes/api.php "
        "yang selaras dengan koleksi Postman.",
        "Phase 5: Feature tests (AuthApiTest, RoomApiTest, BookingApiTest) dan Unit tests "
        "(PricingRulesTest, AvailableSlotsTest).",
    ])

    doc.add_heading("Pemetaan SOLID", level=2)
    add_table(
        doc,
        ["Prinsip", "Implementasi"],
        [
            ("S — Single Responsibility", "FormRequest memvalidasi bentuk, DTO membawa data, Action menjalankan aturan domain, Policy memeriksa otorisasi, Resource memformat JSON, dan controller tetap tipis."),
            ("O — Open/Closed", "PricingRuleInterface; PeakHourRule dan MemberDiscountRule dapat ditambah tanpa mengedit CalculateBookingPriceAction."),
            ("L — Liskov Substitution", "Semua pricing rule mengembalikan int, tidak memutasi context, dan tidak melempar exception untuk input valid."),
            ("I — Interface Segregation", "CancellationPolicyInterface hanya memiliki satu method; kontrak reschedule dipisahkan bila aturannya berbeda."),
            ("D — Dependency Inversion", "Action bergantung pada interface; implementasi konkret dipilih di BookingServiceProvider."),
        ],
        [Cm(4.2), Cm(12.3)],
    )

    doc.add_heading("Bukti Verifikasi", level=2)
    add_table(
        doc,
        ["Pemeriksaan", "Hasil", "Keterangan"],
        [
            ("php artisan route:list --path=api", "13 routes", "Auth (3), Rooms (3), Bookings (7) sesuai koleksi Postman"),
            ("php vendor/phpunit/phpunit/phpunit", "26/26 passed", "88 assertions (SQLite :memory:); mencakup ExampleTest, Auth, Room, Booking, Pricing, dan Slot tests"),
            ("php vendor/laravel/pint/builds/pint --test", "Lulus", "Pemeriksaan format kode tanpa pelanggaran"),
            ("MySQL Docker (coworking_booking_dev)", "Parsial", "Koneksi 127.0.0.1:3307 terverifikasi pada 14 Des; migrate/seed & Postman end-to-end belum dijalankan saat container offline"),
        ],
        [Cm(5.2), Cm(2.6), Cm(8.7)],
    )

    doc.add_heading("Backlog Lanjutan", level=2)
    add_bullets(doc, [
        "Jalankan php artisan migrate:fresh --seed pada coworking_booking_dev (127.0.0.1:3307) setelah container MySQL Docker aktif, lalu verifikasi koleksi Postman secara end-to-end.",
        "Untuk deployment PostgreSQL dengan konkurensi tinggi, tambahkan constraint EXCLUDE USING gist pada (room_id, tstzrange) sebagai proteksi level skema melengkapi lockForUpdate().",
    ])

    footer = section.footer.paragraphs[0]
    footer.text = "Laporan Kerja Harian — Hari 16 | Pembaruan Booking Engine: 15 Desember 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8.5)
        run.font.color.rgb = GREY

    doc.core_properties.title = "Jurnal Harian Hari 16"
    doc.core_properties.subject = "Refresh Backend Laravel 13, status Booking Engine, dan backlog implementasi"

    output = OUT_DIR / "Jurnal-Hari-16-11-Desember-2026.docx"
    doc.save(output)
    return output


def build_day18_docx():
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for name, size in (("Heading 1", 14), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = NAVY
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("JURNAL HARIAN — HARI 18")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = NAVY

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Coworking Booking Engine — Phase 0 (Auth Sanctum) & Phase 3 (Domain Layer)")
    run.italic = True
    run.font.size = Pt(11)
    run.font.color.rgb = GREY

    meta_rows = [
        ("Tanggal", "15 Desember 2026"),
        ("Materi", "Implementasi Phase 0 (Autentikasi Laravel Sanctum) dan Review/Penguatan Phase 3 (Domain Logic Booking Engine)"),
        ("Bukti Pengerjaan", "Gambar 1 (terlampir)"),
        ("Status", "Selesai"),
    ]

    meta = doc.add_table(rows=0, cols=2)
    meta.style = "Table Grid"
    for label, value in meta_rows:
        cells = meta.add_row().cells
        cells[0].text = ""
        label_run = cells[0].paragraphs[0].add_run(label)
        label_run.bold = True
        label_run.font.size = Pt(9.5)
        shade_cell(cells[0], "EEF3F9")
        cells[1].text = ""
        value_run = cells[1].paragraphs[0].add_run(value)
        value_run.font.size = Pt(9.5)

    for row in meta.rows:
        row.cells[0].width = Cm(4.0)
        row.cells[1].width = Cm(12.0)

    doc.add_heading("Catatan Pembelajaran", level=1)
    doc.add_paragraph(
        "Hari ini saya melanjutkan pengembangan Coworking Room Booking Engine dengan melengkapi Phase 0 "
        "(pembuatan autentikasi API menggunakan Laravel Sanctum dan wiring API) serta merapikan dan "
        "memperkuat lapisan domain pada Phase 3 agar aturan bisnis booking berjalan konsisten dan aman."
    )

    doc.add_heading("1. Phase 0 — Pembuatan Autentikasi Laravel Sanctum & Wiring API", level=2)
    add_bullets(doc, [
        "Memasang package laravel/sanctum (v4.5) serta mempublikasikan migrasi tabel personal_access_tokens "
        "untuk penyimpanan token autentikasi API.",
        "Menambahkan trait HasApiTokens serta kolom is_admin pada Model User (beserta migrasi, factory state "
        "member/admin, dan seeder user demo serta admin) untuk mendukung autentikasi bearer token dan "
        "pembatasan akses admin.",
        "Mengaktifkan routing API (routes/api.php) di bootstrap/app.php serta memetakan exception domain "
        "(SlotUnavailableException, CancellationNotAllowedException, BookingNotModifiableException) ke "
        "respons JSON HTTP 422.",
        "Menyediakan alur autentikasi API berbasis token (POST /api/login, GET /api/me, POST /api/logout) "
        "dengan proteksi middleware auth:sanctum pada endpoint yang membutuhkan sesi terautentikasi.",
    ])

    doc.add_heading("2. Phase 3 — Domain Layer Booking Engine (Secara Umum)", level=2)
    add_bullets(doc, [
        "Ketersediaan slot (CheckSlotAvailabilityAction & GetAvailableSlotsAction): memeriksa status aktif "
        "ruangan (is_active), jam operasional, batas jendela pemesanan di muka, serta mendeteksi bentrok "
        "jadwal terhadap booking yang belum dibatalkan.",
        "Kalkulasi harga modular (CalculateBookingPriceAction & PricingRuleInterface): menghitung tarif dasar "
        "berdasarkan durasi lalu menerapkan aturan harga secara berurutan (PeakHourRule dan MemberDiscountRule) "
        "sesuai prinsip Open/Closed tanpa mengubah logika inti.",
        "Alur siklus booking (CreateBookingAction, RescheduleBookingAction, CancelBookingAction, "
        "CompleteBookingAction): memisahkan setiap operasi bisnis ke class Action tersendiri dengan kebijakan "
        "pembatalan berbasis interface (CancellationPolicyInterface / StandardCancellationPolicy).",
        "Penguatan konkurensi: membungkus pemeriksaan ketersediaan dan penulisan data dalam DB::transaction "
        "dengan lockForUpdate() pada baris Room saat pembuatan dan penjadwalan ulang booking untuk mengurangi "
        "risiko double-booking.",
    ])

    doc.add_heading("Kesimpulan", level=2)
    doc.add_paragraph(
        "Fondasi autentikasi Sanctum pada Phase 0 dan arsitektur domain pada Phase 3 kini saling terhubung "
        "dengan pemisahan tanggung jawab yang jelas: autentikasi token menjaga akses endpoint, exception "
        "domain diterjemahkan rapi ke HTTP 422, dan seluruh aturan bisnis booking terpusat pada Action, "
        "Pricing Rule, dan Cancellation Policy yang mudah diuji."
    )

    placeholder = doc.add_paragraph()
    placeholder.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = placeholder.add_run("[ Sisipkan Gambar 1 di sini ]")
    run.italic = True
    run.font.color.rgb = GREY

    caption = doc.add_paragraph("Gambar 1. Dokumentasi pengerjaan Hari 18")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER

    footer = section.footer.paragraphs[0]
    footer.text = "Laporan Kerja Harian — Hari 18 | 15 Desember 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8.5)
        run.font.color.rgb = GREY

    doc.core_properties.title = "Jurnal Harian Hari 18"
    doc.core_properties.subject = "Coworking Booking Engine — Phase 0 (Auth Sanctum) & Phase 3 (Domain Layer)"

    output = OUT_DIR / "Jurnal-Hari-18-15-Desember-2026.docx"
    doc.save(output)
    return output


def build_day19_docx():
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for name, size in (("Heading 1", 14), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = NAVY
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("JURNAL HARIAN — HARI 19")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = NAVY

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Coworking Booking Engine — Logika CRUD Room & Booking, Auth/Security (Phase 6A–6B), & MySQL E2E")
    run.italic = True
    run.font.size = Pt(11)
    run.font.color.rgb = GREY

    meta_rows = [
        ("Tanggal", "16 Desember 2026"),
        ("Materi", "Implementasi Logika CRUD Room & Booking, Seeder Testing, Auth & Security (Phase 6A–6B), serta Verifikasi MySQL E2E"),
        ("Bukti Pengerjaan", "Gambar 1 (terlampir)"),
        ("Status", "Selesai"),
    ]

    meta = doc.add_table(rows=0, cols=2)
    meta.style = "Table Grid"
    for label, value in meta_rows:
        cells = meta.add_row().cells
        cells[0].text = ""
        label_run = cells[0].paragraphs[0].add_run(label)
        label_run.bold = True
        label_run.font.size = Pt(9.5)
        shade_cell(cells[0], "EEF3F9")
        cells[1].text = ""
        value_run = cells[1].paragraphs[0].add_run(value)
        value_run.font.size = Pt(9.5)

    for row in meta.rows:
        row.cells[0].width = Cm(4.0)
        row.cells[1].width = Cm(12.0)

    doc.add_heading("Catatan Pembelajaran", level=1)
    doc.add_paragraph(
        "Hari ini saya melengkapi logika CRUD pada Coworking Room Booking Engine (manajemen Room khusus admin "
        "serta pengujian alur CRUD Booking end-to-end), menambahkan seeder data demo yang idempotent, "
        "memperkuat autentikasi & keamanan API (Phase 6A–6B), serta memverifikasi seluruh endpoint terhadap MySQL Docker."
    )

    doc.add_heading("1. Logika CRUD Room & Booking (Phase 6B & Seeder Testing)", level=2)
    add_bullets(doc, [
        "Room CRUD khusus admin (RoomController, RoomPolicy, StoreRoomRequest, UpdateRoomRequest): mendukung "
        "Create (POST /api/rooms), Read (GET /api/rooms & /api/rooms/{room}), Update parsial (PATCH /api/rooms/{room} "
        "dengan validasi opens_at < closes_at), dan Delete (DELETE /api/rooms/{room}) yang mengembalikan HTTP 422 "
        "jika ruangan masih memiliki relasi booking.",
        "Alur CRUD Booking terverifikasi end-to-end: Create (POST /api/bookings dengan cek bentrok & harga otomatis), "
        "Read (GET /api/bookings, /upcoming, /{booking}), Update/Reschedule (PATCH /api/bookings/{booking} dengan "
        "self-ignore), serta transisi status Cancel & Complete sesuai BookingPolicy.",
        "Menambahkan BookingSeeder (6 skenario booking: confirmed, near-term late-cancel, peak-hour member, "
        "cancelled reusable, finished confirmed, dan completed) serta menjadikan DatabaseSeeder idempotent "
        "dengan updateOrCreate() untuk rooms, users, dan bookings.",
    ])

    doc.add_heading("2. Phase 6A — Auth & API Security Hardening", level=2)
    add_bullets(doc, [
        "Menambahkan endpoint POST /api/register melalui RegisterRequest dan AuthController::register() "
        "dengan penetapan is_member=false dan is_admin=false di sisi server agar mencegah privilege escalation.",
        "Menambahkan rate limiting bernama 'auth' di AppServiceProvider (maksimal 5 percobaan per menit "
        "per kombinasi email dan IP, respons HTTP 429) untuk melindungi POST /api/login dan POST /api/register.",
        "Menambahkan config/cors.php yang membatasi origin pada jalur api/* berdasarkan FRONTEND_URL di .env.",
    ])

    doc.add_heading("3. Verifikasi End-to-End MySQL Docker & Automated Tests", level=2)
    add_bullets(doc, [
        "Menjalankan 8 migrasi dan seeder pada database coworking_booking_dev (127.0.0.1:3307) serta "
        "memverifikasi 18/18 skenario HTTP API end-to-end (health, auth, rooms, available-slots, create, "
        "overlap 422, outside-hours 422, upcoming, reschedule, non-admin complete 403, cancel).",
        "Hasil verifikasi otomatis: 17 route API aktif, PHPUnit 33/33 passed (136 assertions), dan Pint --test lulus.",
    ])

    doc.add_heading("Kesimpulan", level=2)
    doc.add_paragraph(
        "Backend Coworking Room Booking Engine kini tidak hanya menyelesaikan seluruh alur booking inti "
        "(Phase 0–5) dan terverifikasi pada MySQL Docker, tetapi juga dilengkapi registrasi pengguna, "
        "proteksi rate limiting dan CORS, serta manajemen ruangan khusus admin dengan pengujian otomatis "
        "yang seluruhnya lulus tanpa regresi."
    )

    placeholder = doc.add_paragraph()
    placeholder.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = placeholder.add_run("[ Sisipkan Gambar 1 di sini ]")
    run.italic = True
    run.font.color.rgb = GREY

    caption = doc.add_paragraph("Gambar 1. Dokumentasi pengerjaan Hari 19")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER

    footer = section.footer.paragraphs[0]
    footer.text = "Laporan Kerja Harian — Hari 19 | 16 Desember 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8.5)
        run.font.color.rgb = GREY

    doc.core_properties.title = "Jurnal Harian Hari 19"
    doc.core_properties.subject = "Verifikasi MySQL E2E, Seeder Testing, Phase 6A (Auth & Security), dan Phase 6B (Admin Room CRUD)"

    output = OUT_DIR / "Jurnal-Hari-19-16-Desember-2026.docx"
    doc.save(output)
    return output


def build_day20_docx():
    doc = Document()
    black = RGBColor(0x00, 0x00, 0x00)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = black
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for name, size in (("Heading 1", 14), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = black
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("JURNAL HARIAN — HARI 20")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = black

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Coworking Booking Engine — Phase 6C (Pagination & Filtering), Phase 6D (Tests & Postman Sync), & Room Seeder")
    run.italic = True
    run.font.size = Pt(11)
    run.font.color.rgb = black

    meta_rows = [
        ("Tanggal", "22 Desember 2026"),
        ("Materi", "Implementasi Phase 6C (Pagination & Filtering), Phase 6D (Feature Tests & Postman Sync), dan RoomPaginationSeeder (30 Data Room)"),
        ("Bukti Pengerjaan", "Gambar 1 (terlampir)"),
        ("Status", "Selesai"),
    ]

    meta = doc.add_table(rows=0, cols=2)
    meta.style = "Table Grid"
    for label, value in meta_rows:
        cells = meta.add_row().cells
        cells[0].text = ""
        label_run = cells[0].paragraphs[0].add_run(label)
        label_run.bold = True
        label_run.font.size = Pt(9.5)
        label_run.font.color.rgb = black
        cells[1].text = ""
        value_run = cells[1].paragraphs[0].add_run(value)
        value_run.font.size = Pt(9.5)
        value_run.font.color.rgb = black

    for row in meta.rows:
        row.cells[0].width = Cm(4.0)
        row.cells[1].width = Cm(12.0)

    doc.add_heading("Catatan Pembelajaran", level=1)
    doc.add_paragraph(
        "Hari ini saya menyelesaikan Phase 6C dan Phase 6D pada Coworking Room Booking Engine "
        "berupa penambahan paginasi dan filter pada endpoint daftar ruangan serta booking, sinkronisasi "
        "koleksi Postman, pengujian otomatis Feature Tests, serta pembuatan seeder 30 data ruangan "
        "untuk kebutuhan pengujian paginasi dan filter."
    )

    doc.add_heading("1. Phase 6C — Pagination & Filtering API", level=2)
    add_bullets(doc, [
        "Memperbarui RoomController::index() agar mendukung query parameter min_capacity (integer >= 1), "
        "include_inactive (boolean, hanya aktif untuk user is_admin agar user biasa tidak dapat melihat "
        "ruangan non-aktif), dan per_page (1–100, default 15) dengan paginate()->withQueryString().",
        "Memperbarui BookingController::index() agar mendukung filter status menggunakan Rule::enum(BookingStatus::class) "
        "(mengembalikan HTTP 422 jika status tidak valid) serta paginasi per_page (1–100, default 15) "
        "yang tetap scoped ke user yang sedang login dengan eager-loading relasi room.",
    ])

    doc.add_heading("2. Phase 6D — Feature Tests & Postman Collection Sync", level=2)
    add_bullets(doc, [
        "Menambahkan Feature Tests pada RoomApiTest (test_rooms_index_supports_filtering_and_pagination) "
        "dan BookingApiTest (test_bookings_index_supports_status_filter_and_pagination) untuk memastikan "
        "filter, hak akses include_inactive admin vs non-admin, metadata paginasi, dan validasi status 422 berjalan benar.",
        "Menyelaraskan docs/api/coworking-booking.postman_collection.json dengan menambahkan endpoint "
        "POST /api/register, Admin Room CRUD (POST/PATCH/DELETE /api/rooms), serta query parameter opsional "
        "per_page, min_capacity, include_inactive, dan status.",
    ])

    doc.add_heading("3. Seeder Data Pengujian — RoomPaginationSeeder (30 Room)", level=2)
    add_bullets(doc, [
        "Membuat RoomPaginationSeeder yang bersifat idempotent (updateOrCreate) untuk menghasilkan 30 ruangan "
        "demo (Demo Room 01 s.d. Demo Room 30) dengan kapasitas bervariasi (2–30) serta kombinasi 25 ruangan "
        "aktif dan 5 ruangan non-aktif agar paginasi multi-halaman dan filter dapat diuji secara langsung.",
        "Hasil verifikasi: PHPUnit 36/36 passed (164 assertions) dan Pint --test lulus tanpa pelanggaran.",
    ])

    doc.add_heading("Kesimpulan", level=2)
    doc.add_paragraph(
        "Seluruh rangkaian Phase 6C dan 6D telah selesai dan terverifikasi. Endpoint daftar ruangan dan "
        "booking kini siap menangani data dalam jumlah besar melalui paginasi dan filter yang tervalidasi, "
        "kontrak Postman sudah selaras dengan implementasi terbaru, dan seeder 30 ruangan siap digunakan "
        "untuk pengujian manual maupun otomatis."
    )

    placeholder = doc.add_paragraph()
    placeholder.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = placeholder.add_run("[ Sisipkan Gambar 1 di sini ]")
    run.italic = True
    run.font.color.rgb = black

    caption = doc.add_paragraph("Gambar 1. Dokumentasi pengerjaan Hari 20")
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in caption.runs:
        run.font.color.rgb = black

    footer = section.footer.paragraphs[0]
    footer.text = "Laporan Kerja Harian — Hari 20 | 22 Desember 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8.5)
        run.font.color.rgb = black

    doc.core_properties.title = "Jurnal Harian Hari 20"
    doc.core_properties.subject = "Phase 6C (Pagination & Filtering), Phase 6D (Tests & Postman Sync), dan RoomPaginationSeeder"

    output = OUT_DIR / "Jurnal-Hari-20-22-Desember-2026.docx"
    doc.save(output)
    return output


HEADER_FILL = PatternFill("solid", fgColor=NAVY_HEX)
ALT_FILL = PatternFill("solid", fgColor="EEF3F9")
SUCCESS_FILL = PatternFill("solid", fgColor="E8F5E9")
THIN = Side(style="thin", color="B7C4D6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP_TOP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def style_header(cell):
    cell.fill = HEADER_FILL
    cell.font = Font(name="Calibri", size=10.5, bold=True, color="FFFFFF")
    cell.alignment = CENTER
    cell.border = BORDER


def style_body(cell, fill=None, center=False):
    cell.font = Font(name="Calibri", size=10)
    cell.alignment = CENTER if center else WRAP_TOP
    cell.border = BORDER
    if fill is not None:
        cell.fill = fill


def build_xlsx():
    wb = Workbook()

    log = wb.active
    log.title = "Log Mingguan"
    log.merge_cells("A1:G1")
    log["A1"] = "Log Pembelajaran Mingguan — Hari 12 s.d. 20"
    log["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    log["A1"].fill = HEADER_FILL
    log["A1"].alignment = Alignment(horizontal="left", vertical="center")
    log.row_dimensions[1].height = 30

    headers = ["No", "Hari", "Tanggal", "Materi", "Catatan Pembelajaran", "Bukti", "Status"]
    for index, header in enumerate(headers, start=1):
        style_header(log.cell(row=3, column=index, value=header))
    log.row_dimensions[3].height = 26

    rows = [
        (1, 12, "7 Des 2026", "Dynamic Permissions RBAC",
         "Migrasi Multi-Role menjadi User-Role-Permission; pivot permission_role composite primary key; "
         "relasi belongsToMany; helper hasPermission/hasAnyPermission; middleware CheckPermission; "
         "PostPolicy dan Gate; RbacTest 6/6 (22 assertions).",
         "Gambar", "Lulus"),
        (2, 13, "8 Des 2026", "Role Management API & Security",
         "Endpoint role dan penugasan permission dinamis (manage-roles); rate limit 5/menit (429); "
         "CORS hardening; sanitasi FormRequest anti-XSS; SecurityBestPracticesTest 10/10.",
         "Gambar", "Lulus"),
        (3, 14, "9 Des 2026", "Clean Backend Architecture",
         "API Resources dan whenLoaded (anti N+1); Service Layer RoleService; thin controller via "
         "constructor injection; zero regression 10/10 (40 assertions).",
         "Gambar", "Lulus"),
        (4, 15, "10 Des 2026", "Abstraction & Interface Contract",
         "Repository Pattern dan DIP: RoleRepositoryInterface, EloquentRoleRepository, binding "
         "AppServiceProvider; syncPermissions/syncUserRoles; unit test mock dan integration test.",
         "Gambar", "Lulus"),
        (5, 16, "11 Des 2026", "Refresh & Konsolidasi",
         "Refresh materi Hari 12–15 dan pemetaan alur request end-to-end; seluruh konsep terhubung tanpa "
         "regresi; praktik Booking Engine dicatat terpisah pada pembaruan 14 Desember.",
         "Gambar 1", "Lulus"),
        (6, 17, "14 Des 2026", "Coworking Booking Engine",
         "Commit c15edee menambahkan config/provider (parsial), schema/model/factory/seeder, request+DTO, "
         "serta domain actions dan pricing. Endpoint/API dan skenario booking test belum ada; "
         "PHPUnit 2/2 hanya ExampleTest, Pint lulus, koneksi MySQL Docker terverifikasi; migrasi belum dijalankan.",
         "Commit c15edee", "Berjalan"),
        (7, 18, "15 Des 2026", "Booking Engine — Phase 4 & 5",
         "Melengkapi Phase 0 (Sanctum v4.5, routes/api.php, mapping 422, users.is_admin), hardening concurrency "
         "(lockForUpdate pada Room & guard is_active), Phase 4 (Resources, BookingPolicy, Auth/Room/Booking "
         "controllers, 13 route API), serta Phase 5 (AuthApiTest, RoomApiTest, BookingApiTest, "
         "PricingRulesTest, AvailableSlotsTest). PHPUnit 26/26 (88 assertions) dan Pint lulus.",
         "PHPUnit 26/26", "Lulus"),
        (8, 19, "16 Des 2026", "CRUD Room & Booking, Security, & MySQL E2E",
         "Melengkapi logika CRUD Room khusus admin (RoomPolicy, Store/UpdateRoomRequest, POST/PATCH/DELETE "
         "/api/rooms dengan proteksi 422 jika ada booking), verifikasi CRUD Booking E2E (18/18 HTTP di MySQL "
         "coworking_booking_dev), BookingSeeder & idempotent DatabaseSeeder, serta Phase 6A (POST /api/register, "
         "rate limiter auth 5/menit 429, config/cors.php). 17 route API, PHPUnit 33/33 (136 assertions), Pint lulus.",
         "PHPUnit 33/33", "Lulus"),
        (9, 20, "22 Des 2026", "Phase 6C–6D & RoomPaginationSeeder",
         "Implementasi Phase 6C (paginasi & filter min_capacity/include_inactive/per_page pada GET /api/rooms "
         "dan status/per_page pada GET /api/bookings), Phase 6D (Feature tests pagination/filtering dan sinkronisasi "
         "koleksi Postman), serta RoomPaginationSeeder (30 room idempotent: 25 aktif, 5 non-aktif). "
         "PHPUnit 36/36 (164 assertions) dan Pint lulus.",
         "PHPUnit 36/36", "Lulus"),
    ]

    for row_index, values in enumerate(rows, start=4):
        fill = ALT_FILL if row_index % 2 == 0 else None
        for column_index, value in enumerate(values, start=1):
            cell = log.cell(row=row_index, column=column_index, value=value)
            style_body(cell, fill=fill, center=column_index in (1, 2, 3, 6, 7))
        status_cell = log.cell(row=row_index, column=7)
        if values[6] == "Lulus":
            status_cell.fill = SUCCESS_FILL
            status_cell.font = Font(name="Calibri", size=10, bold=True, color="1B5E20")
        else:
            status_cell.fill = PatternFill("solid", fgColor="FFF2CC")
            status_cell.font = Font(name="Calibri", size=10, bold=True, color="7F6000")
        log.row_dimensions[row_index].height = 88

    widths = {"A": 6, "B": 6, "C": 14, "D": 30, "E": 80, "F": 12, "G": 10}
    for column, width in widths.items():
        log.column_dimensions[column].width = width

    log.freeze_panes = "A4"
    log.auto_filter.ref = f"A3:G{3 + len(rows)}"

    summary = wb.create_sheet("Ringkasan")
    summary.merge_cells("A1:B1")
    summary["A1"] = "Ringkasan Pembelajaran — Hari 16"
    summary["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    summary["A1"].fill = HEADER_FILL
    summary["A1"].alignment = Alignment(horizontal="left", vertical="center")
    summary.row_dimensions[1].height = 30

    style_header(summary["A3"])
    summary["A3"] = "Kegiatan"
    style_header(summary["B3"])
    summary["B3"] = "Catatan Pembelajaran"

    summary["A4"] = "Memperkuat materi pembelajaran selama 1 minggu ini"
    summary["A4"].font = Font(name="Calibri", size=10, bold=True)
    summary["A4"].alignment = WRAP_TOP
    summary["A4"].border = BORDER
    summary["A4"].fill = ALT_FILL

    summary["B4"] = (
        "Hari ini saya melakukan refresh dan konsolidasi materi pengembangan Backend Laravel 13 yang "
        "telah dipelajari dari Hari 12 hingga Hari 15 untuk memastikan seluruh konsep keamanan, "
        "arsitektur bersih, dan kontrak abstraksi terpetakan utuh: Dynamic Permissions RBAC, Role "
        "Management API & Security, Clean Backend Architecture, serta Repository Pattern & DIP, dengan "
        "hasil RbacTest 6/6 (22 assertions), SecurityBestPracticesTest 10/10, dan zero regression "
        "10/10 (40 assertions)."
    )
    summary["B4"].font = Font(name="Calibri", size=10)
    summary["B4"].alignment = WRAP_TOP
    summary["B4"].border = BORDER
    summary.row_dimensions[4].height = 120

    summary.merge_cells("A6:B6")
    summary["A6"] = "Metrik Pengujian"
    summary["A6"].font = Font(name="Calibri", size=11, bold=True, color=NAVY_HEX)
    summary["A6"].alignment = Alignment(horizontal="left", vertical="center")

    style_header(summary["A7"])
    summary["A7"] = "Ujian"
    style_header(summary["B7"])
    summary["B7"] = "Hasil"

    metrics = [
        ("RbacTest", "6/6 passed — 22 assertions"),
        ("SecurityBestPracticesTest", "10/10 passed"),
        ("Clean architecture regression", "10/10 passed — 40 assertions"),
        ("Booking Engine automated tests", "36/36 passed — 164 assertions (SQLite :memory:; Auth, Register/Throttle, Room CRUD, Pagination/Filter, Booking, Pricing, Slot, Seeder tests)"),
        ("API routes registered", "17 routes under /api (Auth, Rooms + Admin CRUD, Bookings)"),
        ("Pint style check", "Passed"),
        ("Docker MySQL E2E", "Passed — 8 migrations, seeders, and 18/18 HTTP checks on coworking_booking_dev (127.0.0.1:3307)"),
    ]

    for offset, (name, result) in enumerate(metrics, start=8):
        summary.cell(row=offset, column=1, value=name)
        summary.cell(row=offset, column=2, value=result)
        for column in (1, 2):
            style_body(summary.cell(row=offset, column=column), fill=ALT_FILL if offset % 2 == 0 else None)

    summary.column_dimensions["A"].width = 36
    summary.column_dimensions["B"].width = 95

    practice = wb.create_sheet("Praktik Booking")
    practice.merge_cells("A1:C1")
    practice["A1"] = "Booking Engine — Status Repository (15 Desember 2026)"
    practice["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    practice["A1"].fill = HEADER_FILL
    practice["A1"].alignment = Alignment(horizontal="left", vertical="center")
    practice.row_dimensions[1].height = 30

    for index, header in enumerate(["Phase/Area", "Status & Implementasi", "Next step / Catatan"], start=1):
        style_header(practice.cell(row=3, column=index, value=header))

    practice_rows = [
        ("Phase 0 — konfigurasi", "Selesai: config/booking.php, BookingServiceProvider, routes/api.php, dan mapping 422 di bootstrap/app.php.", "Semua exception domain terpetakan ke respons JSON 422."),
        ("Phase 0 — autentikasi", "Selesai: laravel/sanctum v4.5.0, HasApiTokens, migrasi personal_access_tokens, users.is_admin.", "Endpoint /api/login, /api/me, dan /api/logout aktif dengan bearer token."),
        ("Phase 1 — schema/model", "Selesai: rooms, bookings, users.is_member, users.is_admin; enum, relasi, factories, dan seeder.", "Seeder berisi 3 room, test@example.com, dan admin@example.com."),
        ("Phase 2 — input", "Selesai: tiga FormRequest dan DTO BookingData, RescheduleData, PricingContext.", "Terhubung penuh ke RoomController dan BookingController."),
        ("Phase 3 — domain", "Selesai: availability (termasuk guard is_active), pricing, create/cancel/reschedule/complete, dan slot actions.", "Dilengkapi transaction + lockForUpdate pada baris Room."),
        ("Phase 4 — HTTP", "Selesai: RoomResource, BookingResource, AvailableSlotResource, BookingPolicy, 3 API controller, 13 route.", "Selaras dengan kontrak koleksi Postman."),
        ("Phase 5 — tests", "Selesai: AuthApiTest, RoomApiTest, BookingApiTest, PricingRulesTest, AvailableSlotsTest.", "PHPUnit 26/26 passed (88 assertions) pada SQLite :memory:."),
        ("Database Docker", "Selesai: 8 migrasi + DatabaseSeeder/AuthUserSeeder berjalan di coworking_booking_dev (127.0.0.1:3307).", "18/18 skenario HTTP API lulus end-to-end terhadap MySQL Docker; bookingin_dev tidak disentuh."),
        ("Concurrency", "Selesai (App Lock): lockForUpdate() pada Room di CreateBookingAction & RescheduleBookingAction.", "SQLite mengabaikan lockForUpdate(); untuk Postgres tambahkan constraint EXCLUDE USING gist."),
        ("Quality", "Lulus: PHPUnit 26/26 (88 assertions) dan Pint --test lulus.", "Verifikasi MySQL end-to-end tersisa sebagai langkah operasional."),
    ]

    for row_index, values in enumerate(practice_rows, start=4):
        fill = ALT_FILL if row_index % 2 == 0 else None
        for column_index, value in enumerate(values, start=1):
            cell = practice.cell(row=row_index, column=column_index, value=value)
            style_body(cell, fill=fill)
        practice.row_dimensions[row_index].height = 54

    for column, width in {"A": 25, "B": 68, "C": 64}.items():
        practice.column_dimensions[column].width = width

    practice.freeze_panes = "A4"

    backlog = wb.create_sheet("Backlog Booking")
    backlog.merge_cells("A1:D1")
    backlog["A1"] = "Backlog Coworking Booking Engine — diperbarui 22 Desember 2026"
    backlog["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    backlog["A1"].fill = HEADER_FILL
    backlog["A1"].alignment = Alignment(horizontal="left", vertical="center")
    backlog.row_dimensions[1].height = 30

    backlog_headers = ["Phase", "Backlog item", "Status", "Next step / acceptance"]
    for index, header in enumerate(backlog_headers, start=1):
        style_header(backlog.cell(row=3, column=index, value=header))

    backlog_rows = [
        ("0", "API routing dan exception mapping", "Selesai", "routes/api.php aktif di bootstrap/app.php; SlotUnavailable, CancellationNotAllowed, dan BookingNotModifiable dipetakan ke HTTP 422."),
        ("0", "Autentikasi Sanctum & admin role", "Selesai", "laravel/sanctum v4.5.0 terpasang; HasApiTokens aktif; migrasi personal_access_tokens & users.is_admin ditambahkan."),
        ("0", "Koneksi MySQL Docker", "Terhubung", "Database coworking_booking_dev dan user aplikasi terbatas dikonfigurasi di 127.0.0.1:3307 pada .env lokal."),
        ("1", "Schema, model, factories, seeder, membership", "Selesai", "Sudah ada di commit c15edee dan dilengkapi seeder admin@example.com serta state factory member()/admin()."),
        ("2", "FormRequest dan DTO", "Selesai", "Sudah ada dan tersambung penuh dari RoomController serta BookingController."),
        ("3", "Availability, pricing, booking actions, cancellation policy", "Selesai", "Domain actions terverifikasi melalui unit & feature tests; CheckSlotAvailabilityAction kini menolak room non-aktif."),
        ("3", "Pencegahan race condition", "Selesai (App Lock)", "CreateBookingAction & RescheduleBookingAction mengunci baris Room via lockForUpdate() dalam transaksi; untuk Postgres tambahkan EXCLUDE USING gist."),
        ("4", "Booking/Room controllers, resources, policy, routes", "Selesai", "13 route API, Resources, BookingPolicy, dan Auth/Room/Booking controllers aktif sesuai kontrak Postman."),
        ("5", "Feature tests dan unit tests", "Selesai", "26/26 tests passed (88 assertions): auth, rooms/slots, create, overlap, adjacent, cancel/reuse, reschedule self-ignore, notice window, ownership, admin guard, upcoming list, pricing, slot boundaries."),
        ("5", "Verifikasi MySQL end-to-end", "Selesai", "8 migrasi + seeder (3 rooms, 3 users) dan 18/18 pengecekan HTTP end-to-end lulus terhadap coworking_booking_dev di 127.0.0.1:3307."),
        ("5", "Quality gate", "Selesai", "PHPUnit 36/36 (164 assertions) dan vendor/laravel/pint --test lulus."),
        ("6A", "Auth & API Security Hardening", "Selesai", "POST /api/register, rate limiter auth (5/menit -> 429) pada login/register, dan config/cors.php."),
        ("6B", "Admin Room Management CRUD", "Selesai", "RoomPolicy (admin-only), StoreRoomRequest/UpdateRoomRequest, POST/PATCH/DELETE /api/rooms (422 jika ada booking)."),
        ("6C", "Pagination & Filtering", "Selesai", "GET /api/rooms (?min_capacity, ?include_inactive khusus admin, ?per_page) dan GET /api/bookings (?status, ?per_page) dengan withQueryString()."),
        ("6D", "Tests, Postman Sync, & RoomPaginationSeeder", "Selesai", "Feature tests pagination/filtering, sinkronisasi koleksi Postman (register, admin room CRUD, query params), dan RoomPaginationSeeder (30 room idempotent)."),
    ]

    for row_index, values in enumerate(backlog_rows, start=4):
        fill = ALT_FILL if row_index % 2 == 0 else None
        for column_index, value in enumerate(values, start=1):
            cell = backlog.cell(row=row_index, column=column_index, value=value)
            style_body(cell, fill=fill, center=column_index in (1, 3))
        backlog.row_dimensions[row_index].height = 46

    for column, width in {"A": 12, "B": 48, "C": 22, "D": 84}.items():
        backlog.column_dimensions[column].width = width
    backlog.freeze_panes = "A4"
    backlog.auto_filter.ref = f"A3:D{3 + len(backlog_rows)}"

    output = OUT_DIR / "Log-Pembelajaran-Hari-12-20.xlsx"
    wb.save(output)
    return output


if __name__ == "__main__":
    docx_path = build_docx()
    day18_docx_path = build_day18_docx()
    day19_docx_path = build_day19_docx()
    day20_docx_path = build_day20_docx()
    xlsx_path = build_xlsx()
    print(f"DOCX: {docx_path}")
    print(f"DOCX_DAY18: {day18_docx_path}")
    print(f"DOCX_DAY19: {day19_docx_path}")
    print(f"DOCX_DAY20: {day20_docx_path}")
    print(f"XLSX: {xlsx_path}")
