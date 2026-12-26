---
doc_id: POL-ENG-005
title: Production Change Management Policy
type: policy
owner: Platform Engineering
last_reviewed: 2026-10-01
---
# Production Change Management Policy

## Change Types

Every production change is classified as Standard, Normal, or Emergency. A Standard change is pre-approved and low risk, such as a routine dependency bump deployed through the pipeline. A Normal change is anything that is not pre-approved. An Emergency change is one needed to resolve or prevent a Sev1 or Sev2 incident.

## Review Requirements

A Normal change requires approval from 2 reviewers, at least one of whom is a code owner for the affected service. Changes labeled high-risk, including database schema migrations and changes to authentication, must also be approved by the Change Advisory Board, which meets on Tuesdays and Thursdays. Every change must include a written rollback plan in the pull request description.

## Deployment Windows

Normal changes may be deployed Monday through Thursday between 09:00 and 16:00 UTC. Deployments on Fridays, weekends, and company holidays are allowed only for Emergency changes. A change freeze applies from December 15 through January 2 each year; during the freeze only Emergency changes may ship.

## Emergency Changes

An Emergency change may be deployed with a single reviewer when the incident commander approves it in the incident channel. The change must be reviewed retroactively by a second engineer within 2 business days. Emergency changes that bypass the pipeline must be reconciled into the main branch within 24 hours.

## Feature Flags

New customer-facing behavior must ship behind a feature flag that is off by default. Flags are rolled out in stages: 1% of traffic, then 10%, then 50%, then 100%, with at least 30 minutes of observation between stages. Flags that have been fully on for 60 days must be removed from the code.

## Audit Trail

The deployment pipeline records who approved and who deployed each change. These records are part of the audit log and follow the audit log retention period.
