"""Keşif sonuçlarını cihaz envanteriyle karşılaştırma."""

from __future__ import annotations

from dataclasses import dataclass
from collections import defaultdict

from .inventory import InventoryAsset
from .parser import DiscoveredAsset


@dataclass(frozen=True)
class ComparisonRecord:
    status: str
    ip_address: str
    mac_address: str
    asset_name: str = ""
    classification: str = ""
    description: str = ""
    vendor: str = ""
    details: str = ""


@dataclass(frozen=True)
class ComparisonResult:
    records: list[ComparisonRecord]
    expected_count: int
    found_expected_count: int
    success_rate: float
    duplicate_ip_count: int = 0
    duplicate_mac_count: int = 0


def compare_assets(
    discovered: list[DiscoveredAsset], inventory: list[InventoryAsset]
) -> ComparisonResult:
    records: list[ComparisonRecord] = []
    matched_discovered: set[int] = set()
    found_expected = 0
    expected_count = sum(asset.expected for asset in inventory)
    ip_indices: dict[str, list[int]] = defaultdict(list)
    mac_indices: dict[str, list[int]] = defaultdict(list)
    for index, asset in enumerate(discovered):
        ip_indices[asset.ip_address].append(index)
        mac_indices[asset.mac_address].append(index)

    duplicate_ip_values = {
        ip_address for ip_address, indices in ip_indices.items() if len(indices) > 1
    }
    duplicate_mac_values = {
        mac_address
        for mac_address, indices in mac_indices.items()
        if len({discovered[index].ip_address for index in indices}) > 1
    }
    duplicate_indices: set[int] = set()
    for ip_address in sorted(duplicate_ip_values):
        for index in ip_indices[ip_address]:
            duplicate_indices.add(index)
            asset = discovered[index]
            records.append(
                ComparisonRecord(
                    status="DUPLICATE_IP",
                    ip_address=asset.ip_address,
                    mac_address=asset.mac_address,
                    classification="UNKNOWN",
                    vendor=asset.vendor,
                    details=f"IP birden fazla kez görüldü: {ip_address}",
                )
            )
    for mac_address in sorted(duplicate_mac_values):
        for index in mac_indices[mac_address]:
            duplicate_indices.add(index)
            asset = discovered[index]
            records.append(
                ComparisonRecord(
                    status="DUPLICATE_MAC",
                    ip_address=asset.ip_address,
                    mac_address=asset.mac_address,
                    classification="UNKNOWN",
                    vendor=asset.vendor,
                    details=f"MAC birden fazla IP ile görüldü: {mac_address}",
                )
            )
    matched_discovered.update(duplicate_indices)

    for expected_asset in inventory:
        exact_index = next(
            (
                index
                for index, item in enumerate(discovered)
                if index not in matched_discovered
                and item.ip_address == expected_asset.ip_address
                and item.mac_address == expected_asset.mac_address
            ),
            None,
        )
        if exact_index is not None:
            item = discovered[exact_index]
            matched_discovered.add(exact_index)
            records.append(
                ComparisonRecord(
                    status="FOUND",
                    ip_address=item.ip_address,
                    mac_address=item.mac_address,
                    asset_name=expected_asset.asset_name,
                    classification=expected_asset.classification,
                    description=expected_asset.description,
                    vendor=item.vendor,
                )
            )
            if expected_asset.expected:
                found_expected += 1
            continue

        ip_match = next(
            (
                (index, item)
                for index, item in enumerate(discovered)
                if index not in matched_discovered
                and item.ip_address == expected_asset.ip_address
            ),
            None,
        )
        mac_match = next(
            (
                (index, item)
                for index, item in enumerate(discovered)
                if index not in matched_discovered
                and item.mac_address == expected_asset.mac_address
            ),
            None,
        )
        partial_match = ip_match or mac_match
        if partial_match:
            index, item = partial_match
            matched_discovered.add(index)
            records.append(
                ComparisonRecord(
                    status="MISMATCH",
                    ip_address=item.ip_address,
                    mac_address=item.mac_address,
                    asset_name=expected_asset.asset_name,
                    classification=expected_asset.classification,
                    description=expected_asset.description,
                    vendor=item.vendor,
                    details="IP eşleşiyor ancak MAC farklı"
                    if ip_match
                    else "MAC eşleşiyor ancak IP farklı",
                )
            )
        elif expected_asset.expected:
            records.append(
                ComparisonRecord(
                    status="MISSING",
                    ip_address=expected_asset.ip_address,
                    mac_address=expected_asset.mac_address,
                    asset_name=expected_asset.asset_name,
                    classification="MISSING",
                    description=expected_asset.description,
                    details="Beklenen cihaz keşfedilmedi",
                )
            )

    for index, item in enumerate(discovered):
        if index not in matched_discovered:
            records.append(
                ComparisonRecord(
                    status="UNEXPECTED",
                    ip_address=item.ip_address,
                    mac_address=item.mac_address,
                    classification="UNKNOWN",
                    vendor=item.vendor,
                    details="Envanterde eşleşen kayıt yok",
                )
            )

    success_rate = (found_expected / expected_count * 100) if expected_count else 0.0
    return ComparisonResult(
        records,
        expected_count,
        found_expected,
        success_rate,
        len(duplicate_ip_values),
        len(duplicate_mac_values),
    )
