# Hotel Loyalty Program Framework

> SYNTHETIC SAMPLE DOCUMENT. Created for the Enterprise Knowledge Assistant training project. Not real Coforge or client material.

Document ID: HSP-LOY-2024 | Owner: Coforge Travel Practice, Hospitality Desk | Version 2.1

## 1. Purpose

This framework describes how Coforge consultants design and implement loyalty programs for hotel chain clients. It covers tier design, points accrual, redemption, partner integration and the data flows between the Property Management System (PMS), the Central Reservation System (CRS) and the Loyalty Engine.

## 2. Tier Structure

The reference model uses four tiers. Qualification is based on eligible nights in a rolling 12-month window.

| Tier | Qualifying nights | Points multiplier | Key benefits |
| --- | --- | --- | --- |
| Blue | 0 | 1.0x | Member rates, free Wi-Fi |
| Silver | 10 | 1.25x | Late checkout until 14:00 |
| Gold | 25 | 1.5x | Room upgrade subject to availability, lounge access |
| Platinum | 50 | 2.0x | Guaranteed room 72 hours before arrival, suite upgrade |

Tier status is re-evaluated on the member's anniversary date. A member who falls short keeps the current tier for a 90-day grace period, then moves down one tier only (never more than one tier per year).

## 3. Points Accrual

* Base accrual is 10 points per 1 USD of eligible room revenue (excluding taxes and fees).
* Food and beverage charged to the room earns 5 points per 1 USD.
* Bookings made through Online Travel Agencies (OTAs) earn no points unless the rate code starts with `LOYOTA`.
* Points post to the member account within 72 hours of checkout. Posting is triggered by the PMS folio-close event (event code `FOLIO_CLOSED`).

## 4. Redemption Rules

* Reward nights start at 10,000 points for Category 1 properties and go up to 60,000 points for Category 7.
* Points and Cash: members may cover up to 50 percent of a reward night with cash at a fixed rate of 0.006 USD per point.
* Reward night cancellations made at least 48 hours before arrival return the points in full. Later cancellations forfeit 25 percent of the points used.
* Points expire after 24 months of account inactivity. Any accrual or redemption resets the inactivity clock.

## 5. Partner Integration

Airline partner conversions run once per day in a batch file using the partner's member number. The standard conversion ratio is 5 hotel points to 1 airline mile, minimum 10,000 points per transfer. Failed transfers are flagged with status `XFER_REJECTED` and retried on the next batch; after three failures the case is routed to the client's loyalty support queue.

## 6. Data Protection

Loyalty member profiles contain personal data and must be processed under the client's GDPR controls (see GDPR Travel Data Handling guideline, document ID CMP-GDPR-07). Member profiles of accounts closed for more than 36 months must be anonymised.

## 7. Implementation Checklist

1. Confirm tier thresholds and multipliers with the client's loyalty product owner.
2. Map PMS revenue codes to eligible and non-eligible revenue buckets.
3. Configure CRS rate codes that are loyalty eligible, including any `LOYOTA` codes.
4. Set up the nightly partner transfer batch and error monitoring.
5. Run a parallel test of 30 days of folio data before go-live.
