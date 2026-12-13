"""Text content of the sample PDF and DOCX documents built by generate_sample_docs.py.

Every document is synthetic sample content for this training project. Each section is
(heading, [paragraphs]). A heading starting with "PAGEBREAK:" starts a new PDF page.
"""

DISCLAIMER = (
    "SYNTHETIC SAMPLE DOCUMENT. Created for the Enterprise Knowledge Assistant training project. "
    "Not real Coforge or client material."
)

Section = tuple[str, list[str]]

DOCUMENTS: dict[str, dict] = {
    # ------------------------------------------------------------------ PDF
    "Airline_Ticketing_SOP.pdf": {
        "title": "Airline Ticketing and Refund Standard Operating Procedure",
        "meta": "Document ID: AIR-TKT-SOP-03 | Owner: Coforge Travel Practice, Airline Desk | Version 4.2",
        "sections": [
            ("1. Purpose and Scope", [
                "This SOP defines how ticketing, voids, cancellations and refunds are handled on airline "
                "and travel agency engagements supported by Coforge. It applies to tickets issued through "
                "a GDS and to NDC orders, unless a section states otherwise.",
            ]),
            ("2. Ticketing Time Limits", [
                "A ticket must be issued before the ticketing time limit (TTL) in the PNR. For published "
                "fares the default TTL is 72 hours after booking, or 24 hours before departure, whichever "
                "comes first. If the TTL passes, the airline cancels the reservation automatically and the "
                "fare is not guaranteed.",
                "Fares are only guaranteed once the ticket is issued. A stored fare quote (TST) is not a "
                "guarantee.",
            ]),
            ("3. Void Rules", [
                "A ticket may be voided free of charge until 23:59 local agency time on the day of issue "
                "(same-day void). Voids are not allowed for tickets with a departure within 2 hours, or "
                "once any coupon has been used or its status is not OPEN. After the void window the ticket "
                "must follow the cancellation and refund process below.",
            ]),
            ("PAGEBREAK:4. Airline Ticket Cancellation Policy", [
                "Policy ID TKT-CXL-04. A cancellation request is accepted up to the scheduled departure "
                "time of the first flight. After departure the unused ticket is treated as a no-show.",
                "Refundable fares (fare families FLEX and BUSINESS): cancellation is free of charge and the "
                "full fare plus taxes is refunded to the original form of payment.",
                "Semi-flexible fares (fare family STANDARD): a cancellation fee of 75 USD per passenger "
                "applies. The fee is deducted from the refundable fare.",
                "Non-refundable fares (fare family SAVER and fare basis codes ending in NR): the fare is "
                "not refunded. Only government taxes and airport charges (tax codes such as US, XF and GB) "
                "are returned; carrier-imposed surcharges (YQ and YR) are not refunded.",
                "No-show: if the passenger does not cancel before departure, a no-show fee of 150 USD "
                "applies in addition to the normal cancellation fee, and onward segments on the same "
                "ticket are cancelled by the airline.",
                "Under the 24-hour rule, any ticket for travel to or from the United States booked at least "
                "7 days before departure can be cancelled for a full refund within 24 hours of purchase.",
            ]),
            ("5. Partial Refunds on Multi-Leg Itineraries", [
                "Policy ID TKT-RFND-07. A partial refund applies when one or more flight coupons of a "
                "multi-leg (multi-segment) ticket have been flown and the remaining coupons are cancelled.",
                "Calculation method: refund = total fare paid minus the fare for the journey actually "
                "flown (recalculated at the one-way or applicable fare for the used sector on the date of "
                "ticketing) minus the cancellation fee of the fare family. If the used-sector fare is "
                "higher than the total fare paid, no fare amount is refunded.",
                "Unused taxes are always refunded for the unflown sectors, even on non-refundable fares, "
                "because they relate to airports the passenger did not use.",
                "Partial refunds must be processed through the GDS automated refund function (for Amadeus, "
                "the TRF entry) where possible. If the automated function cannot price the used journey, "
                "raise a manual refund request (ADM/ACM queue) to the airline with reason code PRF-MAN.",
                "Partial refunds on NDC orders are processed with the OrderChange message to remove the "
                "unused order items. The airline returns the refund amount in the OrderViewRS.",
                "Coupons must be refunded in sequence: a later coupon cannot be refunded while an earlier "
                "coupon on the same ticket is still OPEN.",
            ]),
            ("PAGEBREAK:6. Refund Processing Times", [
                "Refunds to a credit card are submitted to BSP in the current reporting period and are "
                "normally credited within 7 to 10 business days. Refunds paid by bank transfer can take up "
                "to 20 business days. Refund requests must be submitted within 12 months of the ticket "
                "expiry date (see IATA Standards Overview, BSP reporting).",
            ]),
            ("7. Involuntary Changes", [
                "If the airline cancels a flight or changes the schedule by more than 3 hours, the "
                "passenger is entitled to a free rebooking or a full refund of the unused portion, "
                "including on non-refundable fares. Use waiver code INVOL in the refund or reissue entry. "
                "For flights departing the EU, EU Regulation 261/2004 compensation is handled by the "
                "airline, not the agency.",
            ]),
            ("8. Escalation", [
                "Refund disputes older than 30 days are escalated to the airline account manager. "
                "Suspected fraudulent refunds must be reported to the client's revenue integrity team "
                "the same day.",
            ]),
        ],
    },
    "GDS_NDC_Integration_Guide.pdf": {
        "title": "GDS and NDC Integration Guide",
        "meta": "Document ID: AIR-INT-GDS-05 | Owner: Coforge Travel Practice, Distribution Engineering | Version 2.3",
        "sections": [
            ("1. Overview", [
                "This guide describes the reference architecture Coforge uses to connect booking platforms "
                "to Global Distribution Systems (Amadeus, Sabre, Travelport) and to airline NDC APIs. The "
                "goal is a single internal booking flow that can source content from both channels.",
            ]),
            ("2. Reference Architecture", [
                "The integration layer has four components: (1) a Channel Adapter per supplier that "
                "converts supplier messages to the internal canonical model, (2) an Offer Aggregator that "
                "merges and de-duplicates GDS fares and NDC offers, (3) an Order Manager that owns the "
                "booking state, and (4) a Servicing Gateway for changes, cancellations and refunds.",
                "All supplier calls go through a circuit breaker. If a supplier exceeds 20 percent errors "
                "in a 5-minute window, the breaker opens for 60 seconds and the aggregator returns results "
                "from the remaining suppliers.",
            ]),
            ("PAGEBREAK:3. GDS Workflow", [
                "Standard GDS booking flow: Availability -> Fare Quote (pricing, stored as TST) -> Sell "
                "segments -> Add passenger data and SSRs -> End transaction (creates the PNR record "
                "locator) -> Ticketing.",
                "Sessions: GDS web service sessions must be closed explicitly. Leaving sessions open "
                "consumes the client's session pool and leads to error GDS-SESS-429 (session limit "
                "reached).",
                "Queue handling: schedule changes and ticketing deadlines arrive on GDS queues. The "
                "Servicing Gateway reads queue 1 (schedule changes) and queue 7 (ticketing time limits) "
                "every 15 minutes.",
            ]),
            ("4. NDC Workflow", [
                "NDC 21.3 booking flow: AirShopping (returns offers) -> OfferPrice (confirms price and "
                "conditions, offer valid for 15 minutes by default) -> OrderCreate (creates the order and "
                "takes payment) -> OrderRetrieve for servicing.",
                "Offers are airline-priced and expire. The aggregator must store the OfferID and "
                "ResponseID together and never reuse an expired offer. An expired offer returns error "
                "NDC-ERR-1042 (offer expired); the correct action is to re-shop, not to retry the "
                "OrderCreate.",
                "Ancillaries in NDC (bags, seats, meals) are added as service items in OfferPrice or "
                "through OrderChange after booking, and do not require a separate EMD workflow in the "
                "booking tool.",
            ]),
            ("PAGEBREAK:5. Error Handling and Retries", [
                "Transient errors (HTTP 503, timeouts, GDS-SESS-429) are retried at most 3 times with "
                "exponential backoff starting at 2 seconds. Business errors (NDC-ERR-1042, fare no longer "
                "available, invalid passenger data) must never be retried automatically.",
                "OrderCreate and Ticketing calls are not idempotent on most suppliers. Before retrying "
                "after a timeout, call OrderRetrieve or retrieve the PNR to check whether the booking was "
                "created, to avoid duplicate bookings.",
            ]),
            ("6. Testing", [
                "Integration tests run against supplier certification (test) systems only. Each airline "
                "NDC connection requires the airline's certification sign-off before production traffic. "
                "Plan 4 to 6 weeks per airline for NDC certification.",
            ]),
        ],
    },
    "Tour_Operator_Booking_Policy.pdf": {
        "title": "Tour Operator and Travel Agency Booking Policy",
        "meta": "Document ID: TOP-BKG-01 | Owner: Coforge Travel Practice, Tour Operator Desk | Version 3.1",
        "sections": [
            ("1. Scope", [
                "This policy defines standard booking, deposit, amendment and cancellation terms used in "
                "the reference implementation for tour operator and travel agency clients. Client-specific "
                "terms always override this reference policy.",
            ]),
            ("2. Deposits and Final Payment", [
                "A non-refundable deposit of 20 percent of the tour price is due at booking. The balance "
                "is due 45 days before departure. Bookings made within 45 days of departure must be paid "
                "in full at booking. If the balance is not received by the due date, the booking is "
                "cancelled and the cancellation charges in section 4 apply.",
            ]),
            ("3. Amendments", [
                "Name changes are allowed free of charge up to 30 days before departure, subject to the "
                "airline's rules for any flights included. Date or destination changes are treated as a "
                "cancellation and rebooking, but an amendment fee of 40 USD per person applies instead of "
                "cancellation charges if requested more than 60 days before departure.",
            ]),
            ("PAGEBREAK:4. Tour Cancellation Charges", [
                "Cancellations by the customer must be made in writing. Charges are calculated from the "
                "date the written notice is received:",
                "More than 60 days before departure: loss of deposit only.",
                "59 to 30 days before departure: 40 percent of the tour price.",
                "29 to 15 days before departure: 70 percent of the tour price.",
                "14 days or fewer before departure, or no-show: 100 percent of the tour price.",
                "For dynamic packages (flight plus hotel built at booking time) the package rules in "
                "Dynamic Packaging and Fare Rules (TOP-PKG-09) apply instead.",
            ]),
            ("5. Cancellation by the Tour Operator", [
                "If the tour operator cancels a tour (for example because the minimum group size of 12 "
                "passengers is not reached), customers receive a full refund within 14 days, or may "
                "choose an alternative tour of equal or higher value without additional cost. Minimum "
                "group size cancellations must be notified at least 21 days before departure.",
            ]),
            ("6. Travel Insurance and Documents", [
                "Agents must offer travel insurance at the time of booking and record the customer's "
                "decision in the booking (field INS_OFFERED = Y and INS_ACCEPTED = Y or N). Customers are "
                "responsible for valid passports and visas; agents must advise on entry requirements but "
                "cannot guarantee visa approval.",
            ]),
            ("7. Agency Commission", [
                "Standard commission for partner travel agencies is 10 percent of the tour price "
                "excluding taxes. Commission is paid monthly after the tour has departed. Commission is "
                "recalled for tours cancelled after commission payment.",
            ]),
        ],
    },
    "Coforge_Travel_Domain_Playbook.pdf": {
        "title": "Coforge Travel Practice Domain Playbook",
        "meta": "Document ID: PRC-PLAY-01 | Owner: Coforge Travel Practice Leadership | Version 5.0",
        "sections": [
            ("1. Purpose", [
                "The playbook gives consultants and delivery teams a common approach for travel and "
                "hospitality engagements: how we engage, the reference solutions we bring, and the quality "
                "gates every engagement must pass.",
            ]),
            ("2. Service Offerings", [
                "The Tour and Travel Domain Service Line offers: (1) Distribution modernisation (GDS to "
                "NDC transition, offer and order management), (2) Hospitality technology (CRS, channel "
                "manager, PMS integration, loyalty), (3) Travel retail and digital (booking engines, mobile "
                "apps, personalisation), (4) Operations and support (24x7 application support, revenue "
                "accounting, refunds back office), and (5) Data and AI (demand forecasting, disruption "
                "management, conversational assistants).",
            ]),
            ("PAGEBREAK:3. Engagement Lifecycle", [
                "Every engagement follows five phases: Discover (2 to 4 weeks), Design (4 to 6 weeks), "
                "Build, Transition and Run. Discover must end with a signed scope document and a "
                "domain-risk register. Design must end with an architecture decision record (ADR) set "
                "reviewed by the Travel Practice architecture board.",
            ]),
            ("4. Quality Gates", [
                "Gate G1 (end of Design): architecture board review, security and PCI-DSS impact "
                "assessment, GDPR data map. Gate G2 (before UAT): 80 percent automated regression "
                "coverage of booking, payment and refund flows, and supplier certification plan. Gate G3 "
                "(go-live): performance test at 2x the client's peak season booking volume, rollback "
                "plan, and hypercare roster for 4 weeks.",
            ]),
            ("5. Peak Season Rules", [
                "Travel clients have change freezes during peak seasons. Unless the client states "
                "otherwise, no production releases are allowed from 15 December to 5 January and in the "
                "two weeks around Easter. Plan major releases outside these windows.",
            ]),
            ("PAGEBREAK:6. Domain Competency Expectations", [
                "Consultants on travel engagements must complete the Travel Domain Foundation course "
                "within 30 days of joining the account. Distribution engineers must also complete the "
                "NDC 21.3 practitioner module. Hospitality consultants complete the CRS and channel "
                "management module.",
            ]),
            ("7. Reusable Assets", [
                "The Travel Practice maintains reusable accelerators: the NDC Channel Adapter starter kit, "
                "the Refund Automation bot for partial refunds, the Hotel Rate Parity checker, and test "
                "data generators that produce synthetic PNRs and guest profiles. Request access through "
                "the Travel Practice asset portal.",
            ]),
        ],
    },
    # ------------------------------------------------------------------ DOCX
    "Baggage_Policy_Handbook.docx": {
        "title": "Baggage Policy Handbook",
        "meta": "Document ID: AIR-BAG-02 | Owner: Coforge Travel Practice, Airline Desk | Version 3.3",
        "sections": [
            ("1. Purpose", [
                "This handbook gives the reference baggage rules used when configuring booking engines "
                "and airline servicing tools. Airline-specific rules filed in ATPCO always take priority.",
            ]),
            ("2. Cabin Baggage", [
                "Economy passengers may carry one cabin bag up to 7 kg and 55 x 40 x 20 cm plus one "
                "personal item (40 x 30 x 15 cm). Business passengers may carry two cabin bags up to "
                "7 kg each. SAVER fares on short-haul routes include the personal item only.",
            ]),
            ("3. Checked Baggage Allowance", [
                "Weight concept (most routes): Economy SAVER 0 kg, Economy STANDARD 23 kg, Economy FLEX "
                "2 x 23 kg, Business 2 x 32 kg.",
                "Piece concept (routes to or from the Americas): Economy 1 piece of 23 kg, Business 2 "
                "pieces of 32 kg each, maximum dimensions 158 cm (length + width + height).",
                "The most significant carrier rule (IATA Resolution 302) decides which airline's "
                "baggage rules apply to an interline itinerary.",
            ]),
            ("4. Excess and Prepaid Baggage", [
                "Prepaid extra bags bought online at least 24 hours before departure cost 40 USD per bag "
                "per sector on short-haul and 80 USD on long-haul. At the airport the price is 50 percent "
                "higher. Extra baggage is sold as an EMD-A (associated with the flight coupon) in GDS "
                "flows, or as a service item in NDC.",
                "Overweight bags between 23 and 32 kg are charged 60 USD per sector. Bags above 32 kg "
                "are not accepted as checked baggage and must be sent as cargo.",
            ]),
            ("5. Special Baggage", [
                "Sports equipment (golf, ski, bicycle) counts as one piece of checked baggage if under "
                "23 kg; bicycles must be booked at least 48 hours in advance with SSR BIKE. Musical "
                "instruments larger than cabin size need an extra seat booked with SSR CBBG. Mobility "
                "aids and wheelchairs are carried free of charge and do not count toward the allowance.",
            ]),
            ("6. Mishandled Baggage", [
                "Delayed or damaged baggage must be reported at the airport within 7 days for damage and "
                "21 days for delay, by filing a Property Irregularity Report (PIR). Liability is limited "
                "by the Montreal Convention to 1,288 Special Drawing Rights per passenger. Interim "
                "expense allowance for delayed bags is 50 USD per day for up to 5 days.",
            ]),
        ],
    },
    "Hotel_Distribution_CRS_Guide.docx": {
        "title": "Hotel Distribution and CRS Guide",
        "meta": "Document ID: HSP-DST-03 | Owner: Coforge Travel Practice, Hospitality Desk | Version 2.6",
        "sections": [
            ("1. Distribution Landscape", [
                "Hotels distribute inventory through direct channels (brand website, call centre, mobile "
                "app), OTAs, GDS for corporate travel agents, and wholesalers. The Central Reservation "
                "System (CRS) is the single source of truth for rates and availability across chains.",
            ]),
            ("2. System Roles", [
                "PMS (Property Management System): property-level operations, check-in, folios and "
                "housekeeping. CRS: central rates, inventory and reservations. Channel Manager: pushes "
                "availability, rates and restrictions (ARI) from the CRS to OTAs and other channels. "
                "RMS (Revenue Management System): recommends prices and restrictions.",
            ]),
            ("3. ARI Updates and Message Standards", [
                "Availability, rates and inventory updates use OpenTravel (OTA) XML messages: "
                "OTA_HotelAvailNotifRQ for availability and restrictions, OTA_HotelRateAmountNotifRQ for "
                "rates, and OTA_HotelResNotifRQ for reservation delivery. Updates must reach channels "
                "within 60 seconds of a change in the CRS; delays above 5 minutes raise alert "
                "CHM-LAG-500.",
            ]),
            ("4. Rate Parity", [
                "Rate parity means the same room and rate conditions are sold at the same price on all "
                "public channels. The Hotel Rate Parity checker compares public rates every 4 hours and "
                "flags differences above 2 percent. Member-only and package rates are excluded from "
                "parity checks.",
            ]),
            ("5. Overbooking and Inventory Control", [
                "The CRS uses a shared inventory pool. Overbooking up to 5 percent of physical rooms is "
                "allowed on high-demand dates only when approved by the revenue manager. If a guest with "
                "a confirmed reservation is walked (relocated), the hotel pays for one night at a "
                "comparable hotel and transport, and the walk is logged with reason code WALK-OB.",
            ]),
            ("6. Channel Onboarding Steps", [
                "1. Agree content mapping (room type and rate plan codes) with the channel. 2. Configure "
                "the mapping in the channel manager. 3. Run a 48-hour test with a closed-to-sale test "
                "rate. 4. Verify reservation delivery for new, modified and cancelled bookings. 5. Open "
                "sales and monitor for CHM-LAG-500 and mapping errors (CHM-MAP-404) during the first week.",
            ]),
        ],
    },
    "Travel_Payments_PCI_DSS_Guidelines.docx": {
        "title": "Travel Payments PCI-DSS Guidelines",
        "meta": "Document ID: CMP-PCI-04 | Owner: Coforge Travel Practice, Compliance Office | Version 4.0",
        "sections": [
            ("1. Scope", [
                "These guidelines apply to any Coforge-built or Coforge-supported system that stores, "
                "processes or transmits cardholder data for travel bookings. The target standard is "
                "PCI-DSS version 4.0.",
            ]),
            ("2. Core Rules", [
                "Never store the card verification code (CVV/CVC) after authorisation, in any form, "
                "including logs. Never store full track data. The primary account number (PAN) must be "
                "rendered unreadable wherever stored (tokenisation preferred, or strong encryption). "
                "Displays must mask the PAN to show at most the first 6 and last 4 digits.",
            ]),
            ("3. Card Data in PNRs and Reservations", [
                "Card numbers must not be entered in free-text PNR remarks or hotel reservation comments. "
                "Use the dedicated form-of-payment (FOP) fields, which are masked and access controlled by "
                "the GDS or CRS. Any card number found in a remark must be deleted and reported as a "
                "security incident with code PCI-INC-REMARK.",
            ]),
            ("4. Tokenisation and Virtual Cards", [
                "Booking platforms should send card details directly from the customer's browser to the "
                "payment service provider (hosted payment page or client-side encryption) and keep only "
                "the returned token. Hotel payments by travel agencies should use virtual card numbers "
                "(VCNs) that are single-use and limited to the booking amount.",
            ]),
            ("5. 3-D Secure and Fraud", [
                "Online card payments from the EEA must use 3-D Secure 2 to meet Strong Customer "
                "Authentication. Bookings with a departure within 24 hours, mismatched billing country, "
                "or more than 3 card attempts are routed to manual fraud review.",
            ]),
            ("6. Access, Logging and Testing", [
                "Access to cardholder data environments requires multi-factor authentication and is "
                "reviewed every 90 days. Logs must never contain PAN or CVV; automated log scanning must "
                "run daily. Test environments must use the payment provider's test card numbers only, "
                "never real card data. Quarterly external vulnerability scans by an Approved Scanning "
                "Vendor (ASV) are mandatory.",
            ]),
        ],
    },
    "Client_Onboarding_Runbook.docx": {
        "title": "Travel Client Onboarding Runbook",
        "meta": "Document ID: PRC-ONB-04 | Owner: Coforge Travel Practice, Delivery Excellence | Version 1.8",
        "sections": [
            ("1. Purpose", [
                "This runbook lists the steps for onboarding a new travel or hospitality client "
                "engagement, from contract signature to steady-state delivery.",
            ]),
            ("2. Day 0 to 30: Mobilise", [
                "Assign the engagement manager, delivery lead and domain lead within 5 business days of "
                "contract signature. Submit access requests for client systems (GDS terminal IDs, CRS "
                "user accounts, ticketing tools) in week 1; GDS office ID access typically takes 10 "
                "business days. Hold the kick-off workshop and agree the RACI, governance calendar and "
                "escalation matrix. Complete the GDPR data map and PCI-DSS scope assessment.",
            ]),
            ("3. Day 31 to 60: Knowledge Transfer", [
                "Run knowledge transfer in three stages: shadow (Coforge observes the incumbent), reverse "
                "shadow (Coforge performs, incumbent supervises), and independent operation. Each "
                "application needs a signed KT completion checklist. Minimum KT duration is 3 weeks per "
                "critical application such as booking, ticketing or refunds.",
            ]),
            ("4. Day 61 to 90: Steady State", [
                "Move to steady-state support with SLAs active from day 61. Publish the first monthly "
                "service report by day 75. Run the first service review with the client by day 90, "
                "including SLA performance, open risks and improvement backlog.",
            ]),
            ("5. Governance Cadence", [
                "Daily stand-up with the client delivery team, weekly status report, monthly service "
                "review, and quarterly business review led by the engagement manager. Risks rated high "
                "must be escalated to the Travel Practice leadership within 48 hours.",
            ]),
            ("6. Onboarding Exit Criteria", [
                "All KT checklists signed, all access provisioned, runbooks reviewed, monitoring "
                "dashboards in place, and the client's acceptance of the transition sign-off document.",
            ]),
        ],
    },
}
