---
doc_id: POL-SEC-001
title: Access Control Policy
type: policy
owner: Security Engineering
last_reviewed: 2026-09-14
---
# Access Control Policy

## Purpose and Scope

This policy defines how Brightwater Cloud employees, contractors, and automated systems obtain and keep access to company systems. It applies to every production and corporate system, including third-party SaaS tools that hold company data.

## Authentication Requirements

All workforce accounts must sign in through the corporate identity provider with multi-factor authentication enabled. SMS codes are not an accepted second factor; use a hardware security key or the authenticator app. Passwords must be at least 14 characters long and must not be reused across systems. Accounts are locked after 8 consecutive failed sign-in attempts and unlock automatically after 30 minutes.

## Privileged Access

Standing administrative access to production is not permitted. Engineers request elevated access through Gatekeeper, the just-in-time access tool. A Gatekeeper session lasts at most 4 hours and must reference an open ticket or incident. Every privileged session is recorded, and recordings are kept for 180 days. Break-glass accounts are stored in the sealed vault and may only be used when Gatekeeper itself is unavailable; each use must be reported to Security Engineering within 24 hours.

## Access Reviews

Managers review the access of their direct reports every quarter. Owners of systems that hold Restricted data perform an additional review every month. Access that is not confirmed within 10 business days of the review opening is removed automatically.

## Offboarding

When an employee or contractor leaves, the People team files a termination ticket and IT revokes all access within 2 hours of the recorded departure time. For involuntary departures, access is revoked before the person is notified. Shared credentials known to the departing person must be rotated within 3 business days.

## Service Accounts

Service accounts must have a named human owner and must not be used for interactive sign-in. Service account keys are rotated every 90 days. Keys that have not been used for 60 days are disabled by the nightly hygiene job and deleted 30 days after that.

## Exceptions

Exceptions to this policy require written approval from the Chief Information Security Officer and expire after 6 months unless renewed.
