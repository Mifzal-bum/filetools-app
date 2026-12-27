import io
import zipfile
from PIL import Image
from pypdf import PdfReader, PdfWriter
import streamlit as st

st.set_page_config(
    page_title="FileTools Pro - Gambar & PDF", page_icon="🛠️", layout="wide"
)

st.title("🛠️ FileTools Pro: Compress Gambar & Olah PDF")
st.write(
    "Tools pribadi serba bisa tanpa iklan untuk kompres gambar satuan/massal dan kelola file PDF."
)

# Membuat 3 Tab Fitur Utama
tab1, tab2, tab3 = st.tabs([
    "🖼️ Compress 1 Gambar",
    "🗂️ Batch Gambar (Banyak Sekaligus)",
    "📄 Gabung & Compress PDF",
])

# ==========================================
# TAB 1: COMPRESS 1 GAMBAR (DENGAN PREVIEW)
# ==========================================
with tab1:
    col_set1, col_set2, col_set3 = st.columns(3)
    with col_set1:
        fmt_satu = st.selectbox(
            "Format Output:", ["JPEG", "WEBP", "PNG"], key="fmt1"
        )
    with col_set2:
        kualitas_satu = st.slider("Kualitas (%):", 10, 95, 70, key="qual1")
    with col_set3:
        skala_satu = st.slider("Skala Resolusi (%):", 10, 100, 100, key="scale1")

    file_satu = st.file_uploader(
        "Pilih 1 gambar (JPG, PNG, WEBP)",
        type=["jpg", "jpeg", "png", "webp"],
        key="up1",
    )

    if file_satu:
        asli_kb = file_satu.size / 1024
        img_asli = Image.open(file_satu)

        if skala_satu < 100:
            w = int(img_asli.width * (skala_satu / 100))
            h = int(img_asli.height * (skala_satu / 100))
            img_baru = img_asli.resize((w, h))
        else:
            img_baru = img_asli.copy()

        if fmt_satu == "JPEG" and img_baru.mode in ("RGBA", "P"):
            img_baru = img_baru.convert("RGB")

        buf = io.BytesIO()
        if fmt_satu == "PNG":
            img_baru.save(buf, format="PNG", optimize=True)
        else:
            img_baru.save(
                buf, format=fmt_satu, quality=kualitas_satu, optimize=True
            )

        hasil_bytes = buf.getvalue()
        baru_kb = len(hasil_bytes) / 1024
        hemat = ((asli_kb - baru_kb) / asli_kb) * 100

        c1, c2 = st.columns(2)
        with c1:
            st.image(img_asli, caption="Sebelum", use_container_width=True)
            st.info(f"Asli: **{asli_kb:.1f} KB**")
        with c2:
            st.image(img_baru, caption="Sesudah", use_container_width=True)
            st.success(f"Baru: **{baru_kb:.1f} KB** (Hemat **{hemat:.1f}%**)")

        nama_out = f"{file_satu.name.rsplit('.', 1)[0]}_compressed.{fmt_satu.lower()}"
        st.download_button(
            f"⬇️ Download {nama_out}",
            hasil_bytes,
            nama_out,
            f"image/{fmt_satu.lower()}",
            use_container_width=True,
        )

# ==========================================
# TAB 2: BATCH COMPRESS BANYAK GAMBAR (ZIP)
# ==========================================
with tab2:
    st.subheader("Kompres Puluhan Gambar Sekaligus Jadi 1 File ZIP")
    b_col1, b_col2, b_col3 = st.columns(3)
    with b_col1:
        fmt_batch = st.selectbox(
            "Ubah Semua Ke:", ["JPEG", "WEBP", "PNG"], key="fmt2"
        )
    with b_col2:
        kualitas_batch = st.slider("Kualitas (%):", 10, 95, 70, key="qual2")
    with b_col3:
        skala_batch = st.slider(
            "Skala Resolusi (%):", 10, 100, 100, key="scale2"
        )

    files_batch = st.file_uploader(
        "Pilih banyak gambar sekaligus (bisa blok banyak file)",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="up2",
    )

    if files_batch:
        total_asli = sum(f.size for f in files_batch) / 1024
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in files_batch:
                img = Image.open(f)
                if skala_batch < 100:
                    img = img.resize((
                        int(img.width * (skala_batch / 100)),
                        int(img.height * (skala_batch / 100)),
                    ))
                if fmt_batch == "JPEG" and img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")

                img_buf = io.BytesIO()
                if fmt_batch == "PNG":
                    img.save(img_buf, format="PNG", optimize=True)
                else:
                    img.save(
                        img_buf,
                        format=fmt_batch,
                        quality=kualitas_batch,
                        optimize=True,
                    )

                nama_item = (
                    f"{f.name.rsplit('.', 1)[0]}_min.{fmt_batch.lower()}"
                )
                zf.writestr(nama_item, img_buf.getvalue())

        zip_bytes = zip_buffer.getvalue()
        total_baru = len(zip_bytes) / 1024
        hemat_batch = ((total_asli - total_baru) / total_asli) * 100

        st.success(
            f"✅ **{len(files_batch)} gambar** selesai dikompres! "
            f"Total Awal: **{total_asli:.1f} KB** ➡️ Total ZIP: **{total_baru:.1f} KB** (Hemat **{hemat_batch:.1f}%**)"
        )
        st.download_button(
            "📦 Download Semua Gambar (.ZIP)",
            zip_bytes,
            "hasil_compress_gambar.zip",
            "application/zip",
            use_container_width=True,
        )

# ==========================================
# TAB 3: GABUNG & COMPRESS FILE PDF
# ==========================================
with tab3:
    mode_pdf = st.radio(
        "Pilih Mode PDF:",
        ["🔗 Gabung Banyak PDF Jadi Satu", "🗜️ Compress Ukuran 1 PDF"],
        horizontal=True,
    )

    if mode_pdf == "🔗 Gabung Banyak PDF Jadi Satu":
        pdf_files = st.file_uploader(
            "Upload 2 atau lebih file PDF (urutan sesuai file yang dipilih)",
            type=["pdf"],
            accept_multiple_files=True,
            key="pdf_merge",
        )
        if pdf_files and len(pdf_files) >= 2:
            if st.button("🚀 Gabungkan PDF Sekarang"):
                writer = PdfWriter()
                for pdf in pdf_files:
                    writer.append(pdf)

                out_pdf = io.BytesIO()
                writer.write(out_pdf)
                writer.close()

                st.success(
                    f"Berhasil menggabungkan {len(pdf_files)} file PDF!"
                )
                st.download_button(
                    "⬇️ Download PDF Gabungan",
                    out_pdf.getvalue(),
                    "dokumen_gabungan.pdf",
                    "application/pdf",
                    use_container_width=True,
                )
        elif pdf_files:
            st.warning("Pilih minimal 2 file PDF untuk digabungkan.")

    else:
        single_pdf = st.file_uploader(
            "Upload 1 file PDF untuk dikompres", type=["pdf"], key="pdf_comp"
        )
        if single_pdf:
            asli_pdf_kb = single_pdf.size / 1024
            reader = PdfReader(single_pdf)
            writer = PdfWriter()

            for page in reader.pages:
                page.compress_content_streams()  # Kompres aliran data konten PDF
                writer.add_page(page)

            # Kompres gambar di dalam halaman PDF jika ada
            for page in writer.pages:
                for img in page.images:
                    img.replace(img.image, quality=60)

            comp_pdf_buf = io.BytesIO()
            writer.write(comp_pdf_buf)
            hasil_pdf_bytes = comp_pdf_buf.getvalue()
            baru_pdf_kb = len(hasil_pdf_bytes) / 1024

            st.info(
                f"Ukuran Awal: **{asli_pdf_kb:.1f} KB** ➡️ Ukuran Baru: **{baru_pdf_kb:.1f} KB**"
            )
            nama_pdf_out = f"{single_pdf.name.rsplit('.', 1)[0]}_compressed.pdf"
            st.download_button(
                f"⬇️ Download {nama_pdf_out}",
                hasil_pdf_bytes,
                nama_pdf_out,
                "application/pdf",
                use_container_width=True,
            )
