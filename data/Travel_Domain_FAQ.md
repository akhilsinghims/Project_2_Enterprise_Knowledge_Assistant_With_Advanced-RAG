# Coforge Tour and Travel Domain FAQ

> SYNTHETIC SAMPLE DOCUMENT. Created for the Enterprise Knowledge Assistant training project. Not real Coforge or client material.

Document ID: PRC-FAQ-11 | Owner: Coforge Travel Practice, Knowledge Management

## General

**Q: What is a PNR?**
A Passenger Name Record (PNR) is the booking record in a reservation system. It holds at minimum the passenger name, itinerary, contact details, ticketing arrangement and the agent or system that created it (the five mandatory elements). Each PNR is identified by a six-character record locator, for example `K7QX2M`.

**Q: What is the difference between a GDS and NDC?**
A Global Distribution System (GDS) such as Amadeus, Sabre or Travelport distributes airline content using traditional fares filed through ATPCO. New Distribution Capability (NDC) is the IATA XML standard that lets an airline sell offers directly to agents through its own API, including dynamic pricing and rich content such as seat photos and bundles.

**Q: What does EMD stand for?**
An Electronic Miscellaneous Document (EMD) records ancillary payments such as extra baggage, seats or change fees. EMD-A is associated with a flight coupon; EMD-S is standalone.

**Q: What is a BSP?**
The IATA Billing and Settlement Plan (BSP) settles payments between travel agents and airlines. Agents report ticket sales and refunds, and BSP produces a single billing statement per period.

## Engagement Questions

**Q: Who approves production releases on travel client engagements?**
Releases need approval from the client's Change Advisory Board (CAB). The Coforge delivery lead submits the change request at least 5 business days before the release window. Emergency changes follow the client's emergency change process and must be reviewed by the CAB within 2 business days after deployment.

**Q: What is the standard severity model for travel production incidents?**
Coforge uses four levels. Sev 1: booking or ticketing is down for all users, response within 15 minutes. Sev 2: a major function such as refunds or a channel is down, response within 30 minutes. Sev 3: partial impact with a workaround, response within 4 hours. Sev 4: cosmetic or question, response within 2 business days.

**Q: Which environments are used in a typical travel engagement?**
DEV, SIT (system integration test), UAT (user acceptance test), PRE-PROD and PROD. GDS and NDC connections in DEV and SIT must point to supplier test systems only.

**Q: Can we use real customer PNRs for testing?**
No. Production PNR data must never be used in test environments. Use masked or synthetic data, as required by the GDPR Travel Data Handling guideline (CMP-GDPR-07).

**Q: Where do I find the onboarding steps for a new travel client?**
See the Client Onboarding Runbook (document ID PRC-ONB-04). It covers the 30-60-90 day plan, access requests and knowledge transfer.
