"""Karşılaştırma sonuçlarını CSV ve JSON olarak yazma."""

from __future__ import annotations

import csv
import io
import json
import os
import tempfile
from dataclasses import asdict
from pathlib import Path

from .compare import ComparisonResult
from .scan_compare import ScanComparison, comparison_payload

REPORT_FIELDS = [
    "status", "ip_address", "mac_address", "asset_name",
    "classification", "description", "vendor", "details",
]
CSV_METADATA_FIELDS = ["data_type", "experiment", "network", "interface"]
REPORT_ENCODING = "utf-8-sig"


def _csv_text(result: ComparisonResult, metadata: dict[str, str] | None = None) -> str:
    output = io.StringIO(newline="")
    metadata = metadata or {}
    fields = CSV_METADATA_FIELDS + REPORT_FIELDS
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for record in result.records:
        row = {field: metadata.get(field, "") for field in CSV_METADATA_FIELDS}
        row.update(asdict(record))
        writer.writerow(row)
    return output.getvalue()


def _json_text(result: ComparisonResult, metadata: dict[str, str]) -> str:
    return json.dumps(_payload(result, metadata), ensure_ascii=False, indent=2)


def _write_temp(path: Path, content: str, newline: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    handle = None
    try:
        handle = os.fdopen(descriptor, "w", encoding=REPORT_ENCODING, newline=newline)
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())
        handle.close()
    except Exception:
        if handle is None:
            os.close(descriptor)
        else:
            handle.close()
        Path(temp_name).unlink(missing_ok=True)
        raise
    return Path(temp_name)


def _ensure_new(path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"Rapor dosyası zaten mevcut: {path}")


def _atomic_write(path: str | Path, content: str, newline: str = "") -> None:
    destination = Path(path)
    _ensure_new(destination)
    temporary = _write_temp(destination, content, newline)
    try:
        os.replace(temporary, destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def _atomic_write_pair(
    csv_path: str | Path,
    json_path: str | Path,
    csv_content: str,
    json_content: str,
) -> None:
    csv_destination = Path(csv_path)
    json_destination = Path(json_path)
    _ensure_new(csv_destination)
    _ensure_new(json_destination)
    temporary_paths: list[Path] = []
    committed_paths: list[Path] = []
    try:
        temporary_paths.append(_write_temp(csv_destination, csv_content))
        temporary_paths.append(_write_temp(json_destination, json_content))
        os.replace(temporary_paths[0], csv_destination)
        committed_paths.append(csv_destination)
        os.replace(temporary_paths[1], json_destination)
        committed_paths.append(json_destination)
    except Exception:
        for temporary in temporary_paths:
            temporary.unlink(missing_ok=True)
        for committed in committed_paths:
            committed.unlink(missing_ok=True)
        raise


def _payload(result: ComparisonResult, metadata: dict[str, str]) -> dict:
    return {
        "metadata": metadata,
        "summary": {
            "expected_count": result.expected_count,
            "found_expected_count": result.found_expected_count,
            "success_rate": result.success_rate,
            "duplicate_ip_count": result.duplicate_ip_count,
            "duplicate_mac_count": result.duplicate_mac_count,
        },
        "records": [asdict(record) for record in result.records],
    }


def write_csv(
    path: str | Path,
    result: ComparisonResult,
    metadata: dict[str, str] | None = None,
) -> None:
    _atomic_write(path, _csv_text(result, metadata))


def write_json(path: str | Path, result: ComparisonResult, metadata: dict[str, str]) -> None:
    _atomic_write(path, _json_text(result, metadata))


def write_reports(
    csv_path: str | Path,
    json_path: str | Path,
    result: ComparisonResult,
    metadata: dict[str, str],
) -> None:
    """CSV ve JSON raporlarını birlikte, üzerine yazmadan oluşturur."""
    _atomic_write_pair(
        csv_path,
        json_path,
        _csv_text(result, metadata),
        _json_text(result, metadata),
    )


def write_scan_comparison_csv(
    path: str | Path, result: ScanComparison, metadata: dict[str, str]
) -> None:
    """İki tarama özetini ve fark kümelerini tek CSV dosyasına yazar."""
    destination = Path(path)
    rows = [
        ("data_type", metadata.get("data_type", "")),
        ("first_scan", result.first_name),
        ("second_scan", result.second_name),
        ("first_device_count", str(result.first_count)),
        ("second_device_count", str(result.second_count)),
        ("common_device_count", str(result.common_count)),
        ("only_first_count", str(len(result.only_first))),
        ("only_second_count", str(len(result.only_second))),
        ("ip_match_count", str(result.ip_match_count)),
        ("mac_match_count", str(result.mac_match_count)),
        ("exact_ip_mac_match_count", str(result.exact_ip_mac_match_count)),
        ("first_success_rate", f"{result.first_success_rate:.2f}"),
        ("second_success_rate", f"{result.second_success_rate:.2f}"),
        ("device_set_consistency_rate", f"{result.consistency_rate:.2f}"),
    ]
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("metric", "value"))
    writer.writerows(rows)
    writer.writerow(())
    writer.writerow(("set", "ip_address", "mac_address", "vendor"))
    for asset in result.common:
        writer.writerow(("COMMON", asset.ip_address, asset.mac_address, asset.vendor))
    for asset in result.only_first:
        writer.writerow(("ONLY_FIRST", asset.ip_address, asset.mac_address, asset.vendor))
    for asset in result.only_second:
        writer.writerow(("ONLY_SECOND", asset.ip_address, asset.mac_address, asset.vendor))
    _atomic_write(destination, output.getvalue())


def write_scan_comparison_json(
    path: str | Path, result: ScanComparison, metadata: dict[str, str]
) -> None:
    _atomic_write(
        path,
        json.dumps(comparison_payload(result, metadata), ensure_ascii=False, indent=2),
    )


def write_scan_comparison_reports(
    csv_path: str | Path,
    json_path: str | Path,
    result: ScanComparison,
    metadata: dict[str, str],
) -> None:
    """İki tarama karşılaştırmasının CSV ve JSON raporlarını birlikte yazar."""
    output = io.StringIO(newline="")
    rows = [
        ("data_type", metadata.get("data_type", "")),
        ("first_scan", result.first_name),
        ("second_scan", result.second_name),
        ("first_device_count", str(result.first_count)),
        ("second_device_count", str(result.second_count)),
        ("common_device_count", str(result.common_count)),
        ("only_first_count", str(len(result.only_first))),
        ("only_second_count", str(len(result.only_second))),
        ("ip_match_count", str(result.ip_match_count)),
        ("mac_match_count", str(result.mac_match_count)),
        ("exact_ip_mac_match_count", str(result.exact_ip_mac_match_count)),
        ("first_success_rate", f"{result.first_success_rate:.2f}"),
        ("second_success_rate", f"{result.second_success_rate:.2f}"),
        ("device_set_consistency_rate", f"{result.consistency_rate:.2f}"),
    ]
    writer = csv.writer(output)
    writer.writerow(("metric", "value"))
    writer.writerows(rows)
    writer.writerow(())
    writer.writerow(("set", "ip_address", "mac_address", "vendor"))
    for label, assets in (
        ("COMMON", result.common),
        ("ONLY_FIRST", result.only_first),
        ("ONLY_SECOND", result.only_second),
    ):
        for asset in assets:
            writer.writerow((label, asset.ip_address, asset.mac_address, asset.vendor))
    _atomic_write_pair(
        csv_path,
        json_path,
        output.getvalue(),
        json.dumps(comparison_payload(result, metadata), ensure_ascii=False, indent=2),
    )
