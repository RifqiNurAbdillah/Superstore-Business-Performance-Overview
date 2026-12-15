# Superstore — Streamlit + Bokeh

Gunakan Python 3.12 atau 3.13. Buka terminal di folder ini.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Filter kosong berarti semua pilihan. Pilih lebih dari satu nilai dalam setiap filter jika diperlukan. Reset Filters mengembalikan semua data.

Untuk Streamlit Community Cloud, unggah isi folder (termasuk .streamlit/config.toml) ke GitHub, bukan ZIP. Pastikan dataset boleh dibagikan sebelum memublikasikan. Di share.streamlit.io pilih Create app, pilih repositori dan branch, arahkan main file ke app.py, lalu Deploy. Tidak perlu Bokeh Server.
