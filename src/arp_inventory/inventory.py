"""CSV cihaz envanteri okuma ve doğrulama işlevleri."""

from __future__ import annotations

import csv
import ipaddress
from dataclasses import dataclass
from pathlib import Path

from .parser import normalize_mac

CLASSIFICATIONS = {"EXPECTED_HOST", "INFRASTRUCTURE", "UNKNOWN", "MISSING"}


@dataclass(frozen=True)
class InventoryAsset:
    asset_name: str
    ip_address: str
    mac_address: str
    os: str = ""
    role: str = ""
    description: str = ""
    expected: bool = False
    classification: str = "UNKNOWN"


def _validate_ip(value: str) -> str:
    try:
        return str(ipaddress.ip_address(value.strip()))
    except ValueError as exc:
        raise ValueError(f"Geçersiz IP adresi: {value!r}") from exc


def _parse_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes", "evet"}:
        return True
    if normalized in {"false", "0", "no", "hayır", ""}:
        return False
    raise ValueError(f"Geçersiz expected değeri: {value!r}")


def read_inventory(path: str | Path) -> list[InventoryAsset]:
    """CSV envanterini okur; hatalı IP, MAC ve sınıfları reddeder."""
    records: list[InventoryAsset] = []
    seen_ips: set[str] = set()
    seen_macs: set[str] = set()
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"asset_name", "ip_address", "mac_address"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Eksik CSV sütunları: {', '.join(sorted(missing))}")

        for row_number, row in enumerate(reader, start=2):
            try:
                asset_name = (row.get("asset_name") or "").strip()
                if not asset_name:
                    raise ValueError("Boş asset_name")
                classification = (row.get("classification") or "UNKNOWN").strip().upper()
                if classification not in CLASSIFICATIONS:
                    raise ValueError(f"Geçersiz classification: {classification!r}")
                ip_address = _validate_ip(row["ip_address"])
                mac_address = normalize_mac(row["mac_address"])
                if ip_address in seen_ips:
                    raise ValueError(f"Tekrarlı IP adresi: {ip_address}")
                if mac_address in seen_macs:
                    raise ValueError(f"Tekrarlı MAC adresi: {mac_address}")
                records.append(
                    InventoryAsset(
                        asset_name=asset_name,
                        ip_address=ip_address,
                        mac_address=mac_address,
                        os=(row.get("os") or "").strip(),
                        role=(row.get("role") or "").strip(),
                        description=(row.get("description") or "").strip(),
                        expected=_parse_bool(row.get("expected", "")),
                        classification=classification,
                    )
                )
                seen_ips.add(ip_address)
                seen_macs.add(mac_address)
            except (KeyError, ValueError) as exc:
                raise ValueError(f"Envanter {row_number}. satır hatası: {exc}") from exc
    return records
