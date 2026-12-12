import json

import pytest

from arp_inventory.cli import main
from arp_inventory.inventory import read_inventory
from arp_inventory import report as report_module
from arp_inventory.report import write_csv, write_json, write_reports


def test_real_inventory_is_read_and_mac_normalized():
    records = read_inventory("data/inventory/real_inventory.csv")
    assert len(records) == 4
    assert records[1].mac_address == "00:0c:29:15:a7:63"
    assert records[1].expected is True
    assert records[2].classification == "INFRASTRUCTURE"


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("ip_address", "not-an-ip", "Geçersiz IP"),
        ("mac_address", "not-a-mac", "Geçersiz MAC"),
        ("asset_name", "", "Boş asset_name"),
        ("classification", "INVALID", "Geçersiz classification"),
        ("expected", "maybe", "Geçersiz expected"),
    ],
)
def test_invalid_inventory_values_are_rejected(tmp_path, column, value, message):
    fields = {
        "asset_name": "Test",
        "ip_address": "192.168.10.10",
        "mac_address": "00:11:22:33:44:55",
        "expected": "false",
        "classification": "UNKNOWN",
    }
    fields[column] = value
    path = tmp_path / "invalid.csv"
    path.write_text(
        "asset_name,ip_address,mac_address,expected,classification\n"
        f"{fields['asset_name']},{fields['ip_address']},{fields['mac_address']},"
        f"{fields['expected']},{fields['classification']}\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match=message):
        read_inventory(path)


@pytest.mark.parametrize(
    ("duplicate_column", "first_value", "second_value", "message"),
    [
        ("ip_address", "192.168.10.10", "192.168.10.10", "Tekrarlı IP"),
        ("mac_address", "00:11:22:33:44:55", "00:11:22:33:44:55", "Tekrarlı MAC"),
    ],
)
def test_duplicate_inventory_values_are_rejected(
    tmp_path, duplicate_column, first_value, second_value, message
):
    first = {
        "asset_name": "First",
        "ip_address": "192.168.10.10",
        "mac_address": "00:11:22:33:44:55",
    }
    second = {
        "asset_name": "Second",
        "ip_address": "192.168.10.11",
        "mac_address": "00:11:22:33:44:66",
    }
    first[duplicate_column] = first_value
    second[duplicate_column] = second_value
    path = tmp_path / "duplicate.csv"
    path.write_text(
        "asset_name,ip_address,mac_address,expected,classification\n"
        f"{first['asset_name']},{first['ip_address']},{first['mac_address']},false,UNKNOWN\n"
        f"{second['asset_name']},{second['ip_address']},{second['mac_address']},false,UNKNOWN\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match=message):
        read_inventory(path)


def test_real_and_sample_data_separation(tmp_path):
    scan = tmp_path / "sample" / "sample.txt"
    inventory = tmp_path / "sample" / "inventory.csv"
    output = tmp_path / "sample" / "reports"
    scan.parent.mkdir()
    scan.write_text(
        "192.168.1.2 00:0c:29:15:a7:63 1 60 Sample Vendor\n",
        encoding="utf-8",
    )
    inventory.write_text(
        "asset_name,ip_address,mac_address,expected,classification\n"
        "Sample,192.168.1.2,00:0c:29:15:a7:63,true,EXPECTED_HOST\n",
        encoding="utf-8",
    )
    # CLI path policy requires the explicit sample directory segment.
    assert main(
        [
            "--scan", str(scan),
            "--inventory", str(inventory),
            "--output-dir", str(output),
            "--data-type", "SAMPLE",
            "--network", "192.168.10.0/24",
            "--interface", "eth0",
        ]
    ) == 0
    payload = json.loads((output / "comparison.json").read_text(encoding="utf-8-sig"))
    assert payload["metadata"]["data_type"] == "SAMPLE"


def test_report_preserves_data_type_metadata(tmp_path):
    from arp_inventory.compare import ComparisonResult

    result = ComparisonResult([], 1, 0, 0.0)
    destination = tmp_path / "report.json"
    write_json(destination, result, {"data_type": "REAL"})
    payload = json.loads(destination.read_text(encoding="utf-8-sig"))
    assert payload["metadata"]["data_type"] == "REAL"


def test_csv_and_json_reports_use_utf8_bom_and_preserve_turkish(tmp_path):
    from arp_inventory.compare import ComparisonRecord, ComparisonResult

    record = ComparisonRecord(
        status="FOUND",
        ip_address="192.168.10.129",
        mac_address="00:0c:29:15:a7:63",
        description="Keşfedilmesi beklenen hedef makine",
    )
    result = ComparisonResult([record], 1, 1, 100.0)
    csv_path = tmp_path / "report.csv"
    json_path = tmp_path / "report.json"
    metadata = {"data_type": "REAL", "description": "adaptörü"}

    write_csv(csv_path, result, metadata)
    write_json(json_path, result, metadata)

    assert csv_path.read_bytes().startswith(b"\xef\xbb\xbf")
    assert json_path.read_bytes().startswith(b"\xef\xbb\xbf")
    assert "Keşfedilmesi" in csv_path.read_text(encoding="utf-8-sig")
    json_text = json_path.read_text(encoding="utf-8-sig")
    assert "Keşfedilmesi" in json_text
    assert "adaptörü" in json_text
    assert "\\u" not in json_text


def _comparison_result():
    from arp_inventory.compare import ComparisonRecord, ComparisonResult

    return ComparisonResult(
        [
            ComparisonRecord(
                status="FOUND",
                ip_address="192.168.10.129",
                mac_address="00:0c:29:15:a7:63",
            )
        ],
        1,
        1,
        100.0,
    )


def test_existing_csv_and_json_are_not_overwritten(tmp_path):
    result = _comparison_result()
    csv_path = tmp_path / "existing.csv"
    json_path = tmp_path / "existing.json"
    csv_path.write_text("original-csv", encoding="utf-8")
    json_path.write_text("original-json", encoding="utf-8")

    with pytest.raises(FileExistsError):
        write_csv(csv_path, result, {"data_type": "REAL"})
    with pytest.raises(FileExistsError):
        write_json(json_path, result, {"data_type": "REAL"})

    assert csv_path.read_text(encoding="utf-8") == "original-csv"
    assert json_path.read_text(encoding="utf-8") == "original-json"


def test_report_pair_leaves_no_partial_output_on_json_failure(tmp_path, monkeypatch):
    result = _comparison_result()
    csv_path = tmp_path / "pair.csv"
    json_path = tmp_path / "pair.json"
    original_write_temp = report_module._write_temp

    def fail_for_json(path, content, newline=""):
        if path.suffix == ".json":
            raise OSError("simulated JSON write failure")
        return original_write_temp(path, content, newline)

    monkeypatch.setattr(report_module, "_write_temp", fail_for_json)
    with pytest.raises(OSError, match="simulated JSON"):
        write_reports(csv_path, json_path, result, {"data_type": "REAL"})

    assert not csv_path.exists()
    assert not json_path.exists()
    assert list(tmp_path.glob("*.tmp")) == []


def test_cli_rejects_mixed_real_sample_paths(tmp_path):
    with pytest.raises(SystemExit):
        main(
            [
                "--scan", "data/raw/real/netdiscover-first-scan.txt",
                "--inventory", "data/inventory/real_inventory.csv",
                "--output-dir", str(tmp_path / "sample"),
                "--data-type", "SAMPLE",
                "--network", "192.168.10.0/24",
                "--interface", "eth0",
            ]
        )


def _cli_args(tmp_path, **overrides):
    args = {
        "--scan": "data/raw/real/netdiscover-first-scan.txt",
        "--inventory": "data/inventory/real_inventory.csv",
        "--output-dir": str(tmp_path / "real" / "cli-reports"),
        "--data-type": "REAL",
        "--network": "192.168.10.0/24",
        "--interface": "eth0",
    }
    args.update(overrides)
    return [item for pair in args.items() for item in pair]


def test_cli_reports_missing_scan_file(tmp_path):
    with pytest.raises(SystemExit) as error:
        main(_cli_args(tmp_path, **{"--scan": "data/raw/real/missing.txt"}))
    assert error.value.code != 0
    assert "Dosya bulunamadı" in str(error.value)


def test_cli_reports_missing_inventory_file(tmp_path):
    with pytest.raises(SystemExit) as error:
        main(_cli_args(tmp_path, **{"--inventory": "data/inventory/real_missing.csv"}))
    assert error.value.code != 0
    assert "Dosya bulunamadı" in str(error.value)


@pytest.mark.parametrize(
    ("network", "interface", "message"),
    [
        ("not-a-cidr", "eth0", "--network"),
        ("192.168.10.0/24", "", "--interface"),
        ("192.168.10.0/24", "eth 0", "--interface"),
        ("192.168.10.0/24", " eth0", "--interface"),
    ],
)
def test_cli_rejects_invalid_network_or_interface(
    tmp_path, network, interface, message
):
    with pytest.raises(SystemExit) as error:
        main(
            _cli_args(
                tmp_path,
                **{"--network": network, "--interface": interface},
            )
        )
    assert error.value.code != 0
    assert message in str(error.value)
