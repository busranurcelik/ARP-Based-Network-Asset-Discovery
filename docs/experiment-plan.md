# Deney Planı ve Proje Mimarisi

## 1. Amaç

Projenin amacı, yalnızca bize ait ve VMware üzerinde izole edilmiş
Host-only ağdaki cihazları Netdiscover ile keşfetmek ve sonuçları
önceden tanımlanmış cihaz envanteriyle karşılaştırmaktır.

Bu çalışma gerçek yerel, kurumsal veya Internet'e açık ağlarda
tarama yapmak için tasarlanmamıştır.

## 2. Laboratuvar sınırları

- Kali Linux ve Debian 13 aynı VMware Host-only ağına bağlanacaktır.
- Bridged ağ üzerinden tarama yapılmayacaktır.
- NAT arayüzü tarama arayüzü olarak kullanılmayacaktır.
- Ağ ayarları ve sanal makinelerdeki işlemler kullanıcı onayı olmadan
  değiştirilmeyecektir.
- Gerçek tarama öncesinde kullanılacak arayüz, subnet ve IP/MAC bilgileri
  doğrulanacaktır.

## 3. Veri yaşam döngüsü

### 3.1 Örnek veriler

Geliştirme ve otomatik test amacıyla kullanılan veriler:

```text
data/raw/sample/
data/inventory/sample_inventory.csv
reports/sample/
```

Bu veriler gerçek deney sonucu değildir ve raporlarda `SAMPLE` olarak
işaretlenmelidir.

### 3.2 Gerçek veriler

Kullanıcı onayı sonrasında, yalnızca izole Host-only ağdan alınan
çıktılar:

```text
data/raw/real/
data/inventory/real_inventory.csv
reports/real/
```

Gerçek veriler; deney zamanı, ağ aralığı, arayüz ve veri kaynağı gibi
metaverilerle birlikte saklanmalıdır.

## 4. Önerilen mimari

```text
Netdiscover çıktısı ──> parser.py
                             │
CSV cihaz envanteri ──> inventory.py
                             │
                             v
                       compare.py
                             │
                             v
                       report.py
                       ├── CSV
                       └── JSON
```

### Bileşenler

- `parser.py`: Netdiscover metninden IP, MAC ve varsa üretici bilgisini
  ayrıştırır.
- `inventory.py`: CSV envanterini okur ve kayıtları doğrular.
- `compare.py`: Keşfedilen kayıtları beklenen envanterle karşılaştırır.
- `report.py`: Sonuçları CSV ve JSON olarak dışa aktarır.
- `cli.py`: İş akışını komut satırından çalıştırmak için kullanılacaktır.

İlk sürümde harici çalışma zamanı kütüphanesi kullanılmayacak; `csv`,
`json`, `re`, `ipaddress`, `dataclasses`, `argparse` ve `pathlib`
gibi Python standart kütüphane modülleri tercih edilecektir.

## 5. Karşılaştırma sonuçları

Sistem en az şu kategorileri üretmelidir:

- `found`: Beklenen ve keşfedilen cihaz
- `missing`: Envanterde olup keşfedilemeyen cihaz
- `unexpected`: Keşfedilip envanterde bulunmayan cihaz
- `mismatch`: IP veya MAC bilgisi uyuşmayan kayıt
- `duplicate`: Tekrarlanan IP veya MAC kaydı

Başarı oranı:

```text
Bulunan beklenen cihaz / Toplam beklenen cihaz × 100
```

Beklenmeyen cihazlar başarı oranına dahil edilmeyecek, ayrıca
raporlanacaktır.

## 6. Deney aşamaları

1. VMware Host-only ağının doğrulanması
2. Kali ve Debian IP/MAC bilgilerinin envantere kaydedilmesi
3. Kullanılacak Kali arayüzü ve subnet bilgisinin doğrulanması
4. Netdiscover çıktısının kullanıcı onayıyla alınması
5. Ham çıktının kaydedilmesi
6. Ayrıştırma ve envanter karşılaştırması
7. CSV/JSON raporlarının oluşturulması
8. Sonuçların akademik olarak değerlendirilmesi

## 7. Mevcut aşama

AŞAMA 3 kapsamında Python ayrıştırma, envanter karşılaştırma, raporlama
ve komut satırı modülleri geliştirilmiştir. Kullanıcı tarafından sağlanan
ilk gerçek Netdiscover çıktısı değiştirilmeden işlenmiştir.

Uygulama bu aşamada yeni ağ taraması başlatmaz; yalnızca dosyadan okuma
yapar. VMware, Kali ve Debian üzerinde değişiklik yapılmamıştır.
