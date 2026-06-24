# 🤖 PROJECT RETRO -Sistem gereksinimleri ---> intel i5 10400f veya ryzen 5 5500 + işlemci 2060 ti+ gpu neden bunları istiyoruz derseniz sisteminizdeki yapay zeka üzerinden iletişim kurmak için bu kadar güçlü sistemlere ihtiyaç duyuyor maalesef yoksa çok yavaş kalıyor sistemimiz yanıtlarınız yavaş geliyor size

  ---Biyometrik ve Akıllı Dil Modeli Tabanlı İşletim Sistemi Platformu

Project Retro; sıradan bir otomasyon scripti veya sesli asistan olmanın ötesinde; **Derin Görüntü İşleme (Computer Vision)**, **Lokal Büyük Dil Modelleri (Lokal LLM/VLM)** ve **Asenkron Donanım Otomasyonu** mimarilerini tek bir çatı altında birleştiren, modüler bir **Asistan Platformudur**. 

Sistem; fiziksel çevre birimlerine (fare, klavye vb.) olan bağımlılığı sıfıra indirerek, tamamen insan biyometrisi (el iskelet takibi) ve doğal dil işleme yetenekleriyle bilgisayar yönetimini bir işletim sistemi katmanında simüle eder.
[Sürekli Dinleme Modu] ──> "Hey Retro" Algılandı ──> [Komut Fazı Aktif]
                                                              │
               ┌───────────────────────┬──────────────────────┴──────────────────────┐
               ▼                       ▼                                             ▼
    [Donanım Otomasyonu]     [Uygulama/Site Açma]                               [Lokal LLM]
  "Sesi %80 yap" / "Kıs"     "Counter Strike 2 aç"                   "Matematikte türev nedir?"
  "Parlaklığı fullle"        "Youtube'a gir"                         "Bugün ne programım var?"

---

## 🏛️ Platform Mimarisi ve Çekirdek Özellikler

Project Retro, monolitik bir yapı yerine birbiriyle asenkron kuyruklar (`queue.Queue`) ve iş parçacıkları (`threading.Thread`) üzerinden haberleşen modüler bir platform mimarisine sahiptir:

1. **Biyometrik Otomasyon Katmanı (Titan Hand Tracker v5.6):** MediaPipe Hand Landmarker modelini entegre bir biçimde video modunda (`RunningMode.VIDEO`) çalıştırarak saniyede 30 kare (30 FPS) derinlik analizi yapar. Geliştirilen *Hysteresis* mantığı sayesinde parmaklar arasındaki pikselsel deadzone'lar filtrelenir ve kararlı bir Rising-Edge tıklama mekanizması sunulur.
2. **Lokal Yapay Zeka Çekirdeği (Ollama & AttilaAI Entegrasyonu):** Projenin en büyük gücü, bulut tabanlı API'lere bağımlı olmamasıdır. Platform, tüm doğal dil işleme (NLP) ve niyet analizi (Intent Parse) süreçlerini lokalde çalışan `attilaa/AttilaAI` modeliyle yürütür. Bilgi güvenliğini ve gizliliği maksimumda tutarak, internet bağlantısı olmadan dahi kararlı yanıt üretir.
3. **Çoklu Algı (Multimodal) Katmanı (Llava):** Sisteme yüklenen ders programları, çalışma listeleri veya belgeler; lokal `llava` vizyon modeli üzerinden analiz edilir. Görseldeki metinler anlamlandırılarak doğrudan ilişkili tablolara JSON formatında beslenir.
4. **Lokal Veritabanı ve Bellek Yönetimi (Persistence Layer):** SQLite3 altyapısı üzerine kurulu bellek motoru, asistanın geçmiş kararlarını, kullanıcının aldığı notları ve dinamik takvim verilerini ilişkisel veri tabanında saklar.
5. **Dinamik Veri Akış Modülleri (Dış Entegrasyonlar):** Jolpica F1/F2/F3 API, TheSportsDB, ESPN Scoreboard ve küresel finans sağlayıcılarından (`er-api`, `coingecko`) asenkron olarak çekilen veriler, ana HUD arayüzüne anlık (Real-time) olarak yansıtılır.

---

## 📦 Sistem Gereksinimleri ve Bağımlılıklar

Platformun tüm modülleriyle ayağa kalkması için sistemde Python 3.10+ mimarisi ve aşağıdaki kütüphanelerin bulunması zorunludur:
# Çekirdek Sohbet ve Karar Mekanizması Modelinin İndirilmesi
gemini apilerini ve spor apilerini kendi apileriniz ile değiştirmenizi istiyorum sadece 0. bölümdeki gemini apinizi ve 299-305 de ki spor apilerini kendiniz düzelticeksiniz 

# Multimodal Görsel İşleme gemini modelinin apisi

```bash
pip install opencv-python numpy mediapipe pyautogui speechrecognition requests screen-brightness-control pygetwindow comtypes pycaw winsound pyttsx3
