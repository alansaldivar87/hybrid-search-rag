---
doc_id: RB-OPS-106
title: Job Queue Backlog Runbook
type: runbook
owner: Platform Engineering
last_reviewed: 2026-09-22
---
# Job Queue Backlog Runbook

## Symptoms

Customers report that imports, exports, or webhooks are delayed. The alert `QueueDepthWarning` fires when a queue holds more than 10,000 messages, and `QueueDepthCritical` fires at 50,000 messages. `QueueOldestMessageAge` fires when the oldest message has waited longer than 15 minutes.

## Assess the Backlog

Run `brightctl queue stats --queue <name>` to see depth, consumer count, and processing rate. Decide whether the cause is a traffic spike, a slow downstream dependency, or a stuck worker. A flat processing rate with rising depth usually points to a traffic spike; a processing rate near zero points to stuck workers.

## Scale Workers

Add workers with `brightctl workers scale --queue <name> --replicas <n>`. The `ingest` queue may be scaled to at most 40 replicas and the `webhooks` queue to at most 24 replicas; going beyond these limits overloads the primary database. Scale in steps of at most 8 replicas and wait 5 minutes between steps while watching database CPU.

## Stuck Workers and Poison Messages

The error code Q-7003 in worker logs marks a poison message: a job that crashes the worker every time it is attempted. A message is moved to the dead-letter queue automatically after 5 failed attempts. To move one immediately, run `brightctl queue quarantine --queue <name> --message <id>`. Restart stuck workers with `brightctl workers restart --queue <name>`.

## Dead-Letter Queue

Messages stay in the dead-letter queue for 14 days and are then deleted. After the underlying bug is fixed, replay them with `brightctl queue replay --queue <name> --from dlq`. Replays are throttled to 200 messages per second so they do not cause a second backlog.

## When to Escalate

Declare a Sev2 incident if the oldest message age exceeds 60 minutes or if webhooks are delayed for more than 30 minutes. Scale workers back to their normal count within 1 hour after the backlog clears.
