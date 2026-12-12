"""İki Netdiscover taramasını karşılaştırma işlevleri."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .compare import compare_assets
from .inventory import InventoryAsset
from .parser import DiscoveredAsset


@dataclass(frozen=True)
class ScanComparison:
    first_name: str
    second_name: str
    first_count: int
    second_count: int
    common_count: int
    common: list[DiscoveredAsset]
    only_first: list[DiscoveredAsset]
    only_second: list[DiscoveredAsset]
    ip_match_count: int
    mac_match_count: int
    exact_ip_mac_match_count: int
    first_expected_count: int
    first_found_expected_count: int
    first_success_rate: float
    second_expected_count: int
    second_found_expected_count: int
    second_success_rate: float
    consistency_rate: float


def _by_ip(assets: list[DiscoveredAsset]) -> dict[str, DiscoveredAsset]:
    return {asset.ip_address: asset for asset in assets}


def _by_mac(assets: list[DiscoveredAsset]) -> dict[str, DiscoveredAsset]:
    return {asset.mac_address: asset for asset in assets}


def compare_scans(
    first: list[DiscoveredAsset],
    second: list[DiscoveredAsset],
    inventory: list[InventoryAsset],
    first_name: str = "first-scan",
    second_name: str = "second-scan",
) -> ScanComparison:
    first_by_ip = _by_ip(first)
    second_by_ip = _by_ip(second)
    first_by_mac = _by_mac(first)
    second_by_mac = _by_mac(second)

    first_keys = {(asset.ip_address, asset.mac_address) for asset in first}
    second_keys = {(asset.ip_address, asset.mac_address) for asset in second}
    common_keys = first_keys & second_keys
    common = [
        asset for asset in first if (asset.ip_address, asset.mac_address) in common_keys
    ]

    only_first = [
        asset for asset in first if (asset.ip_address, asset.mac_address) not in second_keys
    ]
    only_second = [
        asset for asset in second if (asset.ip_address, asset.mac_address) not in first_keys
    ]
    ip_matches = set(first_by_ip) & set(second_by_ip)
    mac_matches = set(first_by_mac) & set(second_by_mac)

    first_result = compare_assets(first, inventory)
    second_result = compare_assets(second, inventory)
    total_unique = len(first_keys | second_keys)
    consistency_rate = (len(common_keys) / total_unique * 100) if total_unique else 0.0

    return ScanComparison(
        first_name=first_name,
        second_name=second_name,
        first_count=len(first),
        second_count=len(second),
        common_count=len(common_keys),
        common=common,
        only_first=only_first,
        only_second=only_second,
        ip_match_count=len(ip_matches),
        mac_match_count=len(mac_matches),
        exact_ip_mac_match_count=len(common_keys),
        first_expected_count=first_result.expected_count,
        first_found_expected_count=first_result.found_expected_count,
        first_success_rate=first_result.success_rate,
        second_expected_count=second_result.expected_count,
        second_found_expected_count=second_result.found_expected_count,
        second_success_rate=second_result.success_rate,
        consistency_rate=consistency_rate,
    )


def comparison_payload(result: ScanComparison, metadata: dict[str, str]) -> dict:
    return {
        "metadata": metadata,
        "summary": {
            "first_scan": {
                "name": result.first_name,
                "device_count": result.first_count,
                "expected_count": result.first_expected_count,
                "found_expected_count": result.first_found_expected_count,
                "success_rate": result.first_success_rate,
            },
            "second_scan": {
                "name": result.second_name,
                "device_count": result.second_count,
                "expected_count": result.second_expected_count,
                "found_expected_count": result.second_found_expected_count,
                "success_rate": result.second_success_rate,
            },
            "common_device_count": result.common_count,
            "only_first_count": len(result.only_first),
            "only_second_count": len(result.only_second),
            "common_devices": [asdict(asset) for asset in result.common],
            "ip_match_count": result.ip_match_count,
            "mac_match_count": result.mac_match_count,
            "exact_ip_mac_match_count": result.exact_ip_mac_match_count,
            "device_set_consistency_rate": result.consistency_rate,
        },
        "only_first": [asdict(asset) for asset in result.only_first],
        "only_second": [asdict(asset) for asset in result.only_second],
    }
