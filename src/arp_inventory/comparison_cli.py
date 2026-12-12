"""İki gerçek Netdiscover çıktısını karşılaştıran CLI."""

from __future__ import annotations

import argparse
from pathlib import Path

from .cli import _validate_network_and_interface
from .inventory import read_inventory
from .parser import parse_file
from .report import write_scan_comparison_reports
from .scan_compare import compare_scans


def _run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="İki Netdiscover taramasını karşılaştır")
    parser.add_argument("--first", required=True, type=Path)
    parser.add_argument("--second", required=True, type=Path)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--data-type", required=True, choices=("REAL", "SAMPLE"))
    parser.add_argument("--network", required=True)
    parser.add_argument("--interface", required=True)
    args = parser.parse_args(argv)
    _validate_network_and_interface(args.network, args.interface)

    paths = [str(path).replace("\\", "/").lower() for path in (args.first, args.second)]
    inventory = str(args.inventory).replace("\\", "/").lower()
    output = str(args.output_dir).replace("\\", "/").lower()
    segment = "/real/" if args.data_type == "REAL" else "/sample/"
    expected_inventory = (
        "data/inventory/real_inventory.csv"
        if args.data_type == "REAL"
        else "data/inventory/sample_inventory.csv"
    )
    if any(segment not in path for path in [*paths, output]):
        raise SystemExit(f"{args.data_type} verisi real/sample klasör ayrımını ihlal ediyor")
    if not inventory.endswith(expected_inventory):
        raise SystemExit(
            f"{args.data_type} veri türü için envanter dosyası "
            f"data/inventory/{args.data_type.lower()}_inventory.csv olmalıdır"
        )

    first = parse_file(args.first)
    second = parse_file(args.second)
    inventory_records = read_inventory(args.inventory)
    result = compare_scans(first.assets, second.assets, inventory_records)
    metadata = {
        "data_type": args.data_type,
        "network": args.network,
        "first_source": str(args.first),
        "second_source": str(args.second),
    }
    metadata["interface"] = args.interface
    write_scan_comparison_reports(
        args.output_dir / "scan-comparison.csv",
        args.output_dir / "scan-comparison.json",
        result,
        metadata,
    )
    print(f"İlk tarama cihaz sayısı: {result.first_count}")
    print(f"İkinci tarama cihaz sayısı: {result.second_count}")
    print(f"Ortak cihaz sayısı: {result.common_count}")
    print(f"Cihaz kümesi tutarlılığı: %{result.consistency_rate:.2f}")
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _run(argv)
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
