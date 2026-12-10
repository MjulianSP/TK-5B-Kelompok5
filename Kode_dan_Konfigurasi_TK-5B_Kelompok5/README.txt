Artefak praktik TK-5B Kelompok 5

Isi:
- app.py: backend REST API berbasis Python dan SQLite.
- Dockerfile: konfigurasi untuk membangun Docker Image.

Perintah build:
sudo docker build -t tk5b-backend:1.0 .

Perintah menjalankan container:
sudo docker run -d --name tk5b-api -p 8001:8000 tk5b-backend:1.0

Perintah menerapkan batas CPU dan memori:
sudo docker update --cpus="1.0" --memory="512m" --memory-swap="512m" tk5b-api
