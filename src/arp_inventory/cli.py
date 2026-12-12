"""ARP envanter uygulamasının komut satırı arayüzü."""

from __future__ import annotations

import argparse
import ipaddress
import re
from pathlib import Path

from .compare import compare_assets
from .inventory import read_inventory
from .parser import parse_file
from .report import write_reports

INTERFACE_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_.:-]*$")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Netdiscover envanter karşılaştırması")
    parser.add_argument("--scan", required=True, type=Path)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--data-type", required=True, choices=("REAL", "SAMPLE"))
    parser.add_argument("--experiment", default="")
    parser.add_argument("--network", required=True)
    parser.add_argument("--interface", required=True)
    return parser


def _validate_network_and_interface(network: str, interface: str) -> None:
    try:
        parsed_network = ipaddress.ip_network(network, strict=True)
    except ValueError as exc:
        raise ValueError(
            "--network geçerli bir IPv4 CIDR olmalıdır; örnek: 192.168.10.0/24"
        ) from exc
    if parsed_network.version != 4:
        raise ValueError("--network yalnızca IPv4 CIDR olabilir")
    if not interface or interface != interface.strip():
        raise ValueError("--interface boş olamaz ve başında/sonunda boşluk içeremez")
    if not INTERFACE_PATTERN.fullmatch(interface):
        raise ValueError("--interface geçersiz biçimde; örnek: eth0 veya ens33")


def _run(args: argparse.Namespace) -> int:
    _validate_network_and_interface(args.network, args.interface)
    scan_text = str(args.scan).replace("\\", "/").lower()
    inventory_text = str(args.inventory).replace("\\", "/").lower()
    output_text = str(args.output_dir).replace("\\", "/").lower()
    expected_segment = "/real/" if args.data_type == "REAL" else "/sample/"
    inventory_name = args.inventory.name.lower()
    inventory_is_separated = (
        expected_segment in inventory_text
        or inventory_name.startswith(args.data_type.lower())
    )
    if (
        expected_segment not in scan_text
        or not inventory_is_separated
        or expected_segment not in output_text
    ):
        raise SystemExit(f"{args.data_type} verisi real/sample klasör ayrımını ihlal ediyor")

    parsed = parse_file(args.scan)
    inventory = read_inventory(args.inventory)
    result = compare_assets(parsed.assets, inventory)
    metadata = {
        "data_type": args.data_type,
        "experiment": args.experiment,
        "network": args.network,
        "interface": args.interface,
        "source": str(args.scan),
        "parser_warnings": str(len(parsed.warnings)),
    }
    write_reports(
        args.output_dir / "comparison.csv",
        args.output_dir / "comparison.json",
        result,
        metadata,
    )
    print(f"Veri türü: {args.data_type}")
    print(f"Ayrıştırılan cihaz: {len(parsed.assets)}")
    print(f"Beklenen hedef başarı oranı: %{result.success_rate:.2f}")
    if parsed.warnings:
        print(f"Uyarı sayısı: {len(parsed.warnings)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
        return _run(args)
    except SystemExit:
        raise
    except FileNotFoundError as exc:
        raise SystemExit(f"HATA: Dosya bulunamadı: {exc.filename}") from None
    except PermissionError as exc:
        raise SystemExit(f"HATA: Dosyaya erişim veya yazma izni yok: {exc.filename}") from None
    except UnicodeError:
        raise SystemExit("HATA: Dosya UTF-8 olarak okunamıyor.") from None
    except FileExistsError as exc:
        raise SystemExit(f"HATA: Rapor dosyası zaten mevcut: {exc}") from None
    except (OSError, ValueError) as exc:
        raise SystemExit(f"HATA: {exc}") from None


if __name__ == "__main__":
    raise SystemExit(main())
