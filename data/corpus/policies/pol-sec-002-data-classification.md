---
doc_id: POL-SEC-002
title: Data Classification and Retention Policy
type: policy
owner: Security Engineering
last_reviewed: 2026-08-02
---
# Data Classification and Retention Policy

## Classification Levels

Brightwater Cloud classifies information into four levels. Public information is approved for anyone, such as marketing pages and published documentation. Internal information is for employees and contractors, such as team wikis and roadmaps. Confidential information would cause measurable harm if disclosed, such as customer contracts and financial forecasts. Restricted information is the most sensitive level and covers customer payloads, authentication secrets, and payment data.

## Handling Rules

Restricted data must be encrypted at rest with AES-256 and in transit with TLS 1.2 or newer. Restricted data must never be stored on laptops, removable media, or personal devices. Confidential data may be stored on company-managed laptops because full-disk encryption is enforced on them. Sharing Confidential data with a third party requires a signed non-disclosure agreement. Screenshots of Restricted data must not be posted in chat channels, including incident channels.

## Retention Periods

Customer data is deleted within 30 days of contract termination, unless the customer requests earlier deletion in writing. Database backups are retained for 35 days. Application and audit logs are retained for 400 days. Support tickets are retained for 3 years after they are closed. Recruiting records for unsuccessful candidates are deleted after 12 months.

## Deletion Requests

A customer deletion request is acknowledged within 2 business days and completed within 30 days. The Data Protection Officer signs off on every completed deletion. Data held under a legal hold is exempt from deletion until Legal releases the hold.

## Reporting Mishandled Data

Anyone who suspects that Confidential or Restricted data was exposed must report it to the security hotline or the #security-help channel within 1 hour of noticing. Do not attempt to investigate or clean up on your own before reporting.
