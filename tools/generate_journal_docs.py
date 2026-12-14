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

    doc.add_heading("Lampiran Praktik — Booking Engine Phase 1–3 (14 Desember 2026)", level=1)
    doc.add_paragraph(
        "Selain refresh materi, saya mengimplementasikan fondasi Coworking Room Booking Engine untuk "
        "mempraktikkan SOLID secara langsung: pemisahan schema, input boundary, domain action, dan "
        "komposisi dependency."
    )

    doc.add_heading("Cakupan Implementasi", level=2)
    add_bullets(doc, [
        "Skema database: rooms (kapasitas, tarif per jam dalam cents, jam operasional, status aktif) dan "
        "bookings (foreign key room/user dengan restrictOnDelete, status enum, total_price_cents, index overlap).",
        "Enum BookingStatus: confirmed, cancelled, completed; model Room, Booking, dan User dengan cast "
        "immutable_datetime serta relasi yang saling melengkapi.",
        "Input boundary: FormRequest untuk validasi bentuk request dan readonly DTO (BookingData, "
        "RescheduleData, PricingContext) agar data bertipe dan tidak dapat dimutasi.",
        "Actions: CheckSlotAvailabilityAction, CalculateBookingPriceAction, CreateBookingAction, "
        "CancelBookingAction, RescheduleBookingAction, CompleteBookingAction, dan GetAvailableSlotsAction.",
        "Open/Closed: PricingRuleInterface dengan PeakHourRule dan MemberDiscountRule; aturan baru cukup "
        "ditambahkan dan didaftarkan tanpa mengubah algoritma harga.",
        "Interface Segregation dan Dependency Inversion: CancellationPolicyInterface satu method dengan "
        "StandardCancellationPolicy, dihubungkan melalui BookingServiceProvider.",
    ])

    doc.add_heading("Pemetaan SOLID", level=2)
    add_table(
        doc,
        ["Prinsip", "Implementasi"],
        [
            ("S — Single Responsibility", "FormRequest memvalidasi bentuk, DTO membawa data, Action menjalankan aturan domain, Resource menyusun respons."),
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
            ("php artisan migrate:fresh --seed", "Lulus", "Schema dan seeder berjalan bersih"),
            ("Smoke check Phase 1–3", "12/12", "Create, overlap, adjacent, peak, member, cancel, reuse, late cancel, reschedule, slots"),
            ("vendor/bin/pint --test", "Lulus", "Gaya kode konsisten"),
        ],
        [Cm(8.0), Cm(2.8), Cm(5.7)],
    )

    doc.add_heading("Rencana Lanjutan", level=2)
    add_bullets(doc, [
        "Phase 4: routes/api.php, controller tipis, API Resources, BookingPolicy, exception mapping, dan autentikasi Sanctum.",
        "Phase 5: feature test endpoint dan unit test pricing/availability, lalu rekonsiliasi Postman collection dengan route:list.",
    ])

    footer = section.footer.paragraphs[0]
    footer.text = "Laporan Kerja Harian — Hari 16 | 11 Desember 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8.5)
        run.font.color.rgb = GREY

    doc.core_properties.title = "Jurnal Harian Hari 16"
    doc.core_properties.subject = "Refresh Backend Laravel 13 dan praktik Booking Engine Phase 1-3"

    output = OUT_DIR / "Jurnal-Hari-16-11-Desember-2026.docx"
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
    log["A1"] = "Log Pembelajaran Mingguan — Hari 12 s.d. 16"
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
         "regresi; dilengkapi praktik Booking Engine Phase 1–3 (12/12 smoke check, Pint pass).",
         "Gambar 1", "Lulus"),
    ]

    for row_index, values in enumerate(rows, start=4):
        fill = ALT_FILL if row_index % 2 == 0 else None
        for column_index, value in enumerate(values, start=1):
            cell = log.cell(row=row_index, column=column_index, value=value)
            style_body(cell, fill=fill, center=column_index in (1, 2, 3, 6, 7))
        status_cell = log.cell(row=row_index, column=7)
        status_cell.fill = SUCCESS_FILL
        status_cell.font = Font(name="Calibri", size=10, bold=True, color="1B5E20")
        log.row_dimensions[row_index].height = 76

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
        ("Booking Engine smoke (Phase 1–3)", "12/12 passed"),
        ("Pint style check", "Passed"),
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
    practice["A1"] = "Praktik Booking Engine — Phase 1–3 (14 Desember 2026)"
    practice["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    practice["A1"].fill = HEADER_FILL
    practice["A1"].alignment = Alignment(horizontal="left", vertical="center")
    practice.row_dimensions[1].height = 30

    for index, header in enumerate(["Kategori", "Implementasi", "Tujuan"], start=1):
        style_header(practice.cell(row=3, column=index, value=header))

    practice_rows = [
        ("Skema Database", "rooms, bookings, users.is_member (FK restrict, index overlap)", "Menjaga integritas data dan histori booking"),
        ("Enum Status", "BookingStatus: confirmed, cancelled, completed", "Menghindari magic string dan transisi status liar"),
        ("Model & Relasi", "Room, Booking, User; cast immutable_datetime", "Representasi state tanpa logika bisnis"),
        ("Input Boundary", "StoreBookingRequest, RescheduleBookingRequest, DTO readonly", "Validasi bentuk request dan data bertipe"),
        ("Availability", "CheckSlotAvailabilityAction (jam operasional, booking window, overlap, ignore self)", "Satu aturan reusable untuk create dan reschedule"),
        ("Pricing OCP", "PricingRuleInterface + PeakHourRule + MemberDiscountRule", "Rule baru tanpa mengubah algoritma harga"),
        ("Price Engine", "CalculateBookingPriceAction dengan integer cents", "Uang presisi dan komposisi aturan berurutan"),
        ("Create", "CreateBookingAction + SlotUnavailableException + transaction", "Orkestrasi atomic dengan error domain"),
        ("Cancel", "CancelBookingAction + CancellationPolicyInterface", "Kebijakan pembatalan terpisah dari HTTP"),
        ("Reschedule", "RescheduleBookingAction (ignoreBookingId, recalculate price)", "Perubahan jadwal yang konsisten"),
        ("Complete", "CompleteBookingAction", "Transisi status eksplisit dan terlindungi"),
        ("Slots", "GetAvailableSlotsAction", "Slot tersedia dihitung dari aturan yang sama"),
        ("Dependency Inversion", "BookingServiceProvider (interface binding, ordered rules)", "Composition root; implementasi mudah diganti"),
        ("Verifikasi", "migrate:fresh --seed; 12/12 smoke check; Pint pass", "Bukti kestabilan Phase 1–3"),
    ]

    for row_index, values in enumerate(practice_rows, start=4):
        fill = ALT_FILL if row_index % 2 == 0 else None
        for column_index, value in enumerate(values, start=1):
            cell = practice.cell(row=row_index, column=column_index, value=value)
            style_body(cell, fill=fill)
        practice.row_dimensions[row_index].height = 42

    for column, width in {"A": 24, "B": 62, "C": 52}.items():
        practice.column_dimensions[column].width = width

    practice.freeze_panes = "A4"

    output = OUT_DIR / "Log-Pembelajaran-Hari-12-16.xlsx"
    wb.save(output)
    return output


if __name__ == "__main__":
    docx_path = build_docx()
    xlsx_path = build_xlsx()
    print(f"DOCX: {docx_path}")
    print(f"XLSX: {xlsx_path}")
