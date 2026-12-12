from arp_inventory.parser import normalize_mac, parse_text


def test_netdiscover_output_is_parsed():
    result = parse_text(
        "192.168.10.129  00:0c:29:15:a7:63  1  60  VMware, Inc.\n"
    )
    assert len(result.assets) == 1
    assert result.assets[0].ip_address == "192.168.10.129"
    assert result.assets[0].mac_address == "00:0c:29:15:a7:63"
    assert result.assets[0].vendor == "VMware, Inc."


def test_mac_is_normalized():
    assert normalize_mac("00-0C-29-15-A7-63") == "00:0c:29:15:a7:63"
    assert normalize_mac("000c.2915.a763") == "00:0c:29:15:a7:63"


def test_malformed_line_is_skipped_with_warning():
    result = parse_text(
        "192.168.10.20 not-a-mac 1 60 Vendor\n"
        "this is not a device line\n"
    )
    assert result.assets == []
    assert len(result.warnings) == 1


def test_duplicate_ip_is_detected():
    result = parse_text(
        "192.168.10.10 00:11:22:33:44:55 1 60 Device A\n"
        "192.168.10.10 00:11:22:33:44:66 1 60 Device B\n"
    )
    assert result.duplicate_ips == ["192.168.10.10"]
    assert result.duplicate_macs == []


def test_duplicate_mac_across_ips_is_detected():
    result = parse_text(
        "192.168.10.10 00:11:22:33:44:55 1 60 Device A\n"
        "192.168.10.11 00:11:22:33:44:55 1 60 Device B\n"
    )
    assert result.duplicate_ips == []
    assert result.duplicate_macs == ["00:11:22:33:44:55"]
