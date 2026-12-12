# Deney Kullanım Kılavuzu

Bu kılavuz, ARP-Based Network Asset Discovery projesinde uygulanan
laboratuvar deney akışını açıklar. Deneyler yalnızca VMware Host-only
laboratuvar ağı içindir.

## 1. VMware Host-only ağının hazırlanması

Kullanılan laboratuvar ağı:

```text
192.168.10.0/24
```

Sanal makinelerin ağ adaptörleri aynı VMware Host-only ağına bağlanır.
Bridged, NAT, VMnet8 veya fiziksel Wi-Fi ağı tarama ağı olarak kullanılmaz.

Deneylerde doğrulanan cihazlar:

| Cihaz | IP | MAC | Arayüz/Rol |
|---|---|---|---|
| Kali Linux | `192.168.10.128` | `00:0c:29:34:1e:43` | `eth0` / scanner |
| Debian 13 | `192.168.10.129` | `00:0c:29:15:a7:63` | `ens33` / expected target |
| VMware VMnet1 | `192.168.10.1` | `00:50:56:c0:00:01` | infrastructure |
| VMware DHCP | `192.168.10.254` | `00:50:56:fa:51:ab` | infrastructure |

## 2. Sanal makinelerin görevleri

- Kali Linux, Netdiscover taramasını yapan scanner makinesidir.
- Debian 13, keşfedilmesi beklenen hedef makinedir.
- VMnet1 ve VMware DHCP, hedef olmayan altyapı bileşenleridir.

Kali’nin kendi tarama çıktısında görünmemesi hata olarak değerlendirilmez;
gerçek envanterde `expected=false` olarak tutulur.

## 3. Netdiscover kullanımı

Bu proje Netdiscover paketini kurmaz. Deneylerde Kali üzerinde mevcut olan
Netdiscover kullanılmıştır; paket kurulumu bu proje kapsamında
gerçekleştirilmemiştir.

Kullanılan tarama komutu:

```bash
sudo netdiscover -i eth0 -r 192.168.10.0/24 -P
```

Yalnızca `eth0` ve `192.168.10.0/24` Host-only ağı kullanılmalıdır.

## 4. Ham verilerin saklanması

Gerçek Netdiscover çıktıları:

```text
data/raw/real/
```

Örnek geliştirme verileri:

```text
data/raw/sample/
```

Gerçek dosyalar:

```text
netdiscover-first-scan.txt
netdiscover-second.txt
debian-offline-scan.txt
debian-online-recovery-scan.txt
```

İlk ve sonraki gerçek ham dosyalar değiştirilmez; her deney ayrı dosyada
saklanır.

## 5. Kali’den Windows’a veri aktarımı

Deneylerde proje dosyaları Windows Masaüstü klasöründe tutulur:

```text
C:\Users\Busra\Desktop\ARP-Asset-Inventory
```

Kali ile Windows arasında VMware Shared Folder yöntemi kullanılabilir.
Kali’deki çıktı, paylaşılan klasör üzerinden Windows’taki şu konuma
aktarılır:

```text
data/raw/real/<deney-adi>.txt
```

Paylaşılan klasörün Kali’deki gerçek bağlama yolu VMware yapılandırmasına
bağlıdır; bu kılavuz belirli bir Kali mount yolu varsaymaz.

## 6. Python CLI ile rapor üretme

Windows PowerShell’de proje kök dizininde sanal ortam etkinleştirildikten
sonra tek tarama raporu:

```powershell
python -m arp_inventory.cli `
  --scan data\raw\real\debian-online-recovery-scan.txt `
  --inventory data\inventory\real_inventory.csv `
  --output-dir reports\real\debian-online-recovery `
  --data-type REAL `
  --experiment debian-online-recovery `
  --network 192.168.10.0/24 `
  --interface eth0
```

CLI şu dosyaları üretir:

```text
comparison.csv
comparison.json
```

Mevcut raporlar üzerine yazılmaz. Aynı rapor yolu daha önce kullanılmışsa
CLI hata verir.

## 7. Debian açık/kapalı deneyi

### Debian kapalı durumu

Bu deney kullanıcı onayıyla Debian’ın kapatılması sonrasında yapılmıştır.
Kali’den aynı Host-only ağ taranmış ve çıktı şu dosyada saklanmıştır:

```text
data/raw/real/debian-offline-scan.txt
```

Sonuç:

- VMware altyapı cihazları bulundu.
- Debian bulunamadı.
- Debian `MISSING` olarak raporlandı.
- Hedef başarı oranı `%0` oldu.

### Debian yeniden açıldıktan sonra

Debian yeniden erişilebilir olduktan sonra ikinci tarama yapılmış ve çıktı:

```text
data/raw/real/debian-online-recovery-scan.txt
```

dosyasında saklanmıştır.

Sonuç:

- Debian `FOUND` olarak raporlandı.
- IP ve MAC bilgileri envanterle eşleşti.
- Hedef başarı oranı `%100` oldu.

Bu sonuçlar yalnızca kurulan Host-only laboratuvarı ve Debian 13 hedefi
için geçerlidir.

## 8. CSV ve JSON raporlarını inceleme

Gerçek raporlar:

```text
reports/real/
```

Örnek raporlar:

```text
reports/sample/
```

CSV ve JSON raporları UTF-8 BOM ile yazılır. Windows PowerShell’de örnek
okuma:

```powershell
Get-Content -Raw -Encoding UTF8 reports\real\debian-offline\comparison.json
```

JSON raporlarında `REAL`/`SAMPLE`, deney adı, ağ, arayüz ve karşılaştırma
özeti bulunur. CSV raporlarında cihaz durumları ve metadata alanları yer
alır.

## 9. Testler

```powershell
python -m pytest -q
```

Son doğrulamada test paketi başarılı olmuştur. Testler örnek veriler,
geçici test dosyaları ve mevcut veri modelleriyle çalışır; yeni gerçek ağ
taraması başlatmaz.

## 10. Güvenlik ve kapsam

Bu proje gerçek veya kurumsal ağları taramak için değildir. Bridged ağ,
NAT, VMnet8 ve fiziksel Wi-Fi üzerinde tarama yapılmaz. Yeni cihaz ekleme,
MAC değiştirme, sanal makine kapatma/açma veya VMware ayarı değiştirme
işlemleri ayrıca kullanıcı onayı gerektirir.
