# GDPR Travel Data Handling Guideline

> SYNTHETIC SAMPLE DOCUMENT. Created for the Enterprise Knowledge Assistant training project. Not real Coforge or client material.

Document ID: CMP-GDPR-07 | Owner: Coforge Travel Practice, Compliance Office | Version 3.0

## 1. Scope

This guideline applies to every Coforge engagement that processes personal data of travellers located in the European Union or the European Economic Area, including passenger name records (PNRs), hotel guest profiles, loyalty member data and traveller payment data.

## 2. Roles

* The travel client (airline, hotel chain, tour operator) is normally the **data controller**.
* Coforge acts as a **data processor** and may only process personal data on the documented instructions of the client, as recorded in the Data Processing Agreement (DPA).
* Any sub-processor (for example a cloud provider) must be approved in writing by the client before use.

## 3. Lawful Basis and Minimisation

* Booking and ticketing data is processed under the lawful basis of contract performance.
* Marketing use of traveller data requires explicit consent captured and stored with a timestamp.
* Collect only the fields needed for the booking. Passport data (APIS) must not be copied into test or analytics environments.
* Test environments must use masked or synthetic data. Production PNR extracts must never be used for testing.

## 4. Special Category Data

Meal preferences that reveal religion and Special Service Requests (SSRs) for medical assistance (for example `WCHR`, `MEDA`) are special category data. Access must be limited to the operational teams that need it, and these fields must be excluded from reporting extracts.

## 5. Retention

| Data set | Retention period |
| --- | --- |
| PNR and ticketing records | 5 years after travel date |
| Hotel guest folios | 7 years (financial record requirements) |
| Loyalty profiles of closed accounts | 36 months, then anonymise |
| Call centre recordings | 90 days |
| Application logs containing traveller identifiers | 30 days |

## 6. Data Subject Requests

Data subject access, rectification and erasure requests received by Coforge teams must be forwarded to the client's privacy office within **2 business days**. The client must answer the traveller within one month. Coforge teams must never respond to the traveller directly unless the DPA allows it.

## 7. Personal Data Breach

1. Report any suspected breach to the Coforge Security Operations Centre and the engagement manager **immediately**, and in any case within 4 hours of discovery.
2. The engagement manager notifies the client's Data Protection Officer within 24 hours so the client can meet the 72-hour supervisory authority deadline.
3. Record the breach in the engagement breach register with incident ID format `GDPR-INC-YYYY-NNN`.

## 8. International Transfers

Transfers of EU traveller data to delivery centres outside the EEA are allowed only under Standard Contractual Clauses listed in the DPA, with a completed Transfer Impact Assessment.
