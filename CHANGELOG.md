# Changelog

All notable changes to costwatch. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[semantic versioning](https://semver.org/): the CLI options, exit codes, check IDs and JSON
output (`schema_version`) are the public interface.

## [1.2.9] - 2026-12-28

### Changed
- Prices updated from the AWS price list published 2026-12-24.

## [1.2.8] - 2026-12-21

### Changed
- Prices updated from the AWS price list published 2026-12-19.

## [1.2.7] - 2026-12-15

### Changed
- Prices updated from the AWS price list published 2026-12-14.

## [1.2.6] - 2026-12-08

### Changed
- Prices updated from the AWS price list published 2026-12-07.

## [1.2.5] - 2026-11-30

### Changed
- Prices updated from the AWS price list published 2026-11-24.

## [1.2.4] - 2026-11-23

### Changed
- Prices updated from the AWS price list published 2026-11-21.

## [1.2.3] - 2026-11-16

### Changed
- Prices updated from the AWS price list published 2026-11-14.

## [1.2.2] - 2026-11-09

### Changed
- Prices updated from the AWS price list published 2026-11-07.

## [1.2.1] - 2026-11-07

### Fixed
- `duplicate-trail` no longer reports a trail that records data events only: those are charged
  whichever trail records them, so it isn't a copy. Needs `cloudtrail:GetEventSelectors`;
  `costwatch policy` prints it.

## [1.2.0] - 2026-11-07

### Added
- `duplicate-trail`: extra CloudTrail trails, priced from what the bill charged for extra copies of
  management events in the last 30 days. Needs `cloudtrail:DescribeTrails` and
  `ce:GetCostAndUsage`. Cost Explorer's $0.01 request is only made when an account has a second
  trail.

## [1.1.0] - 2026-11-06

### Added
- `orphaned-rds-snapshot`: newer manual RDS and Aurora snapshots whose database has been deleted.
  `old-rds-snapshot` only flags them after `--snapshot-age-days`, but they're billed from day one.
- `orphaned-backup`: AWS Backup recovery points whose RDS, Aurora or EBS source has been deleted.
  Needs `backup:ListBackupVaults`, `backup:ListRecoveryPointsByBackupVault` and
  `rds:DescribeDBClusters`; `costwatch policy` prints them.

## [1.0.5] - 2026-11-02

### Changed
- Prices updated from the AWS price list published 2026-10-29.

## [1.0.4] - 2026-10-19

### Changed
- Prices updated from the AWS price list published 2026-10-15.

## [1.0.3] - 2026-10-15

### Fixed
- Profiles that sign in with `aws login` failed with "Missing Dependency: Using the login
  credential provider requires an additional dependency". costwatch now installs
  `boto3[crt]`, so these profiles work with `--profile` like any other.

### Changed
- Updated all dependencies to their latest releases (boto3/botocore 1.43.114, moto 5.2.4,
  ruff 0.17.1 and others).

## [1.0.2] - 2026-10-12

### Changed
- Prices updated from the AWS price list published 2026-10-09.

## [1.0.1] - 2026-10-09

### Fixed
- `costwatch policy` was missing `elasticloadbalancing:DescribeTags`, so the
  `idle-load-balancer` check failed with AccessDenied under a role built from it. A new test
  records every AWS call a scan makes and fails if the policy doesn't allow it.

## [1.0.0] - 2026-10-09

### Added
- **Regional prices.** Every finding is priced with its region's AWS on-demand list prices
  (EC2 by instance type, RDS by engine/class/Multi-AZ, EBS, snapshots, load balancers, NAT
  gateways, log storage), bundled with the package and refreshed monthly from the public AWS
  price list. Reports show the price list date.
- **`--tfstate`**: mark findings as Terraform-managed (with the resource address),
  CloudFormation-managed or unmanaged. Reads local files, directories, S3 objects and S3
  prefixes including workspaces. Managed findings get a "remove it from the code"
  recommendation.
- Seven checks: `idle-ec2-instance`, `idle-rds-instance`, `idle-nat-gateway`, `gp2-volume`,
  `unused-ami`, `retained-rds-backup`, `log-group-no-retention`.
- `--checks` / `--skip-checks` and `costwatch checks`.
- Ignoring findings with the `costwatch:ignore` tag, `--ignore` or `--ignore-file`.
- `--format table|json|csv|markdown`, `--output`, and `--fail-over` for CI (exit code 1).
- `--role-arn` / `--external-id` to scan another account.
- JSON output gains `schema_version`, `costwatch_version`, `generated_at`, `ignored`,
  `prices_as_of`.
- A small Python API: `from costwatch import scan, ScanConfig`, and `python -m costwatch`.

### Changed
- `idle-load-balancer` also uses CloudWatch traffic: load balancers with targets but no traffic
  are flagged, and ones serving traffic without targets (e.g. HTTPS redirects) are not.
- `old-ebs-snapshot` skips snapshots managed by AWS Backup or Data Lifecycle Manager and prices
  archive-tier snapshots correctly.
- gp2 volumes on long-stopped instances are no longer counted twice.
- Errors are shortened to the AWS error code and message; an unexpected error in one check no
  longer stops the scan. AWS calls retry with backoff when throttled.
- 100% test coverage, enforced in CI, plus type checking with mypy.

## [0.1.0] - 2026-10-09

### Added
- First release: `scan` with checks for unattached EBS volumes, old EBS snapshots, unused
  Elastic IPs, long-stopped instances, idle load balancers and old manual RDS snapshots.
- `--owners`: owners from tags, then the CloudTrail creator.
- `policy` command printing the read-only IAM policy.

[1.2.9]: https://github.com/jonmelia/costwatch/compare/v1.2.8...v1.2.9
[1.2.8]: https://github.com/jonmelia/costwatch/compare/v1.2.7...v1.2.8
[1.2.7]: https://github.com/jonmelia/costwatch/compare/v1.2.6...v1.2.7
[1.2.6]: https://github.com/jonmelia/costwatch/compare/v1.2.5...v1.2.6
[1.2.5]: https://github.com/jonmelia/costwatch/compare/v1.2.4...v1.2.5
[1.2.4]: https://github.com/jonmelia/costwatch/compare/v1.2.3...v1.2.4
[1.2.3]: https://github.com/jonmelia/costwatch/compare/v1.2.2...v1.2.3
[1.2.2]: https://github.com/jonmelia/costwatch/compare/v1.2.1...v1.2.2
[1.1.0]: https://github.com/jonmelia/costwatch/compare/v1.0.5...v1.1.0
[1.0.5]: https://github.com/jonmelia/costwatch/compare/v1.0.4...v1.0.5
[1.0.4]: https://github.com/jonmelia/costwatch/compare/v1.0.3...v1.0.4
[1.0.3]: https://github.com/jonmelia/costwatch/compare/v1.0.2...v1.0.3
[1.0.2]: https://github.com/jonmelia/costwatch/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/jonmelia/costwatch/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/jonmelia/costwatch/compare/v0.1.0...v1.0.0
[0.1.0]: https://github.com/jonmelia/costwatch/releases/tag/v0.1.0
