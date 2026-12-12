# ARP-Based Network Asset Discovery

## Akademik Proje Raporu

### 1. Kapak

**Proje başlığı:** ARP-Based Network Asset Discovery  
**Ders:** [Ders Adı]  
**Öğrenci:** [Ad Soyad]  
**Öğrenci numarası:** [Öğrenci Numarası]  
**Bölüm/Program:** [Bölüm veya Program]  
**Üniversite:** [Üniversite Adı]  
**Öğretim elemanı/Danışman:** [Ad Soyad]  
**Tarih:** [Teslim Tarihi]

> Bu alanlar proje sahibinin bilgileriyle doldurulmalıdır. Raporda kişisel
> bilgiler varsayılarak üretilmemiştir.

---

## 2. Özet

Bu projede, izole bir VMware Host-only laboratuvar ağındaki cihazların ARP
tabanlı olarak keşfedilmesi ve keşif sonuçlarının bilinen cihaz envanteriyle
karşılaştırılması gerçekleştirilmiştir. Tarama aracı olarak Kali Linux
üzerinde Netdiscover kullanılmış; IP, MAC ve üretici bilgileri metin
çıktısından ayrıştırılmıştır. Python uygulaması, keşif sonuçlarını CSV
envanteriyle karşılaştırarak `FOUND`, `MISSING`, `UNEXPECTED`, `MISMATCH`,
`DUPLICATE_IP` ve `DUPLICATE_MAC` durumlarını üretmektedir.

Deneyler, IPv4 tabanlı `192.168.10.0/24` Host-only ağı üzerinde
gerçekleştirilmiştir. IPv6 keşfi ve IPv6 envanter karşılaştırması bu proje
kapsamında uygulanmamıştır.
Normal durumdaki iki taramada üç cihaz keşfedilmiş ve cihaz kümesi
tutarlılığı %100 olmuştur. Debian 13 kapalıyken iki VMware altyapı cihazı
keşfedilmiş, Debian hedefi `MISSING` olarak raporlanmış ve hedef başarı oranı
%0 olmuştur. Debian yeniden açıldıktan sonra üç cihaz keşfedilmiş, Debian
`FOUND` olarak sınıflandırılmış ve hedef başarı oranı %100 olarak
hesaplanmıştır.

Son otomatik doğrulamada 37 test başarıyla tamamlanmıştır. Sonuçlar yalnızca
kurulan VMware Host-only laboratuvarı ve tek beklenen hedef olan Debian 13
için geçerlidir; genel ağ koşullarına veya tüm cihazlara genellenemez.

**Anahtar kelimeler:** ARP, Netdiscover, ağ varlık keşfi, IP/MAC, Host-only
ağ, cihaz envanteri, Python

---

## 3. Abstract

This project implements an ARP-based network asset discovery and inventory
comparison workflow in an isolated VMware Host-only laboratory network.
Netdiscover was used on Kali Linux to obtain IP, MAC address, and vendor
information from ARP-based discovery output. A Python application parses the
output, validates a CSV inventory, compares discovered and expected assets,
and exports CSV and JSON reports.

The laboratory network was the IPv4 network `192.168.10.0/24`. IPv6
discovery and IPv6 inventory comparison were not implemented in this
project. Two normal scans discovered
the same three devices, resulting in 100% device-set consistency. When the
Debian 13 target was offline, two VMware infrastructure devices were found
and Debian was classified as `MISSING`, producing a target discovery rate
of 0%. After Debian was brought back online, it was classified as `FOUND`
with a 100% target discovery rate. Infrastructure devices were excluded
from the target success denominator.

The final automated test suite passed 37 tests. These findings are limited
to the configured Host-only laboratory and the defined Debian target. They
do not establish that Netdiscover can discover every device under general
network conditions.

**Keywords:** ARP, Netdiscover, network asset discovery, IP/MAC, Host-only
network, inventory comparison, Python

---

## 4. Giriş

Yerel ağlarda cihazların hangi IP ve MAC adresleriyle erişilebilir olduğunu
bilmek, varlık envanterinin güncel tutulması açısından önemlidir. Ancak
yerel ağdaki keşif sonuçları doğrudan gerçek cihaz kimliği olarak kabul
edilmemelidir. Bir keşif çıktısının, önceden doğrulanmış envanterle
karşılaştırılması; beklenen cihazların bulunup bulunmadığının ve envanter
dışında görünen cihazların ayrıştırılmasının daha sistematik yapılmasını
sağlar.

Bu projede güvenlik ve deney tekrarlanabilirliği amacıyla fiziksel veya
kurumsal ağ yerine VMware Host-only ağ kullanılmıştır. Kali Linux tarama
makinesi, Debian 13 ise beklenen hedef olarak tanımlanmıştır. VMware VMnet1
adaptörü ve VMware DHCP bileşeni hedef sanal makinelerden ayrı bir
`INFRASTRUCTURE` sınıfında tutulmuştur.

Proje bir IDS, IPS veya kapsamlı ağ güvenliği platformu değildir. Uygulama,
dosyaya kaydedilmiş Netdiscover çıktısını analiz eden ve cihaz envanteriyle
karşılaştıran sınırlı kapsamlı bir analiz uygulamasıdır.

---

## 5. Problem Tanımı

ARP tabanlı bir keşif aracının çıktısı, tek başına aşağıdaki sorulara
doğrudan cevap vermez:

1. Beklenen hedef cihaz keşfedildi mi?
2. Keşfedilen IP ve MAC bilgileri envanterle eşleşiyor mu?
3. Envanterde bulunmayan bir cihaz var mı?
4. Cihaz geçici olarak kapalı mı, yoksa farklı bir IP/MAC ile mi görünüyor?
5. VMware altyapı cihazları hedef cihazlarla karıştırılıyor mu?
6. Aynı IP veya MAC birden fazla kez raporlanıyor mu?

Bu proje, bu soruların dosya tabanlı ve tekrarlanabilir bir karşılaştırma
akışıyla değerlendirilmesini amaçlamaktadır.

---

## 6. Projenin Amacı ve Kapsamı

### 6.1 Amaç

Projenin temel amacı, yalnızca proje sahibine ait sanal makinelerin
bulunduğu izole Host-only ağda:

- Netdiscover çıktısını okumak,
- IP ve MAC adreslerini ayrıştırmak,
- Gerçek cihaz envanterini CSV’den yüklemek,
- Keşif ve envanter kayıtlarını karşılaştırmak,
- Sonuçları sınıflandırmak,
- CSV ve JSON raporları üretmektir.

### 6.2 Kapsam

Çalışma, IPv4 tabanlı `192.168.10.0/24` Host-only laboratuvar ağıyla
sınırlıdır. IPv6 keşfi ve IPv6 adresleri üzerinden envanter karşılaştırması
bu proje kapsamında uygulanmamış, test edilmemiş ve desteklenen bir özellik
olarak sunulmamıştır.

Kapsam dahilindeki işlemler:

- IPv4 ve MAC adresi doğrulama
- MAC adresi normalizasyonu
- Netdiscover satırlarının ayrıştırılması
- CSV envanter doğrulaması
- IP/MAC tam ve kısmi eşleştirme
- Duplicate IP/MAC kontrolü
- Tek tarama ve iki tarama karşılaştırması
- REAL/SAMPLE veri ayrımı
- Raporların UTF-8 biçiminde güvenli üretilmesi

Kapsam dışındaki işlemler:

- Bridged veya fiziksel ağ taraması
- IDS/IPS işlevleri
- Sürekli ağ izleme
- İşletim sistemi veya servis parmak izi çıkarma
- Zafiyet taraması
- IPv6 tabanlı keşif ve IPv6 envanter karşılaştırması
- Otomatik VMware veya sanal makine yönetimi

---

## 7. Kullanılan Teknolojiler

| Teknoloji | Kullanım amacı |
|---|---|
| Python 3.12.10 | Uygulama geliştirme |
| Python standart kütüphanesi | CSV, JSON, IP/MAC, dosya ve CLI işlemleri |
| Pytest 8.x | Otomatik testler |
| Kali Linux | Tarama makinesi |
| Netdiscover | ARP tabanlı keşif |
| Debian 13 | Beklenen hedef sanal makine |
| VMware Workstation | İzole laboratuvar ağı |
| CSV | Cihaz envanteri ve tablo raporu |
| JSON | Yapısal rapor ve metadata |

`pyproject.toml` dosyası Python sürüm aralığını `>=3.12,<3.13` olarak
tanımlar. `requirements.txt` çalışma zamanı bağımlılığı içermez; yalnızca
test amacıyla `pytest>=8.0,<9.0` tanımlar. IPv4 adresi doğrulama ve ağ
nesneleri için Python `ipaddress` modülünün ilgili işlevleri [4], CSV
okuma/yazma işlemleri için `csv` modülü [5] kullanılmıştır.

---

## 8. Teknik Altyapı

### 8.1 ARP protokolü

ARP, bir protokol adresini yerel ağdaki donanım adresiyle eşleştirmek için
kullanılan bir adres çözümleme protokolüdür. RFC 826, protokol adreslerinin
örneğin IP adreslerinin, yerel Ethernet adreslerine dönüştürülmesi için
ARP yaklaşımını tanımlar [1].

Bu projenin bağlamında ARP, aynı yerel ağ segmentindeki IPv4 cihazların
IP/MAC ilişkisinin gözlemlenmesinde kullanılır. ARP yönlendirilebilir bir
genel ağ keşif mekanizması değildir; bu nedenle çalışma Host-only ağ
segmentiyle sınırlıdır.

### 8.2 Netdiscover

Kali Linux dokümantasyonuna göre Netdiscover, ARP isteklerini aktif olarak
gönderebilen ve ARP trafiğini pasif olarak gözlemleyebilen aktif/pasif bir
ağ adres tarayıcısıdır [2]. Projede kullanılan komut:

```bash
sudo netdiscover -i eth0 -r 192.168.10.0/24 -P
```

Burada:

- `-i eth0`: Kali’de kullanılacak arayüzü belirtir.
- `-r 192.168.10.0/24`: taranacak Host-only ağ aralığını belirtir.
- `-P`: aktif tarama sonucunu ayrıştırılabilir biçimde yazdırır.

Netdiscover üretici bilgisini MAC adresinin OUI bölümünden gösterebilir [2].
Bu bilgi cihazın kesin kimliği değildir; aynı üretici bilgisi birden fazla
cihazda görülebilir.

### 8.3 IP ve MAC adresleri

IP adresi ağ katmanında, MAC adresi ise yerel Ethernet erişiminde kullanılan
kimlik bilgisidir. Projede cihaz eşleştirmesi hem IP hem MAC bilgisi
üzerinden yapılır:

- IP ve MAC birlikte eşleşirse envanter kaydıyla tam eşleşme (`FOUND`),
- Yalnızca IP veya yalnızca MAC eşleşirse uyuşmazlık,
- Hiçbiri eşleşmezse beklenmeyen cihaz,
- Beklenen kayıt bulunmazsa eksik cihaz sonucu üretilir.

MAC adresleri karşılaştırmadan önce küçük harfli, iki nokta ayrımlı biçime
normalize edilir.

### 8.4 VMware Host-only ağ yapısı

Broadcom VMware Workstation dokümantasyonuna göre Host-only ağ, host
bilgisayar içinde bulunan ve sanal makine ile host arasında özel bağlantı
sağlayan bir ağdır [3]. Projede bu özellik, fiziksel ağdan ayrılmış
laboratuvar ortamı oluşturmak için kullanılmıştır.

Kullanılan ağ:

```text
192.168.10.0/24
```

VMware VMnet1 ve VMware DHCP, tarama sonucunda görülebilen altyapı
bileşenleridir. Bunlar Debian hedefiyle aynı başarı ölçütüne dahil
edilmemiştir.

---

## 9. Sistem Tasarımı ve Mimari

Sistem dosya tabanlı bir işlem hattı kullanır:

```text
Netdiscover ham çıktısı
          │
          v
      parser.py
          │
          v
DiscoveredAsset kayıtları
          │
CSV envanteri ──> inventory.py
          │
          v
      compare.py
          │
          ├── Tek tarama sonucu
          │
          └── scan_compare.py
                 │
                 v
             report.py
             ├── CSV
             └── JSON
```

### 9.1 Modüller

| Modül | Sorumluluk |
|---|---|
| `parser.py` | Netdiscover satırlarını ayrıştırma, IP/MAC ve vendor çıkarma |
| `inventory.py` | CSV okuma, IP/MAC ve alan doğrulama |
| `compare.py` | Tek tarama ile envanter karşılaştırması |
| `scan_compare.py` | İki taramanın ortak/farklı cihaz karşılaştırması |
| `report.py` | CSV/JSON raporlama ve güvenli dosya yazma |
| `cli.py` | Tek tarama komut satırı akışı |
| `comparison_cli.py` | İki tarama karşılaştırma komut satırı akışı |

### 9.2 Veri sınıfları

Uygulamada temel veriler `dataclass` yapılarıyla temsil edilir:

- `DiscoveredAsset`: keşfedilen IP, MAC ve vendor
- `InventoryAsset`: envanter cihazı, rolü, açıklaması ve beklenme durumu
- `ComparisonRecord`: tek kayıt için karşılaştırma sonucu
- `ComparisonResult`: özet ve sonuç kayıtları
- `ScanComparison`: iki tarama arasındaki karşılaştırma

---

## 10. Uygulama ve Gerçekleştirim

### 10.1 Netdiscover çıktısının ayrıştırılması

`parser.py`, her satırı alanlara ayırır. Geçerli IP adresi ve MAC deseni
bulunduğunda `DiscoveredAsset` üretir. Geçersiz MAC satırları uygulamayı
durdurmaz; uyarı listesine eklenir.

MAC normalizasyonu farklı yazım biçimlerini ortak biçime dönüştürür:

```text
00-0C-29-15-A7-63
00:0c:29:15:a7:63
```

her ikisi de:

```text
00:0c:29:15:a7:63
```

olarak değerlendirilir.

### 10.2 Envanter yönetimi

`inventory.py`, `real_inventory.csv` veya `sample_inventory.csv` dosyasını
okur. Zorunlu alanlar:

```text
asset_name
ip_address
mac_address
```

Ek alanlar:

```text
os
role
description
expected
classification
```

Geçersiz IP/MAC, boş cihaz adı, tekrarlı IP/MAC, geçersiz `expected` veya
geçersiz sınıflandırma reddedilir.

Bu IPv4 doğrulaması ve CSV alanlarının okunması Python standart
kütüphanesindeki `ipaddress` ve `csv` modülleriyle gerçekleştirilir [4][5].

### 10.3 IP/MAC karşılaştırması

Karşılaştırma sırası:

1. Aynı IP ve aynı MAC aranır.
2. Yalnızca IP eşleşiyorsa IP/MAC uyuşmazlığı raporlanır.
3. Yalnızca MAC eşleşiyorsa IP/MAC uyuşmazlığı raporlanır.
4. `expected=true` olan beklenen kayıt bulunamazsa `MISSING` üretilir.
5. Envanterde karşılığı olmayan keşif kaydı `UNEXPECTED` olur.

### 10.4 Karşılaştırma durumları

| Durum | Anlamı |
|---|---|
| `FOUND` | Keşfedilen cihazın IP ve MAC bilgileri envanterdeki bir kayıtla tam eşleşti |
| `MISSING` | `expected=true` cihaz keşfedilemedi |
| `UNEXPECTED` | Keşfedildi ancak envanterde eşleşen kayıt yok |
| `MISMATCH` | IP veya MAC bilgilerinden yalnızca biri eşleşti |
| `DUPLICATE_IP` | Aynı IP birden fazla keşif kaydında görüldü |
| `DUPLICATE_MAC` | Aynı MAC birden fazla IP ile görüldü |

`FOUND` durumu, tek başına hedef başarı oranı değildir. `FOUND`, keşfedilen
bir cihazın IP ve MAC bilgilerinin envanterdeki bir kayıtla tam eşleşerek
bulunduğunu ifade eder. Bu nedenle `expected=false` olan VMware altyapı
cihazları da `FOUND` olabilir; ancak bu durum hedef cihaz keşfinin başarılı
olduğu anlamına gelmez.

Hedef başarı oranı yalnızca `expected=true` olarak işaretlenmiş hedef
cihazlar üzerinden hesaplanır:

```text
Bulunan expected cihaz sayısı
--------------------------------------- × 100
Toplam expected cihaz sayısı
```

Bu projede payda, `expected=true` olarak işaretlenmiş tek Debian 13
hedefinden oluşur. VMware altyapı cihazlarının `FOUND` olması hedef keşif
başarısı sayılmaz; bu cihazlar hedef başarı oranının paydasına ve bulunan
beklenen hedef sayacına dahil edilmez. Dolayısıyla raporlarda gösterilen
`FOUND` kayıt sayısı ile hedef başarı oranı birbirinin yerine kullanılamaz.

### 10.5 Duplicate kontrolleri

Netdiscover çıktısında aynı IP tekrarlandığında `DUPLICATE_IP`, aynı MAC
birden fazla IP ile eşleştiğinde `DUPLICATE_MAC` üretilir. Duplicate
kayıtlar normal eşleşme olarak sessizce kabul edilmez.

Bu kontrol; sanal makine klonlama, yanlış yapılandırma, MAC çakışması veya
bozuk/tekrarlı çıktı gibi durumların fark edilmesine yardımcı olur. Ancak
duplicate sonucu tek başına kayıtların aynı fiziksel cihaz olduğunu kanıtlamaz.

### 10.6 CSV ve JSON raporlama

Raporlar:

```text
reports/real/
reports/sample/
```

altında tutulur. CSV ve JSON dosyaları UTF-8 BOM ile yazılır; JSON
üretiminde `ensure_ascii=False` kullanılır. Böylece Türkçe açıklamalar
korunur ve Windows PowerShell ile okunabilirlik artırılır.

Rapor dosyalarının üzerine yazılmaz. CSV ve JSON birlikte geçici dosyalara
yazılır; üretim sırasında hata oluşursa kalıcı yarım rapor bırakılmaması
amaçlanır.

### 10.7 REAL/SAMPLE ayrımı

Gerçek veriler:

```text
data/raw/real/
data/inventory/real_inventory.csv
reports/real/
```

Örnek veriler:

```text
data/raw/sample/
data/inventory/sample_inventory.csv
reports/sample/
```

CLI’lar veri türü ile dosya ve çıktı yollarının uyumunu kontrol eder.
Örnek veriler gerçek deney sonucu olarak sunulmaz.

---

## 11. Deneysel Kurulum ve Yöntem

### 11.1 Laboratuvar cihaz envanteri

| Cihaz | IP adresi | MAC adresi | Arayüz/Rol | Sınıf | Beklenen |
|---|---|---|---|---|---|
| Kali Linux | `192.168.10.128` | `00:0c:29:34:1e:43` | `eth0` / scanner | `EXPECTED_HOST` | Hayır |
| Debian 13 | `192.168.10.129` | `00:0c:29:15:a7:63` | `ens33` / target | `EXPECTED_HOST` | Evet |
| VMware VMnet1 | `192.168.10.1` | `00:50:56:c0:00:01` | altyapı | `INFRASTRUCTURE` | Hayır |
| VMware DHCP | `192.168.10.254` | `00:50:56:fa:51:ab` | altyapı | `INFRASTRUCTURE` | Hayır |

### 11.2 Deney akışı

1. VMware Host-only ağının kullanıldığı doğrulandı.
2. Kali ve Debian aynı `192.168.10.0/24` ağına alındı.
3. Kali’de tarama arayüzü `eth0` olarak belirlendi.
4. Netdiscover çıktıları ayrı gerçek veri dosyalarına kaydedildi.
5. Gerçek envanter CSV’siyle karşılaştırma yapıldı.
6. CSV ve JSON raporlar üretildi.
7. Debian açık ve kapalı durumları karşılaştırıldı.

Gerçek taramalar yalnızca proje sahibine ait VMware Host-only laboratuvarında
yapılmıştır. Bridged veya fiziksel Wi-Fi ağı kullanılmamıştır.

### 11.3 Görsel yer tutucuları

Gerçek ekran görüntüsü proje kaynaklarında bulunmadığı için sahte ekran
görüntüsü eklenmemiştir.

> **Şekil 1. VMware Host-only ağ yapılandırması — yer tutucusu.** VMware
> Workstation üzerinde Kali Linux ve Debian 13 sanal makinelerinin aynı
> `192.168.10.0/24` Host-only ağına bağlı olduğunu gösteren gerçek ekran
> görüntüsü teslim öncesinde buraya eklenmelidir.

> **Şekil 2. Kali Netdiscover normal tarama çıktısı — yer tutucusu.** Kali
> terminalinde `netdiscover -i eth0 -r 192.168.10.0/24 -P` komutu ile
> gerçekleştirilen normal taramaya ait gerçek ekran görüntüsü buraya
> eklenmelidir.

> **Şekil 3. Debian kapalıyken tarama çıktısı — yer tutucusu.** Debian 13
> kapalı durumdayken Kali terminalinde yalnızca VMware altyapı cihazlarının
> görüldüğü gerçek tarama ekran görüntüsü buraya eklenmelidir.

> **Şekil 4. Debian yeniden açıldıktan sonraki tarama çıktısı — yer
> tutucusu.** Debian 13 yeniden erişilebilir durumdayken hedefin
> `192.168.10.129` adresiyle göründüğü gerçek tarama ekran görüntüsü buraya
> eklenmelidir.

> **Şekil 5. Python CLI rapor çıktısı — yer tutucusu.** Python CLI
> çalıştırıldığında veri türü, ayrıştırılan cihaz sayısı ve hedef başarı
> oranını gösteren gerçek terminal çıktısı buraya eklenmelidir.

> **Şekil 6. Otomatik test sonucu — yer tutucusu.** `python -m pytest -q`
> komutunun `37 passed` sonucunu gösteren gerçek terminal ekran görüntüsü
> buraya eklenmelidir.

---

## 12. Deney Sonuçları

### 12.1 Deney senaryoları

| Senaryo | Ham veri | Beklenen davranış |
|---|---|---|
| İlk normal tarama | `netdiscover-first-scan.txt` | Debian `FOUND` |
| İkinci normal tarama | `netdiscover-second.txt` | Aynı cihaz kümesi |
| Debian kapalı | `debian-offline-scan.txt` | Debian `MISSING` |
| Debian yeniden açıldı | `debian-online-recovery-scan.txt` | Debian `FOUND` |
| Duplicate IP/MAC | SAMPLE verileri | Duplicate durumlarının işaretlenmesi |

### 12.2 Gerçek deney sonuçları

| Deney | Bulunan cihaz | Debian durumu | Beklenen hedef | Bulunan hedef | Beklenen hedef keşif başarısı |
|---|---:|---|---:|---:|---:|
| İlk normal tarama | 3 | `FOUND` | 1 | 1 | %100 |
| İkinci normal tarama | 3 | `FOUND` | 1 | 1 | %100 |
| Debian kapalı | 2 | `MISSING` | 1 | 0 | %0 |
| Debian yeniden açıldı | 3 | `FOUND` | 1 | 1 | %100 |

Tablodaki “Beklenen hedef keşif başarısı” sütunu yalnızca `expected=true`
hedefleri gösterir; tüm `FOUND` kayıtlarının oranı değildir. Normal
taramalarda ortak cihaz sayısı 3, yalnızca ilk taramada bulunan cihaz
sayısı 0 ve yalnızca ikinci taramada bulunan cihaz sayısı 0 olmuştur. IP,
MAC ve tam IP/MAC eşleşmelerinin her biri 3 kayıt için gerçekleşmiş, cihaz
kümesi tutarlılığı %100 hesaplanmıştır.

### 12.3 Sonuçların yorumu

Debian kapalıyken ARP yanıtı alınamadığı için hedef `MISSING` olarak
raporlanmıştır. Debian yeniden açıldığında aynı IP ve MAC bilgileriyle
yeniden `FOUND` durumuna geçmiştir. Bu sonuç, cihazın erişilebilirlik
durumunun ARP tabanlı keşif sonucunu doğrudan etkilediğini göstermektedir.

VMware VMnet1 ve VMware DHCP cihazları iki durumda da altyapı cihazı olarak
görülmüş ve envanter IP/MAC bilgileriyle eşleştikleri için `FOUND` olarak
raporlanmıştır. Ancak `expected=false` olduklarından bu `FOUND` kayıtları
Debian hedef keşif başarısı anlamına gelmez ve hedef başarı oranının
paydasına dahil edilmez.

Bu deneyler şunları göstermektedir:

- Tanımlanan Debian hedefi açıkken keşfedilebilmiştir.
- Hedef kapalıyken uygulama `MISSING` sonucu üretmiştir.
- Hedef yeniden erişilebilir olduğunda `FOUND` sonucu üretilmiştir.
- Aynı laboratuvar koşullarındaki iki normal tarama aynı cihaz kümesini
  üretmiştir.

Bu deneyler şunları kanıtlamamaktadır:

- Netdiscover’ın tüm ağlardaki tüm cihazları keşfedeceğini,
- Kapalı veya ARP yanıtı vermeyen cihazların tespit edilebileceğini,
- İki tekrar sonucunun istatistiksel olarak tüm ağ koşullarını temsil
  ettiğini,
- Üretici bilgisinin kesin cihaz kimliği olduğunu.

---

## 13. Test ve Doğrulama

### 13.1 Otomatik test sonucu

Son test komutu:

```powershell
python -m pytest -q
```

Sonuç:

```text
37 passed
```

### 13.2 Test kapsamı

Testler aşağıdaki davranışları kapsar. Test çerçevesi olarak kullanılan
pytest’in test keşfi ve çalıştırma yaklaşımı resmi pytest dokümantasyonuyla
uyumludur [6]:

- Netdiscover çıktısı ayrıştırma
- MAC normalizasyonu
- Bozuk satır yönetimi
- Duplicate IP/MAC tespiti
- Geçerli ve geçersiz envanter kayıtları
- Tam eşleşme
- Eksik cihaz
- Beklenmeyen cihaz
- IP/MAC uyuşmazlığı
- Altyapı cihazlarının hedef oranına dahil edilmemesi
- REAL/SAMPLE yol ayrımı
- CSV/JSON UTF-8 raporları
- Raporların üzerine yazılmasının engellenmesi
- Yarım rapor üretiminde geçici dosyaların temizlenmesi
- Eksik dosya ve hatalı CLI parametreleri
- İki tarama karşılaştırması

Testler gerçek ağ taraması başlatmaz. Gerçek ham dosyalar ve mevcut raporlar
test çalıştırma sırasında değiştirilmez.

---

## 14. Güvenlik ve Sınırlılıklar

### 14.1 Güvenlik sınırları

- Tarama yalnızca `192.168.10.0/24` Host-only ağıyla sınırlıdır.
- Kullanılan Kali arayüzü `eth0`’dır.
- Bridged, NAT, VMnet8 ve fiziksel Wi-Fi üzerinde tarama yapılmamıştır.
- Yalnızca proje sahibine ait sanal makineler kullanılmıştır.
- Gerçek ve örnek veriler ayrı klasörlerde tutulmuştur.
- Yeni gerçek tarama veya sanal makine değişikliği uygulama tarafından
  otomatik yapılmaz.

### 14.2 Teknik sınırlılıklar

1. **Yerel segment sınırlaması:** ARP, aynı yerel ağ segmentindeki adres
   çözümleme ilişkileri için kullanılır. Yönlendiriciler üzerinden genel
   ağ keşfi sağlamaz.
2. **Kapalı cihazlar:** Kapalı veya ARP yanıtı vermeyen cihazlar
   keşfedilemeyebilir. `MISSING`, cihazın kesin olarak mevcut olmadığı
   anlamına gelmez.
3. **IP/MAC değişikliği:** DHCP yenilemesi, sanal makine klonlama veya
   manuel yapılandırma IP/MAC eşleşmesini değiştirebilir.
4. **Vendor bilgisi:** Netdiscover üretici bilgisini OUI tablosundan
   gösterebilir; bu bilgi kesin cihaz kimliği değildir.
5. **Kali’nin görünmemesi:** Tarama yapan Kali makinesi kendi çıktısında
   görünmeyebilir. Bu nedenle Kali hedef başarı hesabına dahil edilmemiştir.
6. **Örneklem sınırlılığı:** İki normal tarama ve tek hedef cihaz, genel
   ağlar hakkında istatistiksel genelleme yapmak için yeterli değildir.
7. **Metadata doğrulaması:** CLI, ağ ve arayüz değerlerinin biçimini
   doğrular; gerçekten aktif arayüzün veya VMware yapılandırmasının
   doğruluğunu denetlemez.
8. **IPv6 kapsamı:** Deney ve uygulama akışı IPv4 tabanlı
   `192.168.10.0/24` laboratuvarıyla sınırlıdır. IPv6 keşfi ve IPv6
   envanter karşılaştırması bu proje kapsamında uygulanmamıştır.
9. **Duplicate yorumu:** Duplicate IP/MAC uyarısı veri tutarsızlığını
   gösterir; fiziksel cihaz kimliğini tek başına kanıtlamaz.

---

## 15. Sonuç ve Gelecek Çalışmalar

Bu projede, izole VMware Host-only ağda Netdiscover ile alınan ARP tabanlı
keşif çıktılarının Python ile işlenmesi ve gerçek cihaz envanteriyle
karşılaştırılması gerçekleştirilmiştir. Uygulama, hedef cihazın erişilebilir
olduğu durumda `FOUND`, kapalı olduğu durumda `MISSING` sonucu üretmiş;
altyapı cihazlarını hedeflerden ayırmış ve normal taramaların aynı cihaz
kümesini verdiğini göstermiştir.

Projenin en önemli sonucu, hedef başarı oranının yalnızca
`expected=true` cihazlar üzerinden hesaplanmasının deney yorumunu
netleştirmesidir. VMware VMnet1 ve DHCP gibi altyapı bileşenlerinin başarı
oranına dahil edilmemesi, hedef keşfi ile ağ altyapısı gözlemini birbirinden
ayırmıştır.

Bununla birlikte sonuçlar yalnızca tek bir izole ağ ve tek beklenen hedef
üzerindeki deneylere dayanmaktadır. Bu nedenle Netdiscover’ın genel ağlarda
veya tüm cihaz durumlarında %100 başarılı olduğu iddia edilmemelidir.

Gelecekte:

- Daha fazla hedef cihazla deney yapılabilir.
- Farklı ağ yükü ve tekrar sayıları incelenebilir.
- Deney zamanı, ham dosya hash’i ve ortam metadata’sı otomatik tutulabilir.
- Duplicate olaylarının nedeni için sanal makine ve DHCP kayıtları
  birlikte analiz edilebilir.
- Precision, recall ve yanlış pozitif oranı gibi ek ölçütler eklenebilir.
- Farklı Netdiscover çıktı biçimleri için parser kapsamı genişletilebilir.

---

## 16. Kaynakça

[1] Plummer, D. C. (1982). *An Ethernet Address Resolution Protocol:
Or Converting Network Protocol Addresses to 48.bit Ethernet Address for
Transmission on Ethernet Hardware*. RFC 826, RFC Editor.
https://www.rfc-editor.org/rfc/rfc826

[2] Kali Linux. (t.y.). *netdiscover — Active/passive network address
scanner using ARP requests*. Kali Tools.
https://www.kali.org/tools/netdiscover/

[3] Broadcom Inc. (2025). *Understanding Common Networking Configurations*.
VMware Workstation Pro 17.0 Documentation.
https://techdocs.broadcom.com/us/en/vmware-cis/desktop-hypervisors/workstation-pro/17-0/using-vmware-workstation-pro/configuring-network-connections/understanding-common-networking-configurations.html

[4] Python Software Foundation. (t.y.). *`ipaddress` — IPv4/IPv6
manipulation library*. Python 3 Standard Library Documentation.
https://docs.python.org/3/library/ipaddress.html

[5] Python Software Foundation. (t.y.). *`csv` — CSV file reading and
writing*. Python 3 Standard Library Documentation.
https://docs.python.org/3/library/csv.html

[6] pytest Development Team. (t.y.). *Get Started — pytest documentation*.
https://docs.pytest.org/en/stable/getting-started.html

**Erişim tarihi:** 12 Aralık 2026.

> Kaynakça, teknik açıklamalarla ilişkilendirilmiş doğrulanabilir resmi
> dokümantasyon ve RFC kaynaklarından oluşturulmuştur. Projeye özel deney
> verileri ise `docs/findings.md` ve `data/raw/real/` altındaki proje
> kayıtlarına dayanmaktadır.

---

## 17. Eksik ve Doğrulanması Gereken Bilgiler

Teslimden önce aşağıdaki alanlar proje sahibi veya ders sorumlusu tarafından
tamamlanmalı/doğrulanmalıdır:

- Kapak sayfasındaki öğrenci, öğrenci numarası, bölüm, üniversite, danışman
  ve teslim tarihi.
- Dersin ve kurumun istediği kapak biçimi, yazı tipi ve sayfa düzeni.
- Deneylerde kullanılan Netdiscover sürümü ve çalıştırılan kesin komut.
  Proje kayıtlarında deney makinesine ait Netdiscover sürümü bulunmamaktadır;
  Kali’nin güncel araç sayfasında görülen `0.21` değeri deney makinesinin
  sürümü olarak kabul edilmemelidir.
- Deney tarihleri, saatleri ve VMware Workstation sürümü.
- Gerçek ekran görüntüleri gerekiyorsa, Şekil 1–6 yer tutucularının gerçek
  görsellerle değiştirilmesi.
- `docs/findings.md` ile gerçek ham dosyaların son teslim öncesi
  bütünlüğünün yeniden kontrol edilmesi.
- Kaynakça biçiminin (APA, IEEE veya kurum şablonu) ders kurallarına göre
  uyarlanması.

Bu raporda doğrulanmamış kişisel bilgi, ekran görüntüsü, deney istatistiği,
DOI veya ek bibliyografik ayrıntı üretilmemiştir.
