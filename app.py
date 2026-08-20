import streamlit as st
import urllib.parse
import requests
import time

st.set_page_config(page_title="OwnCloud Assistant", page_icon="☁️", layout="centered")

st.title("☁️ OwnCloud Assistant")
st.markdown("Alat untuk mengunggah file langsung ke folder OwnCloud secara otomatis.")

with st.expander("📖 Panduan Penggunaan (Tutorial)"):
    st.markdown("""
    **Langkah-langkah menggunakan OwnCloud Assistant:**
    1. Buka browser dan login ke **OwnCloud Komida** (`https://cloud.komida.co.id`).
    2. Masuk ke dalam folder tujuan tempat Anda ingin mengupload file.
    3. Copy seluruh URL panjang yang ada di bagian atas (Address bar) browser Anda. Pastikan URL tersebut mengandung format `?dir=...`.
    4. Kembali ke aplikasi ini, masukkan **Username** dan **Password** OwnCloud Anda.
    5. Paste URL yang sudah di-copy tadi ke kolom **Link Folder OwnCloud**.
    6. Pilih file (bisa lebih dari satu, klik dan drag juga bisa) lewat tombol **Browse files**.
    7. Klik **Mulai Upload** dan tunggu hingga proses selesai!
    """)

# Konfigurasi Owncloud
OWNCLOUD_URL = "https://cloud.komida.co.id"
WEBDAV_BASE = "/remote.php/webdav"

with st.form("upload_form"):
    st.subheader("1. Kredensial Login")
    username = st.text_input("Username", placeholder="Contoh: 004917-2018")
    password = st.text_input("Password", type="password", placeholder="Masukkan password OwnCloud")
    
    st.subheader("2. Folder Tujuan")
    target_url = st.text_input(
        "Link Folder OwnCloud", 
        placeholder="Paste link dari browser (harus mengandung ?dir=...)",
        help="Buka folder tujuan di browser Owncloud, lalu copy URL-nya yang panjang ke sini."
    )
    
    st.subheader("3. File Upload")
    uploaded_files = st.file_uploader(
        "Pilih file yang akan diunggah", 
        accept_multiple_files=True
    )
    
    submitted = st.form_submit_button("Mulai Upload", use_container_width=True)

if submitted:
    if not username or not password:
        st.error("⚠️ Username dan Password wajib diisi!")
    elif not target_url:
        st.error("⚠️ Link folder OwnCloud wajib diisi!")
    elif not uploaded_files:
        st.error("⚠️ Silakan pilih minimal 1 file untuk diupload!")
    else:
        # Ekstrak path folder
        parsed_url = urllib.parse.urlparse(target_url)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        target_folder = query_params.get('dir', [''])[0]
        
        if not target_folder:
            st.error("⚠️ Parameter '?dir=' tidak ditemukan pada URL yang Anda masukkan. Pastikan Anda meng-copy URL dengan benar saat berada di dalam folder OwnCloud.")
        else:
            st.info(f"📁 Target Folder: `{target_folder}`")
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            success_count = 0
            
            for i, uploaded_file in enumerate(uploaded_files):
                file_name = uploaded_file.name
                status_text.text(f"Mengunggah {file_name} ... ({i+1}/{len(uploaded_files)})")
                
                # Construct URL WebDAV
                remote_path = f"{target_folder}/{file_name}"
                quoted_path = urllib.parse.quote(remote_path)
                url = f"{OWNCLOUD_URL}{WEBDAV_BASE}{quoted_path}"
                
                try:
                    # Request PUT menggunakan requests
                    response = requests.put(
                        url,
                        auth=(username, password),
                        data=uploaded_file,
                        headers={"Content-Type": "application/octet-stream"}
                    )
                    
                    if response.status_code in (200, 201, 204):
                        st.success(f"✅ **{file_name}** berhasil diunggah!")
                        success_count += 1
                    else:
                        st.error(f"❌ **{file_name}** gagal. Status: {response.status_code}")
                except Exception as e:
                    st.error(f"❌ Error saat mengunggah **{file_name}**: {str(e)}")
                
                # Update progress
                progress_bar.progress((i + 1) / len(uploaded_files))
                
                # Jeda (downtime) 1 detik sebelum upload file berikutnya agar server tidak kewalahan
                if i < len(uploaded_files) - 1:
                    time.sleep(1)
            
            status_text.text("Selesai!")
            
            if success_count == len(uploaded_files):
                st.balloons()
                st.success(f"🎉 Sempurna! {success_count} file berhasil diunggah.")
            else:
                st.warning(f"⚠️ {success_count} dari {len(uploaded_files)} file berhasil diunggah.")
