### **Scheduler Comparation:**

*Pengaturan eksperimen: prompt, negative prompt, seed [ISI: 222] dan CFG [ISI] sama; tiap scheduler dijalankan pada [ISI: 15 dan 30] steps tanpa memuat ulang model (`load_scheduler`). Waktu per gambar: [ISI dari output].*

*   **Gambar dengan "Euler A Scheduler":**  
[ISI: 3–5 kalimat dari gambar NYATA — karakter visual (lembut/tajam, warna, komposisi), konsistensi antara 15 vs 30 steps (Euler A bersifat ancestral: menambah noise tiap langkah sehingga komposisi bisa berubah), waktu.]

*   **Gambar dengan "DPM++ Scheduler":**  
[ISI: 3–5 kalimat — kualitas pada step sedikit, ketajaman/detail, konsistensi 15 vs 30, waktu.]

*   **Gambar dengan "DDIM Scheduler":**  
[ISI: 3–5 kalimat — kehalusan, detail pada step sedikit vs banyak, determinisme (eta=0), waktu.]

*   **Kesimpulan:** [ISI: scheduler mana yang paling cocok untuk prompt ini & alasannya (kualitas vs kecepatan).]
