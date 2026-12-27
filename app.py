import io
import zipfile
from PIL import Image, ImageEnhance
import pymupdf
from pypdf import PdfReader, PdfWriter
import qrcode
import streamlit as st

st.set_page_config(page_title="FileTools Pro", page_icon="🛠️", layout="wide")

if "auth_filetools" not in st.session_state:
    st.session_state["auth_filetools"] = False

if not st.session_state["auth_filetools"]:
    st.title("🔒 FileTools Pro Terkunci")
    st.write("Masukkan password untuk menggunakan tools gambar, PDF & QR.")
    with st.form("login_tools"):
        pwd = st.text_input("Password", type="password")
        if st.form_submit_button("Buka Aplikasi"):
            if pwd == st.secrets.get("app_password", "12345"):
                st.session_state["auth_filetools"] = True
                st.rerun()
            else:
                st.error("❌ Password salah!")
    st.stop()

# --- INISIALISASI NILAI SLIDER TAB 1 ---
if "q1" not in st.session_state:
    st.session_state.update(
        {"q1": 80, "s1": 100, "tajam1": 1.0, "cerah1": 1.0, "kontras1": 1.0}
    )

col_h1, col_h2 = st.columns([5, 1])
with col_h1:
    st.title("🛠️ FileTools Pro: Konverter Gambar, PDF & QR")
with col_h2:
    st.write("")
    if st.button("🚪 Kunci Web", use_container_width=True):
        st.session_state["auth_filetools"] = False
        st.rerun()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🖼️ Edit, Pertajam & Compress 1 Gambar",
    "🗂️ Batch Gambar (ZIP)",
    "🔄 Gambar ↔ PDF",
    "📄 Kelola PDF",
    "📱 QR Code Generator",
])

with tab1:
    st.caption(
        "Pilih tombol Preset 1-Klik di bawah atau geser slider secara manual sesuai selera."
    )

    # --- TOMBOL PRESET CEPAT ---
    p1, p2, p3 = st.columns(3)
    if p1.button(
        "✨ Preset: Auto HD (Foto Jernih)", use_container_width=True
    ):
        st.session_state.update({
            "q1": 95,
            "s1": 100,
            "tajam1": 1.6,
            "cerah1": 1.02,
            "kontras1": 1.12,
        })
        st.rerun()

    if p2.button(
        "📄 Preset: Scan Dokumen Jernih", use_container_width=True
    ):
        st.session_state.update({
            "q1": 95,
            "s1": 100,
            "tajam1": 2.2,
            "cerah1": 1.05,
            "kontras1": 1.25,
        })
        st.rerun()

    if p3.button("🔄 Reset ke Normal (1.0)", use_container_width=True):
        st.session_state.update({
            "q1": 80,
            "s1": 100,
            "tajam1": 1.0,
            "cerah1": 1.0,
            "kontras1": 1.0,
        })
        st.rerun()

    st.divider()

    # --- SLIDER MANUAL (TERHUBUNG DENGAN PRESET) ---
    c1, c2, c3 = st.columns(3)
    fmt1 = c1.selectbox("Format Output:", ["JPEG", "WEBP", "PNG"], key="f1")
    qual1 = c2.slider("Kualitas Kompresi (%):", 10, 95, key="q1")
    scale1 = c3.slider("Skala Resolusi (%):", 10, 100, key="s1")

    e1, e2, e3 = st.columns(3)
    tajam = e1.slider("✨ Ketajaman (Sharpness):", 0.0, 3.0, step=0.1, key="tajam1")
    cerah = e2.slider("☀️ Kecerahan (Brightness):", 0.5, 1.5, step=0.05, key="cerah1")
    kontras = e3.slider("🌓 Kontras (Contrast):", 0.5, 1.5, step=0.05, key="kontras1")

    up1 = st.file_uploader(
        "Upload 1 gambar", type=["jpg", "jpeg", "png", "webp"], key="u1"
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

        if tajam != 1.0:
            img_baru = ImageEnhance.Sharpness(img_baru).enhance(tajam)
        if cerah != 1.0:
            img_baru = ImageEnhance.Brightness(img_baru).enhance(cerah)
        if kontras != 1.0:
            img_baru = ImageEnhance.Contrast(img_baru).enhance(kontras)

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
        col_a.image(img_asli, caption="Sebelum", use_container_width=True)
        col_a.info(f"Asli: **{asli_kb:.1f} KB**")
        col_b.image(img_baru, caption="Sesudah", use_container_width=True)
        col_b.success(f"Baru: **{baru_kb:.1f} KB** | Selisih: **{hemat:.1f}%**")

        nama_out = f"{up1.name.rsplit('.', 1)[0]}_edited.{fmt1.lower()}"
        st.download_button(
            f"⬇️ Download {nama_out}",
            hasil_bytes,
            nama_out,
            f"image/{fmt1.lower()}",
            use_container_width=True,
        )

with tab2:
    bc1, bc2, bc3 = st.columns(3)
    fmt2 = bc1.selectbox("Ubah Semua Ke:", ["JPEG", "WEBP", "PNG"], key="f2")
    qual2 = bc2.slider("Kualitas (%):", 10, 95, 75, key="q2")
    scale2 = bc3.slider("Skala Resolusi (%):", 10, 100, 100, key="s2")

    up2 = st.file_uploader(
        "Pilih banyak gambar sekaligus",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="u2",
    )
    if up2:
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
            f"✅ **{len(up2)} gambar** selesai diubah! Total ZIP: **{len(zip_bytes)/1024:.1f} KB**"
        )
        st.download_button(
            "📦 Download Semua (.ZIP)",
            zip_bytes,
            "batch_gambar.zip",
            "application/zip",
            use_container_width=True,
        )

with tab3:
    arah = st.radio(
        "Pilih Arah Konversi:",
        ["🖼️ Gambar ➡️ PDF", "📄 PDF ➡️ Gambar (ZIP)"],
        horizontal=True,
    )
    if arah == "🖼️ Gambar ➡️ PDF":
        imgs_to_pdf = st.file_uploader(
            "Upload gambar",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
            key="img2pdf",
        )
        if imgs_to_pdf and st.button("🚀 Ubah Jadi PDF"):
            list_rgb = [Image.open(f).convert("RGB") for f in imgs_to_pdf]
            pdf_out = io.BytesIO()
            list_rgb[0].save(
                pdf_out,
                format="PDF",
                save_all=True,
                append_images=list_rgb[1:],
            )
            st.success(f"Berhasil membuat PDF **{len(list_rgb)} halaman**!")
            st.download_button(
                "⬇️ Download PDF",
                pdf_out.getvalue(),
                "gambar_ke_pdf.pdf",
                "application/pdf",
                use_container_width=True,
            )
    else:
        pdf_to_img = st.file_uploader(
            "Upload 1 file PDF", type=["pdf"], key="pdf2img"
        )
        fmt_ex = st.selectbox("Format Output:", ["JPEG", "PNG"], key="fmt_ex")
        if pdf_to_img and st.button("🚀 Ekstrak PDF Jadi Gambar"):
            doc = pymupdf.open(stream=pdf_to_img.read(), filetype="pdf")
            zip_img = io.BytesIO()
            with zipfile.ZipFile(zip_img, "w", zipfile.ZIP_DEFLATED) as zf:
                for i, page in enumerate(doc):
                    pix = page.get_pixmap(dpi=150)
                    zf.writestr(
                        f"halaman_{i+1}.{fmt_ex.lower()}",
                        pix.tobytes(fmt_ex.lower()),
                    )
            st.success(f"Berhasil mengekstrak **{len(doc)} halaman**!")
            st.download_button(
                "📦 Download Gambar (.ZIP)",
                zip_img.getvalue(),
                "pdf_ke_gambar.zip",
                "application/zip",
                use_container_width=True,
            )

with tab4:
    aksi = st.radio(
        "Pilih Alat PDF:",
        ["🔗 Gabung PDF", "🗜️ Compress PDF", "✂️ Hapus Halaman"],
        horizontal=True,
    )
    if aksi == "🔗 Gabung PDF":
        pdfs = st.file_uploader(
            "Upload minimal 2 PDF",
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
    elif aksi == "🗜️ Compress PDF":
        p_comp = st.file_uploader("Upload 1 PDF", type=["pdf"], key="comp_pdf")
        if p_comp:
            awal_kb = p_comp.size / 1024
            reader = PdfReader(p_comp)
            writer = PdfWriter()
            for page in reader.pages:
                page.compress_content_streams()
                writer.add_page(page)
            for page in writer.pages:
                for img in page.images:
                    img.replace(img.image, quality=60)
            out_c = io.BytesIO()
