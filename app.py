import io
import zipfile
from PIL import Image
import pymupdf  # Untuk convert PDF ke Gambar
from pypdf import PdfReader, PdfWriter
import streamlit as st

st.set_page_config(
    page_title="FileTools Pro - Gambar & PDF", page_icon="🛠️", layout="wide"
)

# --- SISTEM KUNCI PASSWORD ---
if "auth_filetools" not in st.session_state:
    st.session_state["auth_filetools"] = False

if not st.session_state["auth_filetools"]:
    st.title("🔒 FileTools Pro Terkunci")
    st.write("Masukkan password untuk menggunakan tools gambar & PDF.")

    with st.form("login_tools"):
        pwd = st.text_input("Password", type="password")
        if st.form_submit_button("Buka Aplikasi"):
            # Ambil password dari Secrets, jika belum diset default-nya "12345"
            password_benar = st.secrets.get("app_password", "12345")
            if pwd == password_benar:
                st.session_state["auth_filetools"] = True
                st.rerun()
            else:
                st.error("❌ Password salah!")
    st.stop()

# --- HEADER & TOMBOL LOGOUT ---
col_head1, col_head2 = st.columns([5, 1])
with col_head1:
    st.title("🛠️ FileTools Pro: Konverter Gambar & PDF")
with col_head2:
    st.write("")
    if st.button("🚪 Kunci Web", use_container_width=True):
        st.session_state["auth_filetools"] = False
        st.rerun()

# --- 4 TAB FITUR UTAMA ---
tab1, tab2, tab3, tab4 = st.tabs([
    "🖼️ Convert & Compress 1 Gambar",
    "🗂️ Batch Gambar (ZIP)",
    "🔄 Gambar ↔ PDF (Bolak-Balik)",
    "📄 Gabung, Compress & Potong PDF",
])

# ==========================================
# TAB 1: CONVERT & COMPRESS 1 GAMBAR
# ==========================================
with tab1:
    st.caption(
        "Ubah format bebas bolak-balik (JPG ↔ PNG ↔ WEBP) sekaligus kompres ukuran."
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        fmt1 = st.selectbox("Ubah Format Ke:", ["JPEG", "WEBP", "PNG"], key="f1")
    with c2:
        qual1 = st.slider("Kualitas (%):", 10, 95, 75, key="q1")
    with c3:
        scale1 = st.slider("Skala Resolusi (%):", 10, 100, 100, key="s1")

    up1 = st.file_uploader(
        "Upload 1 gambar (JPG, PNG, WEBP)",
        type=["jpg", "jpeg", "png", "webp"],
        key="u1",
    )

    if up1:
        asli_kb = up1.size / 1024
        img_asli = Image.open(up1)
        img_baru = (
            img_asli.resize((
                int(img_asli.width * scale1 / 100),
                int(img_asli.height * scale1 / 100),
            ))
            if scale1 < 100
            else img_asli.copy()
        )

        if fmt1 == "JPEG" and img_baru.mode in ("RGBA", "P"):
            img_baru = img_baru.convert("RGB")

        buf = io.BytesIO()
        if fmt1 == "PNG":
            img_baru.save(buf, format="PNG", optimize=True)
        else:
            img_baru.save(buf, format=fmt1, quality=qual1, optimize=True)

        hasil_bytes = buf.getvalue()
        baru_kb = len(hasil_bytes) / 1024
        hemat = ((asli_kb - baru_kb) / asli_kb) * 100

        col_a, col_b = st.columns(2)
        with col_a:
            st.image(img_asli, caption="Sebelum", use_container_width=True)
            st.info(f"Asli: **{asli_kb:.1f} KB** ({up1.type})")
        with col_b:
            st.image(img_baru, caption="Sesudah", use_container_width=True)
            st.success(
                f"Baru: **{baru_kb:.1f} KB** ({fmt1}) | Selisih: **{hemat:.1f}%**"
            )

        nama_out = f"{up1.name.rsplit('.', 1)[0]}_converted.{fmt1.lower()}"
        st.download_button(
            f"⬇️ Download {nama_out}",
            hasil_bytes,
            nama_out,
            f"image/{fmt1.lower()}",
            use_container_width=True,
        )

# ==========================================
# TAB 2: BATCH BANYAK GAMBAR (ZIP)
# ==========================================
with tab2:
    st.caption(
        "Convert & kompres puluhan gambar sekaligus menjadi 1 file ZIP."
    )
    bc1, bc2, bc3 = st.columns(3)
    with bc1:
        fmt2 = st.selectbox(
            "Ubah Semua Ke:", ["JPEG", "WEBP", "PNG"], key="f2"
        )
    with bc2:
        qual2 = st.slider("Kualitas (%):", 10, 95, 75, key="q2")
    with bc3:
        scale2 = st.slider("Skala Resolusi (%):", 10, 100, 100, key="s2")

    up2 = st.file_uploader(
        "Pilih banyak gambar sekaligus",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="u2",
    )

    if up2:
        total_asli = sum(f.size for f in up2) / 1024
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in up2:
                img = Image.open(f)
                if scale2 < 100:
                    img = img.resize((
                        int(img.width * scale2 / 100),
                        int(img.height * scale2 / 100),
                    ))
                if fmt2 == "JPEG" and img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")

                ibuf = io.BytesIO()
                if fmt2 == "PNG":
                    img.save(ibuf, format="PNG", optimize=True)
                else:
                    img.save(ibuf, format=fmt2, quality=qual2, optimize=True)
                zf.writestr(
                    f"{f.name.rsplit('.', 1)[0]}.{fmt2.lower()}", ibuf.getvalue()
                )

        zip_bytes = zip_buf.getvalue()
        st.success(
            f"✅ **{len(up2)} gambar** selesai diubah ke **{fmt2}**! Total ZIP: **{len(zip_bytes)/1024:.1f} KB**"
        )
        st.download_button(
            "📦 Download Semua (.ZIP)",
            zip_bytes,
            "batch_gambar.zip",
            "application/zip",
            use_container_width=True,
        )

# ==========================================
# TAB 3: GAMBAR <-> PDF (BOLAK-BALIK)
# ==========================================
with tab3:
    arah = st.radio(
        "Pilih Arah Konversi:",
        [
            "🖼️ Gambar (JPG/PNG/WEBP) ➡️ PDF",
            "📄 PDF ➡️ Gambar (JPG/PNG ZIP)",
        ],
        horizontal=True,
    )

    if arah == "🖼️ Gambar (JPG/PNG/WEBP) ➡️ PDF":
        imgs_to_pdf = st.file_uploader(
            "Upload 1 atau banyak gambar untuk dijadikan 1 file PDF",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            key="img2pdf",
        )
        if imgs_to_pdf:
            if st.button("🚀 Ubah Jadi PDF Sekarang"):
                list_rgb = []
                for file_img in imgs_to_pdf:
                    im = Image.open(file_img).convert("RGB")
                    list_rgb.append(im)

                pdf_out = io.BytesIO()
                list_rgb[0].save(
                    pdf_out,
                    format="PDF",
                    save_all=True,
                    append_images=list_rgb[1:],
                )
                st.success(
                    f"Berhasil membuat PDF berisi **{len(list_rgb)} halaman**!"
                )
                st.download_button(
                    "⬇️ Download File PDF",
                    pdf_out.getvalue(),
                    "gambar_ke_pdf.pdf",
                    "application/pdf",
                    use_container_width=True,
                )

    else:
        pdf_to_img = st.file_uploader(
            "Upload 1 file PDF untuk diekstrak setiap halamannya menjadi gambar",
            type=["pdf"],
            key="pdf2img",
        )
        fmt_ekstrak = st.selectbox(
            "Format Gambar Output:", ["JPEG", "PNG"], key="fmt_ex"
        )
        if pdf_to_img:
            if st.button("🚀 Ekstrak PDF Jadi Gambar"):
                doc = pymupdf.open(stream=pdf_to_img.read(), filetype="pdf")
                zip_img_buf = io.BytesIO()
                with zipfile.ZipFile(
                    zip_img_buf, "w", zipfile.ZIP_DEFLATED
                ) as zf:
                    for i, page in enumerate(doc):
                        pix = page.get_pixmap(dpi=150)
                        img_data = pix.tobytes(fmt_ekstrak.lower())
                        zf.writestr(
                            f"halaman_{i+1}.{fmt_ekstrak.lower()}", img_data
                        )

                st.success(
                    f"Berhasil mengekstrak **{len(doc)} halaman** menjadi {fmt_ekstrak}!"
                )
                st.download_button(
                    "📦 Download Semua Halaman (.ZIP)",
                    zip_img_buf.getvalue(),
                    "pdf_ke_gambar.zip",
                    "application/zip",
                    use_container_width=True,
                )

# ==========================================
# TAB 4: GABUNG, COMPRESS & HAPUS HALAMAN PDF
# ==========================================
with tab4:
    aksi_pdf = st.radio(
        "Pilih Alat PDF:",
        [
            "🔗 Gabung Banyak PDF",
            "🗜️ Compress Ukuran PDF",
            "✂️ Hapus Halaman Tertentu",
        ],
        horizontal=True,
    )

    if aksi_pdf == "🔗 Gabung Banyak PDF":
        pdfs = st.file_uploader(
            "Upload minimal 2 file PDF",
            type=["pdf"],
            accept_multiple_files=True,
            key="merge_pdf",
        )
        if pdfs and len(pdfs) >= 2 and st.button("🚀 Gabungkan PDF"):
            writer = PdfWriter()
            for p in pdfs:
                writer.append(p)
            out = io.BytesIO()
            writer.write(out)
            st.download_button(
                "⬇️ Download PDF Gabungan",
                out.getvalue(),
                "pdf_gabungan.pdf",
                "application/pdf",
                use_container_width=True,
            )

    elif aksi_pdf == "🗜️ Compress Ukuran PDF":
        p_comp = st.file_uploader(
            "Upload 1 file PDF", type=["pdf"], key="comp_pdf"
        )
        if p_comp:
            awal_kb = p_comp.size / 1024
            reader = PdfReader(p_comp)
            writer = PdfWriter()
            for page in reader.pages:
