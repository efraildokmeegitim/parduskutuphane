# Pardus Okul Kütüphane Takip Programı

Modern, hafif ve kullanıcı dostu bir kütüphane yönetim uygulamasıdır. Pardus ve diğer Linux dağıtımlarında sorunsuz çalışması için özel olarak geliştirilmiştir. PyQt6 ve SQLite3 altyapısı kullanılarak inşa edilmiştir.

## Özellikler

- **Gelişmiş Gösterge Paneli**: Kütüphane istatistiklerini (Toplam kitap, toplam üye, aktif ödünç listesi vb.) ve geciken kitapları anlık takip etme.
- **Kitap Yönetimi**: Kitap ekleme, silme, düzenleme ve gelişmiş arama/filtreleme seçenekleri.
- **Üye Yönetimi**: Öğrenci/Üye kayıtları, detaylı geçmiş takibi ve profil düzenleme.
- **Ödünç ve İade İşlemleri**: Barkod destekli hızlı ödünç verme ve iade alma işlemleri.
- **Çoklu Dil Desteği**: `gettext` altyapısı ile yerelleştirilebilir arayüz.
- **Karanlık/Aydınlık Tema**: Göz yormayan, işletim sistemi ile uyumlu modern arayüz tasarımı.
- **Tek Tıkla Kurulum (.deb)**: Bağımlılık gerektirmeyen Debian paket desteği.

## Gereksinimler (Geliştiriciler İçin)

Kaynak kodundan çalıştırmak isterseniz aşağıdaki bağımlılıklara ihtiyacınız vardır:
- Python 3.8+
- PyQt6
- Werkzeug

Gerekli paketleri kurmak için:
```bash
pip install -r requirements.txt
```
*(Eğer `requirements.txt` yoksa sanal ortam kurup `pip install PyQt6 werkzeug` yazabilirsiniz.)*

## Çalıştırma

Projeyi yerel ortamda çalıştırmak için ana dizinde şu komutu girin:
```bash
python3 main.py
```

## Debian/Pardus Paketi Oluşturma

Uygulamanın `.deb` paketini oluşturmak için `build_app.sh` betiğini çalıştırın:
```bash
chmod +x build_app.sh
./build_app.sh
```
Derleme işlemi sonrasında elde edilen dosyaları uygun Debian paket hiyerarşisine (`DEBIAN/control` ve `postinst`) kopyaladıktan sonra şu komutla paketleyebilirsiniz:
```bash
dpkg-deb --build parduskutuphane_1.0_amd64
```

## Katkıda Bulunma

Hata bildirimleri ve çekme istekleri (pull requests) kabul edilmektedir. Büyük değişiklikler yapmadan önce lütfen önce bir tartışma (issue) açın.

## Geliştirici

**Efrail DÖKME**  
İletişim: efraildokmeegitim@gmail.com
