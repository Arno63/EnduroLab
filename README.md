# EnduroLab
**Endurance Training Analytics & Recommendation System**

EnduroLab dikembangkan sebagai proyek portofolio yang berfokus pada pengembangan sistem analisis dan rekomendasi latihan daya tahan, khususnya untuk olahraga lari dan bersepeda. Proyek ini bertujuan untuk mengolah data aktivitas dari Garmin yang menjadi informasi yang lebih bermakna melalui analisis performa, Feature Engineering, eksperimen Machine Learning, dan sistem rekomendasi latihan.

EnduroLab juga dikembangkan untuk membantu saya dalam memahami riwayat latihan, mengevaluasi kondisi latihan, serta memperoleh rekomendasi setiap sesi latihan berakhir dengan berdasarkan riwayat aktivitas dan kondisi tubuh.

**Status Proyek: Dalam pengembangan**

Repository ini membantu untuk mendokumentasikan proses pengembangan EnduroLab secara bertahap. Beberapa komponen sudah dapat diimplementasikan dan diuji, sementara untuk
pengembangan database dan backend masih berlangsung.

# Tujuan Proyek 🎯
- Menganalisis riwayat aktivitas lari dan bersepeda
- Mengekstraksi fitur latihan dan performa yang lebih informatif
- Mengeksplorasi pendekatan Machine Learning untuk prediksi performa olahraga daya tahan
- Menghasilkan rekomendasi latihan berdasarkan riwayat aktivitas, kesiapan tubuh, dan kondisi pemulihan

# Pengembangan Saat Ini ⚙️
**1. Data Processing & Feature Engineering**
Pengolahan data aktivitas dan ekstraksi fitur untuk mendukung analisis latihan.

Pekerjaan yang sudah selesai:
- Pembersihan dan preprocessing data aktivitas
- Penggabungan aktivitas menjadi logical sessions
- Analisis aktivitas lari dan bersepeda
- Pembuatan rolling features menggunakan rentang waktu 7 hari, 28 hari, dan 56 hari.
- Ekstraksi fitur performa dan riwayat latihan

**2. Machine Learning Experiments**
Eksperimen pendekatan Machine Learning untuk analisis latihan dan prediksi performa olahraga daya tahan.

Model yang dikembangkan pada saat ini masih pada tahap eksperimen dan belum layak untuk digunakan.

**3. Recommendation Engine V1**
Sistem rekomendasi latihan berbasis aturan atau rule-based recommendation system yang mengevaluasi kondisi latihan dan menghasilkan rekomendasi sesi latihan.

Komponen yang telah diimplementasikan:
- Safety Gate
- Readiness Evaluator
- Training Context Builder
- Candidate Generator
- Candidate Scoring
- Recommendation Explainer

Mode penggunaan yang didukung:
- post_activity: Fungsinya sebagai alat evaluasi riwayat latihan setelah satu aktivitas sudah selesai dan menghasilkan rekomendasi latihan berikutnya.
- weekly_review: Fungsinya sebagai evaluasi distribusi latihan dalam periode mingguan dan menghasilkan rekomendasi latihan berikutnya.

Sistem akan mempertimbangkan riwayat latihan, waktu yang tersedia, tingkat energi, kualitas tidur, kondisi otot, cuaca, dan distribusi latihan mingguan.

# Privasi Data 🔐
Untuk data aktivitasnya sendiri memiliki informasi pribadi, termasuk riwayat latihan dan informasi lokasi. Maka dari itu, data aktivitas asli dari Garmin tidak dapat disertakan dalam repository publik. 

# Disclaimer ⚠️
EnduroLab sendiri adalah proyek ekperimen analisis dan rekomendasi latihan. Hasil rekomendasi ditunjukkan sebagai panduan informasi, bukan sebagai diagnosis medis atau jaminan keamanan dalam melakukan aktivitas olahraga.

# Status Proyek 📌
EnduroLab masih dalam tahap pengembangan aktif baik dari fitur, arsitektur, dan implementasi sistem dapat mengalami perubahan seiring dengan perkembangan proyek. 

Repository ini akan diperbarui secara bertahap untuk mendokumentasikan perkembangan setiap komponen dari EnduroLab.
