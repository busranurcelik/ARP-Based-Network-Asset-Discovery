"""Netdiscover metin çıktısını ayrıştırma işlevleri."""

from __future__ import annotations

import ipaddress
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

MAC_PATTERN = re.compile(r"(?i)\b([0-9a-f]{2}(?::[0-9a-f]{2}){5}|[0-9a-f]{2}(?:-[0-9a-f]{2}){5})\b")


@dataclass(frozen=True)
class DiscoveredAsset:
    ip_address: str
    mac_address: str
    vendor: str = ""


@dataclass(frozen=True)
class ParseResult:
    assets: list[DiscoveredAsset]
    warnings: list[str]
    duplicate_ips: list[str] = field(default_factory=list)
    duplicate_macs: list[str] = field(default_factory=list)


def normalize_mac(mac_address: str) -> str:
    """MAC adresini küçük harfli, iki nokta ayrımlı biçime dönüştürür."""
    compact = re.sub(r"[^0-9a-fA-F]", "", mac_address)
    if len(compact) != 12 or not re.fullmatch(r"[0-9a-fA-F]{12}", compact):
        raise ValueError(f"Geçersiz MAC adresi: {mac_address!r}")
    return ":".join(compact[index : index + 2] for index in range(0, 12, 2)).lower()


def _valid_ip(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
    except ValueError:
        return False
    return True


def parse_text(text: str) -> ParseResult:
    """Netdiscover çıktısındaki geçerli cihaz satırlarını güvenle ayrıştırır."""
    assets: list[DiscoveredAsset] = []
    warnings: list[str] = []

    for line_number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("-") or stripped.startswith("_"):
            continue

        fields = stripped.split()
        if len(fields) < 2 or not _valid_ip(fields[0]):
            continue

        mac_match = MAC_PATTERN.search(fields[1])
        if not mac_match:
            warnings.append(f"{line_number}. satır: MAC adresi ayrıştırılamadı")
            continue

        try:
            mac_address = normalize_mac(mac_match.group(1))
        except ValueError:
            warnings.append(f"{line_number}. satır: geçersiz MAC adresi")
            continue

        vendor = " ".join(fields[4:]) if len(fields) > 4 else ""
        assets.append(
            DiscoveredAsset(
                ip_address=fields[0],
                mac_address=mac_address,
                vendor=vendor,
            )
        )

    ip_counts = Counter(asset.ip_address for asset in assets)
    mac_to_ips: dict[str, set[str]] = defaultdict(set)
    for asset in assets:
        mac_to_ips[asset.mac_address].add(asset.ip_address)

    duplicate_ips = sorted(
        ip_address for ip_address, count in ip_counts.items() if count > 1
    )
    duplicate_macs = sorted(
        mac_address for mac_address, ip_addresses in mac_to_ips.items()
        if len(ip_addresses) > 1
    )
    warnings.extend(f"Tekrarlı IP: {ip_address}" for ip_address in duplicate_ips)
    warnings.extend(f"Tekrarlı MAC: {mac_address}" for mac_address in duplicate_macs)

    return ParseResult(
        assets=assets,
        warnings=warnings,
        duplicate_ips=duplicate_ips,
        duplicate_macs=duplicate_macs,
    )


def parse_file(path: str | Path) -> ParseResult:
    """UTF-8 Netdiscover çıktısını okur ve ayrıştırır."""
    source = Path(path)
    return parse_text(source.read_text(encoding="utf-8"))
