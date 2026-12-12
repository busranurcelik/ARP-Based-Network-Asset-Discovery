# ARP-Based Network Asset Discovery

ARP-based network asset discovery and inventory comparison using Netdiscover and Python.

## Proje hakkında

This project parses Netdiscover ARP scan output and compares discovered IP/MAC
records with a known CSV inventory. It classifies records as `FOUND`, `MISSING`,
`UNEXPECTED`, `MISMATCH`, `DUPLICATE_IP`, or `DUPLICATE_MAC`, then writes CSV and
JSON reports.

The implementation was tested only in an isolated VMware Host-only network:
`192.168.10.0/24`. It is not a general-purpose scanner and does not claim
complete discovery on public, routed, bridged, NAT, or physical networks.

## Projenin amacı

- Parse ARP-based discovery output.
- Validate and normalize IP/MAC inventory data.
- Separate expected target devices from VMware infrastructure devices.
- Compare one scan or two scans reproducibly.
- Produce structured, non-overwriting CSV/JSON reports.

## Özellikler

- Netdiscover text parsing and validation.
- Full and partial IP/MAC matching.
- Missing, unexpected, mismatch, and duplicate detection.
- `REAL`/`SAMPLE` data-type separation.
- Single-scan and two-scan comparison CLIs.
- Atomic report writing and protection against accidental overwrites.

## Kullanılan teknolojiler

- Python 3.12
- Python standard library at runtime
- Pytest 8.x for development tests
- Kali Linux and Netdiscover for the laboratory scans
- VMware Workstation Host-only networking

## Proje mimarisi

The pipeline is:

`Netdiscover text -> parser -> inventory validation -> comparison -> CSV/JSON report`

- `parser.py`: parses scan lines and normalizes MAC addresses.
- `inventory.py`: validates CSV inventory records.
- `compare.py`: compares one scan with the inventory.
- `scan_compare.py`: compares two scans.
- `report.py`: writes CSV/JSON reports safely.
- `cli.py`: single-scan command-line interface.
- `comparison_cli.py`: two-scan comparison interface.

## Klasör yapısı

```text
src/arp_inventory/       Application package and CLIs
data/raw/real/           Real laboratory Netdiscover records
data/raw/sample/         Sample input records
data/inventory/          Real and sample CSV inventories
reports/real/            Real laboratory comparison outputs
reports/sample/          Sample comparison outputs
tests/                   Automated tests
docs/                    Experiment notes and anonymized final report
```

## Kurulum

PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
```

Runtime code uses no third-party package. `pytest` is the development/test
dependency declared in `requirements.txt`.

## Kullanım örnekleri

Single-scan comparison:

```powershell
python -m arp_inventory.cli `
  --scan data\raw\real\netdiscover-first-scan.txt `
  --inventory data\inventory\real_inventory.csv `
  --output-dir reports\real\first-scan `
  --data-type REAL `
  --network 192.168.10.0/24 `
  --interface eth0
```

Two-scan comparison:

```powershell
python -m arp_inventory.comparison_cli `
  --first data\raw\real\netdiscover-first-scan.txt `
  --second data\raw\real\netdiscover-second.txt `
  --inventory data\inventory\real_inventory.csv `
  --output-dir reports\real\scan-comparison `
  --data-type REAL `
  --network 192.168.10.0/24 `
  --interface eth0
```

## Gerçek deney sonuçları

The real records describe an isolated VMware Host-only `192.168.10.0/24`
laboratory with Kali Linux as the scanner and Debian 13 as the expected target.
Two normal scans found three devices with consistent device sets. When Debian
was offline, the two VMware infrastructure devices were found and Debian was
classified as `MISSING` with a 0% target discovery rate. After Debian returned,
three devices were found and Debian was classified as `FOUND` with a 100%
target discovery rate.

Only records marked `expected=true` contribute to the target discovery rate.
VMware VMnet1 and DHCP infrastructure records do not count as target success.

## Otomatik test sonuçları

The final automated test run passed **37 tests**:

```text
37 passed
```

Run the suite with:

```powershell
python -m pytest -q
```

## Güvenlik sınırları ve teknik sınırlılıklar

- Use only the isolated VMware Host-only `192.168.10.0/24` network.
- The tested scanner interface is Kali Linux `eth0`.
- Do not use this project to scan bridged, NAT, VMnet8, Wi-Fi, or public networks.
- ARP discovery is limited to the local IPv4 segment.
- Offline or non-responsive devices may be reported as `MISSING`.
- OUI/vendor data does not prove a device's identity.
- The experiment contains two normal scans and one expected target; results are
  not statistically generalizable to all networks.
- IPv6 discovery and IPv6 inventory comparison are out of scope.
- The project is not an IDS, IPS, vulnerability scanner, or continuous monitor.

The public report copy in `docs/academic-project-report-final.docx` has
personal cover fields redacted. The university-submission source remains
outside the published copy.
