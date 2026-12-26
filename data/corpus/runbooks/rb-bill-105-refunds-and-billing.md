---
doc_id: RB-BILL-105
title: Refunds and Billing Issues Runbook
type: runbook
owner: Billing Operations
last_reviewed: 2026-07-28
---
# Refunds and Billing Issues Runbook

## Refund Eligibility

Annual subscriptions may be refunded in full when the customer asks within 30 days of the purchase or renewal date. After 30 days, annual plans are refunded pro rata only when the cancellation is caused by a breach on our side. Monthly subscriptions are not refunded for the current month, but the customer keeps access until the period ends.

## Approval Limits

A support agent may approve a refund of up to $500. A support team lead may approve up to $2,500. Refunds above $2,500 must be approved by Billing Operations through the finance queue, which answers within 1 business day. Record the approver's name in the ticket before issuing the refund.

## Issuing a Refund

Open the customer's account in the billing console, select the invoice, and choose Refund. Refunds return to the original payment method and take 5 to 10 business days to appear. Never refund to a different card or bank account, even when the customer asks.

## Duplicate Charges

The error code BILL-3301 on an invoice means the payment processor reported a duplicate charge. Confirm that two captures exist for the same invoice ID, then void the second capture instead of refunding it; a void settles faster and has no processor fee. If the second capture is older than 24 hours it can no longer be voided and must be refunded.

## Failed Payments

When a renewal payment fails, the system retries on day 3, day 7, and day 14 after the first failure. The account owner is emailed before each retry. If the payment still fails, the account is suspended on day 21 and its data is kept for a further 60 days before deletion is scheduled.

## Tax and Invoices

Customers can download invoices from the billing page. A corrected invoice with a new tax ID can be issued for invoices from the last 90 days. The error code BILL-3310 means the tax ID failed validation; ask the customer to confirm the ID format for their country.
