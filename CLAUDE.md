# CLAUDE.md — Kelimelik Danışman Mobil Uygulaması

## Projeye Genel Bakış

Bu proje, mevcut Python tabanlı Kelimelik (Scrabble) engine'ini bir **iOS mobil danışman uygulamasına** dönüştürmeyi hedefler. Kullanıcı, oynamakta olduğu Kelimelik uygulamasının ekran görüntüsünü çeker; uygulama tahta durumunu ve rack'i OCR ile tanır, ardından en iyi 3–5 hamleyi puanlarıyla birlikte tahtada overlay olarak gösterir.

---

## Geliştirme Aşamaları (Sıralı)

### Aşama 0 — Görselleştirici Geliştirmeler (Ön Koşul)
> **Bu aşama tamamlanmadan Aşama 1'e geçilmez.**

Mevcut Python engine'e grafik çıktısı eklenecek. Parametreler (`top_n`, `sim_count`) zaten kod üzerinde ayarlanıyor — ekstra UI gerekmez.

**Grafik: Grouped Bar Chart**
- Her aday kelime için 3 çubuk grubu:
  - Çubuk 1 — Kelimenin kendi puanı
  - Çubuk 2 — Rakip simülasyon puan ortalaması
  - Çubuk 3 — Fark (net avantaj)
- X ekseni: Aday kelimeler (en yüksek puandan düşüğe)
- Y ekseni: Puan
- Kütüphane: Plotly (mevcut projede kullanılıyorsa) veya Matplotlib
- Çıktı: Mevcut kod çıktı yöntemiyle tutarlı olsun (HTML veya ekranda göster)
- Veriler engine'den zaten geliyor; sadece görselleştirme katmanı eklenecek

**Yapılacaklar:**
- [ ] Engine çıktısından `word`, `score`, `opponent_avg`, `score_diff` değerlerini al
- [ ] Grouped bar chart fonksiyonunu yaz
- [ ] Mevcut analiz akışına entegre et (analiz sonrası otomatik grafik)
- [ ] Engine test coverage yeterli seviyede
- [ ] API arayüzü (board state in → ranked moves out) netleşti

---

### Aşama 1 — Backend API Katmanı
Python engine'i bir HTTP API olarak sarmalama.

**Teknoloji:** FastAPI (önerilen) veya Flask  
**Çalışma ortamı:** Lokal geliştirme için localhost; sonrasında cloud deploy (Railway, Render veya Fly.io önerilir)

**Endpoint'ler:**

```
POST /analyze
  Body: { board: 15x15 array, rack: [7 harf], scores: {me, opponent}, bag_remaining: int }
  Response: { moves: [ { word, position, direction, score, overlay_cells } ] }

POST /ocr-parse   (Aşama 2 sonrası aktif olacak)
  Body: { image_base64: string }
  Response: { board: 15x15 array, rack: [7 harf] }
```

**Yapılacaklar:**
- [ ] FastAPI projesi oluştur (`api/main.py`)
- [ ] `/analyze` endpoint'i yaz ve engine'e bağla
- [ ] Pydantic modelleri tanımla (BoardState, MoveResult)
- [ ] Lokal test: curl / Postman ile doğrula
- [ ] CORS ayarla (mobil client erişimi için)

---

### Aşama 2 — OCR Pipeline
Kelimelik ekran görüntüsünden tahta ve rack bilgisini otomatik çıkarma.

**⚠️ Karar Noktası — OCR Yaklaşımı:**
Framework seçimi netleşince aşağıdakilerden biri seçilecek:

| Yaklaşım | Avantaj | Dezavantaj |
|---|---|---|
| Apple Vision Framework | On-device, offline, hızlı | Sadece iOS native |
| Claude Vision API | Yüksek doğruluk, az kod | API maliyeti, internet gerekir |
| GPT-4o Vision API | Yüksek doğruluk | API maliyeti, internet gerekir |
| Tesseract (Python) | Ücretsiz, kontrol | Kelimelik UI için ayar gerekir |

**Önerilen başlangıç:** Claude Vision API ile prototip yap, doğruluk yeterliyse devam et; değilse Apple Vision'a geç.

**OCR modülü sorumlulukları:**
- Ekran görüntüsündeki 15×15 tahta hücrelerini tanı
- Rack harflerini tanı
- Boş hücre / dolu hücre ayrımını doğru yap
- Belirsiz tanıma durumunda kullanıcıya düzeltme ekranı sun

**Yapılacaklar:**
- [ ] 10–20 örnek Kelimelik ekran görüntüsü topla (test seti)
- [ ] OCR yaklaşımını seç ve ilk prototipi yaz
- [ ] Doğruluk testini çalıştır (hedef: %95+ hücre doğruluğu)
- [ ] `/ocr-parse` endpoint'ini API'ye ekle
- [ ] Hatalı tanıma için fallback UI tasarla

---

### Aşama 3 — iOS Uygulaması

**⚠️ Karar Noktası — Mobil Framework:**
Aşağıdaki karar ağacını kullan:

```
OCR için Apple Vision seçildiyse → Swift / SwiftUI (native)
Aksi halde                       → React Native veya Flutter
                                   (ikisi de iOS-öncelikli çalışır)
```

**Ekranlar:**

1. **Ana Ekran**
   - "Ekran Görüntüsü Çek" butonu
   - Son analiz geçmişi (opsiyonel)
   - Sağ üst köşe: ⚙️ Ayarlar simgesi

2. **OCR Onay Ekranı**
   - Tanınan tahtayı 15×15 grid olarak göster
   - Kullanıcı hatalı hücreleri düzeltebilir
   - Rack harflerini düzenleyebilir
   - "Analiz Et" butonu

3. **Sonuç Ekranı**
   - Üstte: orijinal tahta görüntüsü üzerinde overlay
     - 1. hamle: yeşil highlight
     - 2. hamle: mavi highlight
     - 3. hamle: sarı highlight
   - Altta: hamle listesi kartları
     - Kelime, başlangıç pozisyonu, yön
     - Puan
   - Karta tıklayınca overlay değişir

4. **Grafik Ekranı** *(Ayarlar menüsünden erişilir)*
   - Gösterim: Grouped bar chart (3 çubuk grubu, her grup = 1 aday kelime)
     - Çubuk 1 — Kelimenin kendi puanı
     - Çubuk 2 — Rakip simülasyon puan ortalaması
     - Çubuk 3 — Fark (net avantaj)
   - X ekseni: Aday kelimeler (en yüksek puandan düşüğe sıralı)
   - Y ekseni: Puan
   - Veriler, son `/analyze` çağrısının sonucundan gelir
   - Grafik, sonuç ekranından ayrı bir sayfa olarak açılır (push navigation)

5. **Ayarlar Ekranı** *(Menüden erişilir)*
   - **Aday kelime sayısı** (top_n): Sayı girişi, varsayılan = engine default
   - **Rakip simülasyon sayısı** (sim_count): Sayı girişi, varsayılan = engine default
   - Değerler cihazda kalıcı olarak saklanır (UserDefaults / SharedPreferences)
   - Her analiz isteğinde bu değerler API'ye gönderilir
   - "Grafik Görüntüle" butonu — son analizin grafik ekranını açar

**API Değişikliği (Aşama 1'e not):**
`/analyze` endpoint'i `top_n` ve `sim_count` parametrelerini body'den alacak şekilde genişletilmeli:
```
POST /analyze
  Body: {
    board, rack, scores, bag_remaining,
    top_n: int (default: engine default),
    sim_count: int (default: engine default)
  }
  Response: {
    moves: [ { word, position, direction, score, opponent_avg, score_diff, overlay_cells } ]
  }
```

**UI/UX Notları:**
- Overlay, tahta görüntüsünün üzerine şeffaf renkli hücreler olarak çizilir
- Harf büyüklüğü ve pozisyonu, Kelimelik'in kendi tahta oranlarına göre kalibre edilmeli
- Dark mode desteği eklenebilir (opsiyonel)
- Grafik kütüphanesi: framework'e göre seçilecek (Swift → Swift Charts, React Native → Victory Native, Flutter → fl_chart)

**Yapılacaklar:**
- [ ] Framework seç ve proje oluştur
- [ ] API client katmanını yaz (`/analyze` ve `/ocr-parse` çağrıları)
- [ ] Ayarlar ekranını yap ve değerleri kalıcı sakla
- [ ] 3 ana ekranı sırayla geliştir
- [ ] Grafik ekranını yap (framework'e uygun chart kütüphanesiyle)
- [ ] Overlay rendering'i kalibre et
- [ ] TestFlight'a yükle ve test et

---

### Aşama 4 — Deploy & Dağıtım

**Backend:**
- [ ] Cloud sunucuya deploy et (Railway önerilir, ücretsiz tier mevcut)
- [ ] HTTPS zorunlu
- [ ] API key ile basit auth ekle (mobil app → backend güvenliği)

**iOS:**
- [ ] App Store için hazırlık (icon, screenshot, privacy policy)
- [ ] App Store'a submit (opsiyonel) veya sadece kişisel kullanım (TestFlight)

---

## Teknik Yığın Özeti

| Katman | Teknoloji | Durum |
|---|---|---|
| Oyun Engine | Python (mevcut) | Aşama 0'da tamamlanacak |
| Backend API | FastAPI | Aşama 1 |
| OCR | TBD (Claude Vision / Apple Vision) | Aşama 2 |
| Mobil | TBD (SwiftUI / React Native / Flutter) | Aşama 3 |
| Deploy | Railway veya Fly.io | Aşama 4 |

---

## Proje Dizin Yapısı (Hedef)

```
kelimelik/
├── engine/                  # Mevcut Python engine (değişmez)
├── api/
│   ├── main.py              # FastAPI uygulaması
│   ├── models.py            # Pydantic şemaları
│   ├── ocr.py               # OCR pipeline
│   └── requirements.txt
├── mobile/
│   └── (framework seçince oluşturulacak)
├── tests/
│   ├── test_api.py
│   └── ocr_test_images/     # Örnek ekran görüntüleri
└── CLAUDE.md                # Bu dosya
```

---

## Claude Code İçin Kurallar

1. **Her oturumda önce bu dosyayı oku**, ardından hangi aşamada olduğunu belirle.
2. **Aşama 0 bitmeden** API veya mobil kod yazma.
3. **Karar Noktalarında dur** — OCR yaklaşımı ve mobil framework kararlarını kullanıcıya sor, kendin seçme.
4. **Engine'e dokunma** — `engine/` dizinindeki mevcut kodu değiştirme; sadece API katmanından çağır.
5. Her aşama sonunda kullanıcıya **test adımlarını** göster.
6. Belirsizlik durumunda en basit çalışan çözümü seç ve kullanıcıya bildir.

---

## Referans Dosyalar

- `SKILL.md` — Engine geliştirme kuralları ve RL agent detayları
- `engine/` — Mevcut Kelimelik engine kodu
- `tests/ocr_test_images/` — OCR kalibrasyon görüntüleri (Aşama 2'de eklenecek)
