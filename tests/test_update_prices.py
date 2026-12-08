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
