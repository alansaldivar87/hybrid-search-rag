---
doc_id: RB-DB-101
title: PostgreSQL Primary Failover Runbook
type: runbook
owner: Database Reliability
last_reviewed: 2026-10-19
---
# PostgreSQL Primary Failover Runbook

## When to Use

Use this runbook when the primary node of a PostgreSQL cluster is unhealthy and writes are failing, or when the alert `PGPrimaryUnreachable` has fired for more than 3 minutes. Do not use it for slow queries; see the query performance runbook instead.

## Triggering Alerts

The alert `PGReplicationLagHigh` fires when replication lag on any replica exceeds 30 seconds for 5 minutes. The alert `PGPrimaryUnreachable` fires when the primary fails 3 consecutive health checks. Both alerts page the database on-call engineer.

## Pre-Checks

Before promoting a replica, confirm the replica's lag by running `brightctl db status --cluster <name>` and reading the `lag_seconds` column. Do not promote a replica whose lag is greater than 120 seconds without approval from the incident commander, because the lagging transactions will be lost. Confirm that no schema migration is in progress by checking the `migrations` lock table.

## Failover Procedure

1. Announce the failover in the incident channel.
2. Fence the old primary so it cannot accept writes: `brightctl db fence --cluster <name> --node <old-primary>`.
3. Promote the healthiest replica: `brightctl db promote --cluster <name> --node <replica>`.
4. Verify that the application reconnects by watching the `db_connections_active` dashboard panel. Connection pools refresh within 60 seconds.
5. Rebuild the old primary as a replica once it is healthy: `brightctl db rejoin --cluster <name> --node <old-primary>`.

## Error Codes

DB-5021 means the selected replica is not in sync and the promotion was refused; choose another replica or wait for the lag to drop. DB-5034 means fencing failed because the old primary did not acknowledge; power the node off through the cloud console before retrying. DB-5040 means the cluster has no eligible replica; escalate to the Database Reliability lead immediately.

## After the Failover

Take a fresh base backup of the new primary within 4 hours. Record the measured data loss window, if any, in the incident timeline. A failover always requires a postmortem, even when no customer impact was observed.
