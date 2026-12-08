# Token ngrok TIDAK ditulis di notebook (aman dikumpulkan & dibagikan).
# Colab: ikon kunci (Secrets) di sidebar kiri -> "Add new secret" -> Name: NGROK_AUTHTOKEN, Value: <token Anda>
# -> aktifkan "Notebook access". Tanpa itu, sel ini meminta token lewat input tersembunyi (getpass).
import getpass
import os
import time
import urllib.request

try:
    from google.colab import userdata
    auth_token = userdata.get("NGROK_AUTHTOKEN")
except Exception:
    auth_token = os.environ.get("NGROK_AUTHTOKEN") or getpass.getpass("Masukkan ngrok authtoken: ")

ngrok.set_auth_token(auth_token)
streamlit_log = open("streamlit.log", "w")
subprocess.Popen(["streamlit", "run", "app.py", "--server.port", "8501", "--server.headless", "true"],
                 stdout=streamlit_log, stderr=subprocess.STDOUT)

for _ in range(90):   # tunggu server Streamlit siap (model baru dimuat saat halaman pertama dibuka)
    try:
        urllib.request.urlopen("http://localhost:8501/_stcore/health", timeout=2)
        print("Streamlit server siap di port 8501")
        break
    except Exception:
        time.sleep(1)
else:
    print("Server belum merespons, cek isi streamlit.log")
