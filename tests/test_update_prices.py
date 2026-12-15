import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "update_prices", Path(__file__).parent.parent / "scripts" / "update_prices.py"
)
update_prices = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update_prices)


def ebs_row(family, usage, volume, value, group=""):
    return {
        "Product Family": family,
        "usage": usage,
        "Volume API Name": volume,
        "Group": group,
        "PricePerUnit": str(value),
    }


def test_multi_az_and_new_variants_dont_overwrite_standard_ebs_prices(monkeypatch):
    # Both orders, since the CSV row order isn't fixed
    ec2 = [
        ebs_row("Storage", "EBS:VolumeUsage.gp3", "gp3", 0.08),
        ebs_row("Storage", "EBS:VolumeUsage.MULTI_AZ_1.gp3", "gp3", 0.16),
        ebs_row("Storage", "EBS:VolumeUsage.MULTI_AZ_1.io2", "io2", 0.25),
        ebs_row("Storage", "EBS:VolumeUsage.io2", "io2", 0.125),
        ebs_row("Storage", "EBS:VolumeUsage.piops", "io1", 0.125),
        ebs_row("Storage", "EBS:VolumeUsage", "standard", 0.05),
        ebs_row("Storage", "EBS:VolumeConsumedUsage.gp3a", "gp3a", 0.08),
        ebs_row("System Operation", "EBS:VolumeP-IOPS.gp3", "gp3", 0.005, "EBS IOPS"),
        ebs_row("System Operation", "EBS:VolumeP-IOPS.MULTI_AZ_1.gp3", "gp3", 0.01, "EBS IOPS"),
        ebs_row("System Operation", "EBS:VolumeP-IOPS.gp3a", "gp3a", 0.005, "EBS IOPS"),
        ebs_row("Provisioned Throughput", "EBS:VolumeP-Throughput.gp3", "gp3", 40.96),
        ebs_row("Provisioned Throughput", "EBS:VolumeP-Throughput.MULTI_AZ_1.gp3", "gp3", 81.92),
    ]
    for order in (ec2, ec2[::-1]):
        monkeypatch.setattr(
            update_prices, "rows", lambda url, order=order: iter(order if url == "ec2" else [])
        )
        p = update_prices.region_prices("us-east-1", {"AmazonEC2": "ec2", "AmazonRDS": "rds"})

        assert p["ebs_gb_month"] == {"gp3": 0.08, "io2": 0.125, "io1": 0.125, "standard": 0.05}
        assert p["ebs_iops_month"] == {"gp3": 0.005}
        assert p["gp3_throughput_mibps_month"] == 40.96 / 1024


def test_validate_rejects_gp3_not_cheaper_than_gp2():
    region = {
        "snapshot_gb_month": 0.05,
        "nat_gateway_hour": 0.045,
        "rds_backup_gb_month": 0.095,
        "logs_gb_month": 0.03,
        "ebs_gb_month": {"gp2": 0.1, "gp3": 0.08},
        "ec2_hour": {f"t{i}": 0.1 for i in range(100)},
        "rds_hour": {"PostgreSQL": {}},
    }
    assert update_prices.validate({"us-east-1": region}) == []

    region["ebs_gb_month"]["gp3"] = 0.16
    assert update_prices.validate({"us-east-1": region}) == [
        "us-east-1: EBS gp3 (0.16) not cheaper than gp2 (0.1)"
    ]


def complete_region():
    return {
        "snapshot_gb_month": 0.05,
        "nat_gateway_hour": 0.045,
        "rds_backup_gb_month": 0.095,
        "logs_gb_month": 0.03,
        "ebs_gb_month": {"gp2": 0.1, "gp3": 0.08},
        "ec2_hour": {f"t{i}": 0.1 for i in range(100)},
        "rds_hour": {"PostgreSQL": {}},
    }


def test_incomplete_new_region_is_left_out_until_fully_priced():
    new = complete_region()
    del new["nat_gateway_hour"]
    result = {"us-east-1": complete_region(), "sa-west-1": new}

    notes = update_prices.drop_incomplete_new_regions(result, shipped={"us-east-1"})

    assert set(result) == {"us-east-1"}
    assert notes == [
        "skip new region sa-west-1 until it's fully priced: sa-west-1: no nat_gateway_hour"
    ]
    assert update_prices.validate(result) == []


def test_complete_new_region_is_kept():
    result = {"us-east-1": complete_region(), "sa-west-1": complete_region()}
    assert update_prices.drop_incomplete_new_regions(result, shipped={"us-east-1"}) == []
    assert set(result) == {"us-east-1", "sa-west-1"}


def test_shipped_region_losing_prices_still_fails():
    broken = complete_region()
    del broken["nat_gateway_hour"]
    result = {"us-east-1": broken}

    assert update_prices.drop_incomplete_new_regions(result, shipped={"us-east-1"}) == []
    assert update_prices.validate(result) == ["us-east-1: no nat_gateway_hour"]


def test_shipped_regions_reads_the_bundled_file():
    bundled = Path(__file__).parent.parent / "src" / "costwatch" / "data" / "prices.json.gz"
    regions = update_prices.shipped_regions(bundled)
    assert "us-east-1" in regions
    assert "sa-west-1" not in regions
    assert update_prices.shipped_regions(bundled.with_name("missing.json.gz")) == set()
