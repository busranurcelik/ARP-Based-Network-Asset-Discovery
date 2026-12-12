from arp_inventory.compare import compare_assets
from arp_inventory.inventory import InventoryAsset
from arp_inventory.parser import DiscoveredAsset


def inventory(name, ip, mac, expected=True, classification="EXPECTED_HOST"):
    return InventoryAsset(
        asset_name=name,
        ip_address=ip,
        mac_address=mac,
        expected=expected,
        classification=classification,
    )


def test_full_match():
    result = compare_assets(
        [DiscoveredAsset("192.168.10.129", "00:0c:29:15:a7:63")],
        [inventory("Debian", "192.168.10.129", "00:0c:29:15:a7:63")],
    )
    assert result.found_expected_count == 1
    assert result.success_rate == 100.0
    assert result.records[0].status == "FOUND"


def test_missing_device():
    result = compare_assets(
        [],
        [inventory("Debian", "192.168.10.129", "00:0c:29:15:a7:63")],
    )
    assert result.records[0].status == "MISSING"
    assert result.success_rate == 0.0


def test_unexpected_device():
    result = compare_assets(
        [DiscoveredAsset("192.168.10.200", "00:11:22:33:44:55")],
        [],
    )
    assert result.records[0].status == "UNEXPECTED"
    assert result.records[0].classification == "UNKNOWN"


def test_ip_mac_mismatch():
    result = compare_assets(
        [DiscoveredAsset("192.168.10.129", "00:11:22:33:44:55")],
        [inventory("Debian", "192.168.10.129", "00:0c:29:15:a7:63")],
    )
    assert result.records[0].status == "MISMATCH"


def test_infrastructure_is_not_counted_as_expected_target():
    result = compare_assets(
        [DiscoveredAsset("192.168.10.1", "00:50:56:c0:00:01")],
        [
            inventory(
                "VMnet1",
                "192.168.10.1",
                "00:50:56:c0:00:01",
                expected=False,
                classification="INFRASTRUCTURE",
            )
        ],
    )
    assert result.records[0].status == "FOUND"
    assert result.expected_count == 0
    assert result.success_rate == 0.0


def test_duplicate_ip_is_explicitly_reported():
    result = compare_assets(
        [
            DiscoveredAsset("192.168.10.10", "00:11:22:33:44:55"),
            DiscoveredAsset("192.168.10.10", "00:11:22:33:44:66"),
        ],
        [],
    )
    assert result.duplicate_ip_count == 1
    assert [record.status for record in result.records] == [
        "DUPLICATE_IP",
        "DUPLICATE_IP",
    ]


def test_duplicate_mac_is_explicitly_reported():
    result = compare_assets(
        [
            DiscoveredAsset("192.168.10.10", "00:11:22:33:44:55"),
            DiscoveredAsset("192.168.10.11", "00:11:22:33:44:55"),
        ],
        [],
    )
    assert result.duplicate_mac_count == 1
    assert [record.status for record in result.records] == [
        "DUPLICATE_MAC",
        "DUPLICATE_MAC",
    ]
