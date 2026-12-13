### **Inference Step Explanation:**

*Pengaturan eksperimen: prompt, negative prompt, seed 222, dan CFG 7.5 dikunci; step yang diuji: 5, 10, 15 (rendah) vs 30, 50 (tinggi). Waktu generate per gambar: 1.4 / 1.9 / 2.6 / 4.7 / 7.7 detik (5 / 10 / 15 / 30 / 50 step).*

*   **Gambar dengan "Step" Rendah (5–15):**  
Pada 5 step (1.4 detik) proses denoising belum tuntas: gambar penuh bercak warna dan noise berbintik, astronaut tampil sebagai close-up terdistorsi dengan visor merah muda, sementara permukaan bulan dan Bumi belum terbentuk. Pada 10 step (1.9 detik) komposisi mulai muncul (astronaut kecil di atas pasir, bulan kuning di kiri atas, Bumi di kanan atas), tetapi gambar masih buram, tubuh astronaut berpendar warna-warni, Bumi hanya berupa gumpalan biru tanpa benua, dan tanah dipenuhi batu oval biru-ungu. Pada 15 step (2.6 detik) bentuk utama sudah jelas (astronaut bervisor gelap, Bumi biru berbenua putih, bulan kuning), namun pasir masih kasar dan berbintik, ada bayangan ungu besar yang janggal di kiri astronaut, dan lencana dada masih kabur. Jadi ketajaman dan kebersihan naik bertahap dari 5 ke 15 step, tetapi artefak masih terlihat.

*   **Gambar dengan "Step" Tinggi (30–50):**  
Pada 30 step (4.7 detik) gambar sudah bersih: garis kartun tegas, bukit pasir oranye dengan kawah gelap, serta Bumi dan bulan berbentuk rapi; sisa kekurangannya hanya bintik terang halus di pasir dan sebuah cakram bulat di tangan astronaut yang tidak diminta prompt. Pada 50 step (7.7 detik) gradasi bukit pasir paling halus, bentuk kawah lebih membulat, bintik di pasir hilang, dan bulan kuning di kiri atas berganti menjadi bulan cokelat berkawah. Komposisi 30 dan 50 step praktis sama (astronaut di tengah-kiri, Bumi di kanan atas), artinya hasil sudah stabil dan peningkatan kualitasnya tipis (diminishing returns), sedangkan waktunya naik 3.0 detik (±64%).

*   **Kesimpulan:** Jumlah step menentukan seberapa tuntas noise dibersihkan: di bawah 15 step gambar belum layak pakai, sedangkan di atas 30 step peningkatannya kecil padahal waktu bertambah hampir linear (±0.15 detik per step). Untuk prompt ini, 30–40 step adalah titik paling seimbang antara kualitas dan waktu.
