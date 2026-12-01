# USB Question Assistant
Windows için görünür, yerel ve izinli alıştırma sorularına yönelik OCR ve model destekli çalışma aracı. USB takıldığında otomatik çalışmaz. Gizli arka plan işlemi, global fare dinleyicisi, otomatik tıklama veya başka pencerelere müdahale içermez.

## Kurulum
1. Python 3.11 veya 3.12 (Windows, `py` launcher) kurun.
2. Tesseract OCR kurun ve `tur.traineddata` ile `eng.traineddata` dillerini ekleyin. `tesseract --list-langs` ile kontrol edin. Standart `C:\Program Files\Tesseract-OCR` yolu, PATH veya proje içindeki `tesseract/tesseract.exe` kullanılabilir.
3. Ollama kurun; model için `ollama pull qwen2.5:7b` çalıştırın. Ollama servisi açık olmalı. Alternatif yerel model adı arayüzden değiştirilebilir. Model lisansını ve donanım gereksinimlerini kontrol edin.
4. Klasörü USB'ye kopyalayın. `Baslat.bat` dosyasını açın. İlk çalıştırmada bağımlılıklar için internet gerekir. Model ve Tesseract bu arşive dahil değildir. USB sürücü harfi değişirse `.venv` klasörünü silip yeniden oluşturun; sanal ortamlar doğrudan taşınabilir değildir.

## Kullanım
- İzinli çalışma materyalinden Win+Shift+S ile tek bir çoktan seçmeli soru kırpın.
- Panodan al veya Görüntü aç. Önizlemeye 0,8 saniye içinde üç sağ tıklama veya Soruyu çöz düğmesi analizi başlatır.
- OCR sonucu ve modelin önerisi, açıklaması görüntülenir. Öneriyi işaretle düğmesi önizlemede işaret koyar. Sistem faresini hareket ettirmez.
- Escape boşta iken görüntüyü temizler. Görüntü ve metin dosyaya kaydedilmez; seçilen metin yalnız yerel Ollama servisine gider. Ollama sunucusunun kendi ayarları ayrıca kontrol edilmelidir.

## Test
`python -m unittest discover -s tests -v`

Birim testleri ayrıştırmayı, üç tıklama mantığını ve model yanıt doğrulamasını kapsar. OCR/model doğruluğu ve Windows GUI uçtan uca testleri ayrıca gerçek Windows makinesinde yapılmalıdır. Çok sütunlu, görselli veya seçenek harfi olmayan sorular için bu sürüm uygun olmayabilir; modelin cevabı garanti değildir.

## GitHub
Bu depoyu ZIP olarak indirin veya klonlayın. GitHub Actions test yapılandırması dahildir.
