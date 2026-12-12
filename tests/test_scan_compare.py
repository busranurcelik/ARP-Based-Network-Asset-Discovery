from arp_inventory.parser import DiscoveredAsset
from arp_inventory.scan_compare import compare_scans
from arp_inventory.inventory import InventoryAsset
from arp_inventory.comparison_cli import main
import pytest


def test_identical_scans_are_fully_consistent():
    assets = [
        DiscoveredAsset("192.168.10.1", "00:50:56:c0:00:01"),
        DiscoveredAsset("192.168.10.129", "00:0c:29:15:a7:63"),
    ]
    inventory = [
        InventoryAsset(
            "Debian 13",
            "192.168.10.129",
            "00:0c:29:15:a7:63",
            expected=True,
            classification="EXPECTED_HOST",
        )
    ]
    result = compare_scans(assets, assets, inventory)
    assert result.common_count == 2
    assert [asset.ip_address for asset in result.common] == [
        "192.168.10.1",
        "192.168.10.129",
    ]
    assert result.only_first == []
    assert result.only_second == []
    assert result.ip_match_count == 2
    assert result.mac_match_count == 2
    assert result.consistency_rate == 100.0
    assert result.first_success_rate == 100.0
    assert result.second_success_rate == 100.0


@pytest.mark.parametrize(
    ("data_type", "inventory_path", "scan_path"),
    [
        ("REAL", "data/inventory/sample_inventory.csv", "data/raw/real/netdiscover-first-scan.txt"),
        ("SAMPLE", "data/inventory/real_inventory.csv", "data/raw/sample/debian-missing.txt"),
    ],
)
def test_comparison_cli_rejects_mismatched_inventory(
    tmp_path, data_type, inventory_path, scan_path
):
    with pytest.raises(SystemExit, match="envanter"):
        main(
            [
                "--first", scan_path,
                "--second", scan_path,
                "--inventory", inventory_path,
                "--output-dir", str(tmp_path / data_type.lower() / "reports"),
                "--data-type", data_type,
                "--network", "192.168.10.0/24",
                "--interface", "eth0",
            ]
        )


@pytest.mark.parametrize(
    ("data_type", "inventory_path", "scan_path"),
    [
        ("REAL", "data/inventory/real_inventory.csv", "data/raw/real/netdiscover-first-scan.txt"),
        ("SAMPLE", "data/inventory/sample_inventory.csv", "data/raw/sample/debian-missing.txt"),
    ],
)
def test_comparison_cli_accepts_matching_inventory(
    tmp_path, data_type, inventory_path, scan_path
):
    assert (
        main(
            [
                "--first", scan_path,
                "--second", scan_path,
                "--inventory", inventory_path,
                "--output-dir", str(tmp_path / data_type.lower() / "reports"),
                "--data-type", data_type,
                "--network", "192.168.10.0/24",
                "--interface", "eth0",
            ]
        )
        == 0
    )
