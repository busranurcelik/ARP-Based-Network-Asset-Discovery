# Deney Bulguları: first-scan

## Deney bilgileri

- Veri türü: `REAL`
- Deney adı: `first-scan`
- Ağ: `192.168.10.0/24`
- Arayüz: `eth0`
- Tarama aracı: Netdiscover
- Tarama yapan makine: Kali Linux
- Beklenen hedef: Debian 13

## Doğrulanmış envanter

| IP | MAC | Kimlik | Sınıf |
|---|---|---|---|
| 192.168.10.128 | 00:0C:29:34:1E:43 | Kali Linux | EXPECTED_HOST |
| 192.168.10.129 | 00:0C:29:15:A7:63 | Debian 13 | EXPECTED_HOST |
| 192.168.10.1 | 00:50:56:C0:00:01 | Windows VMware VMnet1 adaptörü | INFRASTRUCTURE |
| 192.168.10.254 | 00:50:56:FA:51:AB | VMware DHCP sunucusu | INFRASTRUCTURE |

192.168.10.1 ve 192.168.10.254, Windows `ipconfig /all` karşılaştırmasıyla
VMware altyapı bileşenleri olarak doğrulanmıştır. Bunlar sanal makine veya
beklenen hedef olarak sınıflandırılmayacaktır.

## İlk Netdiscover sonucu

Debian 13, `192.168.10.129` ve
`00:0c:29:15:a7:63` bilgileriyle gerçek envanterle tam eşleşmiştir.

Kali, taramayı yapan makine olduğu için Netdiscover çıktısında görünmemiştir.
Bu durum hata veya `MISSING` sonucu sayılmayacaktır. Başarı oranı yalnızca
keşfedilmesi beklenen hedef makineler, bu deneyde Debian 13, üzerinden
hesaplanacaktır.

İlk gerçek ham çıktı değiştirilmeden şu dosyada saklanmıştır:

```text
data/raw/real/netdiscover-first-scan.txt
```

## Entegrasyon testi

İlk gerçek çıktı CLI üzerinden yeniden işlenmiştir; yeni bir ağ taraması
yapılmamıştır.

- Ayrıştırılan cihaz sayısı: `3`
- Beklenen hedef sayısı: `1`
- Bulunan beklenen hedef sayısı: `1`
- Başarı oranı: `%100`
- Ayrıştırma uyarısı: `0`

CSV ve JSON raporları şu klasördedir:

```text
reports/real/first-scan/
```

Her iki rapor da `REAL`, `first-scan`, `192.168.10.0/24` ve `eth0`
metaverilerini taşır. Altyapı cihazları raporda `FOUND` durumuyla yer
alır ancak başarı oranının paydasına dahil edilmez.

## SAMPLE senaryo testleri

Gerçek raporlara karıştırılmadan aşağıdaki örnek senaryolar çalıştırılmıştır:

| Senaryo | Sonuç |
|---|---|
| Debian kapalı | `MISSING`, başarı `%0` |
| Beklenmeyen cihaz | `MISSING` + `UNEXPECTED` |
| IP/MAC uyuşmazlığı | `MISMATCH` |

Örnek ham veriler `data/raw/sample/`, çıktılar
`reports/sample/` altındadır ve JSON/CSV metadata alanında `SAMPLE`
olarak işaretlenmiştir.

## Netdiscover sınırlılıkları

- ARP tabanlı olduğundan yalnızca aynı yerel ağ segmentindeki cihazları
  keşfetmek için uygundur.
- Tarama yapan Kali makinesi kendi adresini sonuçlarda göstermeyebilir;
  bu nedenle scanner cihazı ayrıca envanterden değerlendirilmelidir.
- Cihazın ARP yanıtı vermemesi, kapalı olması veya ağ yapılandırması
  nedeniyle gerçek cihaz keşfedilemeyebilir.
- Üretici bilgisi kimlik doğrulaması değildir; aynı üretici bilgisi
  farklı cihazlarda görülebilir.
- VMware VMnet adaptörü ve DHCP gibi altyapı bileşenleri sonuçlarda
  görünebilir. Bunlar hedef sanal makinelerden ayrı sınıflandırılmalıdır.
- IP/MAC değişiklikleri, sanal makine klonlama ve DHCP yenilemeleri
  envanterin güncel tutulmasını gerektirir.

İkinci gerçek tarama AŞAMA 5 kapsamında, kullanıcı tarafından sağlanan
dosya üzerinden analiz edilmiştir.

## İkinci gerçek deney: second-scan

İkinci çıktı dosyası doğrulanmış ve okunabilir durumdadır:

```text
data/raw/real/netdiscover-second.txt
```

Dosyada üç geçerli Netdiscover cihaz satırı bulunmuş, ayrıştırma uyarısı
oluşmamıştır. İlk tarama dosyası değiştirilmemiştir.

SHA-256 özetleri:

| Dosya | SHA-256 |
|---|---|
| `netdiscover-first-scan.txt` | `84B9E6FB46A7299C80EEF4E09A4939F241B3B878DD21947C03C7E48DCB5DCCDE` |
| `netdiscover-second.txt` | `D344C1ED297A1150189A2543F91189255E3584D0A7F729E2CACBA068BBBBD7CA` |

İki dosyanın farklı SHA-256 özetlerine sahip olması, dosyaların birbirinden
ayrı tutulduğunu gösterir; cihaz kayıtları ise aynı kümededir.

## Karşılaştırmalı sonuç

| Ölçüm | first-scan | second-scan |
|---|---:|---:|
| Cihaz sayısı | 3 | 3 |
| Beklenen hedef sayısı | 1 | 1 |
| Bulunan beklenen hedef | 1 | 1 |
| Hedef keşif başarısı | %100 | %100 |

Karşılaştırma:

- Ortak cihaz sayısı: `3`
- Yalnızca ilk taramada bulunan: `0`
- Yalnızca ikinci taramada bulunan: `0`
- IP eşleşmesi: `3`
- MAC eşleşmesi: `3`
- Tam IP/MAC eşleşmesi: `3`
- Cihaz kümesi tutarlılığı: `%100`
- Debian 13: iki taramada da `FOUND`

Karşılaştırmalı raporlar:

```text
reports/real/second-scan/
reports/real/scan-comparison/
```

## Tekrarlanabilirlik değerlendirmesi

İki gerçek deney aynı üç cihazı, aynı IP adreslerini ve aynı MAC adreslerini
üretmiştir. Bu izole Host-only laboratuvar koşullarında gözlemlenen sonuçlar
arasında tam tutarlılık olduğunu gösterir.

Bununla birlikte yalnızca iki deney yapılmıştır. Bu sonuç, Netdiscover'ın
her ağ koşulunda veya tüm ağlarda %100 başarılı olduğunu kanıtlamaz.
Sonuç; ağ segmenti, cihazların açık olması, ARP yanıtları ve mevcut VMware
laboratuvar yapılandırmasıyla sınırlıdır.

## REAL/SAMPLE karşılaştırma CLI güvenlik kontrolü

`comparison_cli.py`, `--data-type` değerine göre envanter dosyasını da
doğrular:

- `REAL` yalnızca `data/inventory/real_inventory.csv`
- `SAMPLE` yalnızca `data/inventory/sample_inventory.csv`

Uyumsuz envanter yolu işleme başlamadan önce anlaşılır bir hata ile
reddedilir. Tarama ve çıktı klasörlerinin mevcut `REAL`/`SAMPLE` kontrolleri
korunmuştur.

## Duplicate veri doğrulaması

Netdiscover çıktısında aynı IP birden fazla kez görülürse kayıtlar
`DUPLICATE_IP` olarak işaretlenir. Aynı MAC adresi birden fazla IP ile
eşleşirse kayıtlar `DUPLICATE_MAC` olarak işaretlenir. Bu kayıtlar normal
`FOUND` veya `UNEXPECTED` eşleşmesi olarak sessizce işlenmez ve hedef başarı
oranına dahil edilmez.

Envanter CSV’si okunurken tekrarlı IP veya MAC, boş `asset_name`, geçersiz
`classification` ve geçersiz `expected` değerleri reddedilir. Bu kontroller
özellikle sanal ağlarda MAC çakışmalarının ve yanlış envanter kayıtlarının
gizlenmesini önler.

Duplicate tespiti bir veri tutarlılığı kontrolüdür; tek başına cihazın
gerçekten aynı fiziksel veya sanal cihaz olduğunu kanıtlamaz. DHCP
değişiklikleri, sanal makine klonları ve manuel ağ yapılandırmaları
incelenmeden duplicate kayıtların nedeni kesinleştirilemez.

## Rapor güvenliği ve CLI hata yönetimi

CSV ve JSON raporları mevcut dosyaların üzerine yazılmaz. Tek tarama ve iki
tarama karşılaştırma CLI’ları rapor çiftini geçici dosyalara yazar; CSV veya
JSON üretimi başarısız olursa geçici dosyalar temizlenir ve kalıcı yarım
rapor bırakılmaz.

Eksik veya okunamayan ham tarama/envanter dosyaları, hatalı CSV biçimi,
geçersiz IPv4 CIDR, boş veya hatalı arayüz adı, yazma izni problemi ve
mevcut rapor dosyaları kullanıcıya `HATA` mesajıyla bildirilir. Bu
durumlarda CLI sıfırdan farklı çıkış koduyla sonlanır.

`--network` ve `--interface` yalnızca biçimsel olarak doğrulanır ve rapor
metadata’sına yazılır. CLI gerçek ağ arayüzünü, aktif VMware adaptörünü
veya taramanın gerçekten belirtilen ağda yapıldığını denetlemez. Gerçek ağ
güvenliği, Kali/VMware yapılandırmasının kullanıcı tarafından doğrulanmasına
bağlıdır.

## AŞAMA 6 – Kontrollü Gerçek Ağ Testleri

### Debian kapalı deneyi

- Ham dosya: `data/raw/real/debian-offline-scan.txt`
- Bulunan cihaz sayısı: `2`
- Debian 13: `MISSING`
- Beklenen hedef sayısı: `1`
- Bulunan hedef sayısı: `0`
- Başarı oranı: `%0`
- VMware altyapı cihazı: `2`

Debian kapalıyken yalnızca VMware VMnet1 ve VMware DHCP cihazları
keşfedilmiştir. Debian'ın keşfedilememesi `MISSING` olarak sınıflandırılmıştır.

### Debian yeniden açıldı deneyi

- Ham dosya: `data/raw/real/debian-online-recovery-scan.txt`
- Bulunan cihaz sayısı: `3`
- Debian 13: `FOUND`
- Beklenen hedef sayısı: `1`
- Bulunan hedef sayısı: `1`
- Başarı oranı: `%100`
- VMware altyapı cihazı: `2`
- Debian MAC adresi: `00:0c:29:15:a7:63`

Debian yeniden açıldıktan sonra beklenen IP ve MAC bilgileriyle yeniden
keşfedilmiştir. VMware altyapı cihazları hedef keşif başarı oranından
hariç tutulmuştur.

### Akademik değerlendirme

Kontrollü Host-only deneyinde cihaz kapalıyken `MISSING`, yeniden
erişilebilir olduğunda `FOUND` sonucu üretilmiştir. Bu gözlem yalnızca
kurulan VMware Host-only laboratuvarı, `192.168.10.0/24` ağı ve tanımlanan
Debian 13 hedefi için geçerlidir. Tekrarlanan deneyler, genel ağlardaki
tüm cihazların Netdiscover tarafından kesin olarak keşfedileceğini
kanıtlamaz.

### Raporlama kodlaması

CSV ve JSON raporları UTF-8 BOM ile yazılmaktadır. Bu biçim UTF-8
karakterleri korurken Windows PowerShell üzerinden okunabilirliği artırır.
JSON üretiminde `ensure_ascii=False` kullanılmakta, Türkçe karakterler
`\u` kaçışlarına dönüştürülmemektedir. Ham Netdiscover dosyaları bu
kodlama değişikliğinden etkilenmemiştir.

## Son doğrulama ve teslim durumu

AŞAMA 10 kapsamında mevcut test paketi Python 3.12.10 sanal ortamında
çalıştırılmıştır:

```text
37 passed in 0.33s
```

Test çalıştırma sırasında gerçek ham dosyalar ve mevcut raporlar
değiştirilmemiştir. Testler geçici test dizinlerini kullanır.

Proje dokümantasyonu:

- `README.md`: amaç, kurulum, CLI, test ve güvenlik sınırları
- `docs/experiment-plan.md`: mimari ve deney planı
- `docs/experiment-guide.md`: uygulamalı deney kullanım kılavuzu
- `docs/findings.md`: gerçek deney bulguları ve akademik değerlendirme

Son teknik durumda gerçek ve örnek veriler ayrıdır, duplicate kontrolleri
uygulanır, raporlar üzerine yazılmaz ve CLI hataları kullanıcıya anlaşılır
biçimde bildirilir.
