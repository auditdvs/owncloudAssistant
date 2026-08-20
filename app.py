import streamlit as st
import urllib.parse
import requests
import time

st.set_page_config(page_title="OwnCloud Uploader", layout="centered")

st.title("OwnCloud Uploader")

with st.expander("Cara Penggunaan"):
    st.markdown("""
    1. Kredensial Login itu username dan password yang digunakan untuk login ke OwnCloud. (Contoh: Username = 004917-2018 Password = 123456abc )
    2. Buka OwnCloud dan masuk ke folder tujuan.
    3. Copy URL dari address bar (misal: https://cloud.komida.co.id/index.php/apps/files/?dir=/DIVISI%20INTERNAL%20AUDIT/DVS/Analisa%20Foto%20Pencairan&fileid=20459449).
    4. Masukkan kredensial dan paste URL.
    5. Pilih file dan klik Upload.
    """)

# Konfigurasi Owncloud
OWNCLOUD_URL = "https://cloud.komida.co.id"
WEBDAV_BASE = "/remote.php/webdav"

with st.form("upload_form"):
    st.subheader("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    
    st.subheader("Target")
    target_url = st.text_input("URL Folder OwnCloud")
    
    st.subheader("File")
    uploaded_files = st.file_uploader("Pilih file", accept_multiple_files=True)
    
    submitted = st.form_submit_button("Upload", use_container_width=True)

if submitted:
    if not username or not password or not target_url or not uploaded_files:
        st.error("Semua field wajib diisi.")
    else:
        # Ekstrak path folder
        parsed_url = urllib.parse.urlparse(target_url)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        target_folder = query_params.get('dir', [''])[0]
        
        if not target_folder:
            st.error("Parameter '?dir=' tidak ditemukan pada URL.")
        else:
            st.info(f"Target: `{target_folder}`")
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            success_count = 0
            
            for i, uploaded_file in enumerate(uploaded_files):
                file_name = uploaded_file.name
                status_text.text(f"Uploading {file_name} ({i+1}/{len(uploaded_files)})")
                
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
                        success_count += 1
                    else:
                        st.error(f"{file_name} gagal: {response.status_code}")
                except Exception as e:
                    st.error(f"Error {file_name}: {str(e)}")
                
                progress_bar.progress((i + 1) / len(uploaded_files))
                
                if i < len(uploaded_files) - 1:
                    time.sleep(1)
            
            status_text.text(f"Selesai: {success_count}/{len(uploaded_files)} berhasil diupload.")
