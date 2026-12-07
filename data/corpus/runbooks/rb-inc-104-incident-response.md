---
doc_id: RB-INC-104
title: Incident Response Runbook
type: runbook
owner: Site Reliability
last_reviewed: 2026-11-04
---
# Incident Response Runbook

## Declaring an Incident

Anyone may declare an incident. Run `/incident declare` in chat, choose a severity, and write a one-line summary. The bot creates a dedicated channel named `#inc-YYYYMMDD-short-name` and pages the on-call incident commander. When in doubt about severity, choose the higher one; it can be lowered later.

## Roles

The incident commander owns decisions and coordination and does not debug hands-on. The technical lead directs the investigation. The communications lead writes status page and customer updates. The scribe keeps the timeline. In a Sev3 incident one person may hold several roles; in a Sev1 incident each role must be a different person.

## Customer Communication

For a Sev1 incident, the first status page update must be published within 20 minutes of declaration. Further updates follow every 30 minutes until the incident is mitigated. For Sev2 incidents, the first update is due within 45 minutes and then every 60 minutes. Status page text must describe customer impact, not internal causes.

## Mitigation First

Prefer the fastest safe action that reduces customer impact, such as rolling back the last deployment or disabling a feature flag, before looking for the root cause. Rollbacks during an incident are Emergency changes and follow the emergency rules of the change management policy.

## Handoffs

An incident commander hands off after at most 6 hours on a continuous incident. The handoff is announced in the incident channel and the outgoing commander stays for 15 minutes of overlap.

## Closing and Postmortem

The incident commander closes the incident once impact has ended and monitoring is stable for 30 minutes. A blameless postmortem document is due within 5 business days for Sev1 and Sev2 incidents. Postmortem action items must each have an owner and a due date, and are tracked in the reliability backlog.
