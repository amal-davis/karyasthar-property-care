# Legal pages: client confirmation and legal-review checklist

**Status: DRAFT. Not legally approved.** The Privacy Policy (`/privacy-policy/`) and Terms & Conditions
(`/terms-and-conditions/`) were written from what the website actually does (checked in the code, December 2026)
and from the business process described on the site. They must be confirmed by the client and reviewed by an
Indian legal professional before the site is published.

- Wording: `templates/sections/legal/privacy_content.html`, `templates/sections/legal/terms_content.html`
- Configurable details: `LEGAL` in `core/content.py` (every `None` value is unconfirmed)
- Live list of what is still open: `python manage.py check --deploy` (warnings `core.W001` / `core.W002`)

Until a `LEGAL` value is set, the pages use neutral wording that stays true either way (for example "agreed with
you before work begins") and never show placeholder text. Setting a value replaces that wording automatically.

## 1. Details the client must confirm (`LEGAL` in `core/content.py`)

| Item | Setting | What the page says until it is set |
| --- | --- | --- |
| Legal entity name | `legal_entity_name` | Uses the trading name "Karyasthar Property Care" |
| Privacy / grievance contact person or role | `privacy_contact_name` | Not shown |
| Privacy contact email | `privacy_email` (falls back to `CONTACT['email']` once `CONTACT['is_placeholder']` is False) | Not shown; visitors are sent to the Contact page |
| Business phone | `CONTACT` (`phone_display`, `phone_href`, `is_placeholder`) | Not shown |
| Registered / business address | `business_address` (falls back to `CONTACT['office_address']`) | "Thiruvananthapuram, Kerala, India" |
| "Last updated" dates | `privacy_last_updated`, `terms_last_updated` (`datetime.date`) | Date hidden |
| Hosting location | `hosting_location` | "may be stored on servers in India or in other countries" |
| Data retention | `retention_policy` | Purposes that decide retention, no fixed period |
| Payment terms (methods, timing, advances, taxes) | `payment_terms` | Communicated with the estimate and agreed before work begins |
| Bill Payments service (how bills are funded, receipts, any service charge) | `bill_payment_terms` | Agreed with the customer before any bill is paid |
| Cancellation and rescheduling | `cancellation_policy` | Explained and agreed before work begins |
| Who carries out the work | `service_provider_model` | "members of our team or skilled workers and service providers we coordinate" |
| Governing law | `governing_law` | No governing-law clause; asks customers to contact the business first |
| Courts / jurisdiction | `jurisdiction` | Not shown |

## 2. Facts the policy states about the website (verify again before launch)

These are true of the code today. Several are covered by tests in `core/tests.py` (`LegalPageTests`) so that a
code change that makes them untrue fails the test suite.

- [ ] **Data collected:** the Contact page enquiry form stores full name, email, phone country code and number,
  country of residence, property location, property type, services, frequency, preferred contact method,
  message and consent (`core/models.py`). The homepage form is not connected and sends nothing. *(tested)*
- [ ] **No analytics or advertising tools** (Google Analytics, Tag Manager, Meta Pixel, etc.). If any are added,
  the Cookies section must be rewritten and a consent mechanism is likely to be needed. *(tested)*
- [ ] **Cookies:** only Django's `csrftoken` (about one year) and `sessionid` (two weeks, set after an enquiry is
  sent). Check again if `CSRF_COOKIE_AGE` / `SESSION_COOKIE_AGE` or the session use change.
- [ ] **Google content:** Google Fonts on every page; an embedded Google Map on the Home, Our Services and Contact
  pages. *(map pages tested)*
- [ ] **No emails are sent** by the website; enquiries are read in the Django admin. If email notifications are
  added, mention the email provider under "Sharing".
- [ ] **Server logs:** the policy says the host "may" record IP address, browser and request details. Confirm what
  the chosen host logs and for how long.
- [ ] **HTTPS:** not mentioned as a security measure because the site is not deployed yet. Add it to "Information
  Security" once HTTPS is live.
- [ ] **WhatsApp:** `wa.me` links appear once `CONTACT['whatsapp_number']` is set.

## 3. Business practices the client must confirm

- [ ] Enquiry data is used only to respond, discuss, prepare proposals and coordinate approved work, and is
  **not sold or used for advertising** (both stated in the policy).
- [ ] Whether customers will receive any **marketing messages**. The policy does not mention marketing; if the
  business wants to send it, the policy and the consent wording must change first.
- [ ] Only the details needed are shared with the **people carrying out the work**.
- [ ] The business **will delete information on request** and deletes or anonymises it when no longer needed.
- [ ] Requests from people who believe a **child** sent information will lead to deletion.
- [ ] **Breach handling:** who is responsible, and how affected people and authorities are notified.
- [ ] **Property access and keys:** the Terms only say these are agreed in advance and do not claim a key-holding
  service.
- [ ] **Estimates:** "if the work turns out to be different once the property has been seen, we will discuss any
  changes with you before going ahead."
- [ ] **Precedence:** "the arrangements specifically agreed with you take priority" over the Terms.
- [ ] **Changes to the Terms** do not affect work already agreed unless the customer agrees.

## 4. For legal review (Indian legal professional)

- [ ] **DPDP Act, 2023 and DPDP Rules, 2025:** the Rules were notified in November 2025 with phased commencement;
  most Data Fiduciary obligations (notice, rights, security safeguards, breach notification) apply from about
  May 2027. The policy describes rights conditionally ("depending on which provisions are in force") and refers
  to the IT Act, 2000 and its rules in the meantime. Confirm the wording and the dates at the time of publication.
- [ ] **Notice requirements:** whether the policy (and the consent text on the enquiry form) meets the notice and
  consent requirements that apply at launch, including a contact for the grievance officer / person answering
  privacy questions.
- [ ] **Consent for Google Maps and Google Fonts:** both send visitors' IP addresses to Google, and Maps may set
  cookies. Decide whether a consent step is needed (for example a click-to-load map and self-hosted fonts, which
  would remove both from the policy).
- [ ] **International transfers** and any restrictions notified under section 16 of the DPDP Act.
- [ ] **Retention periods**, including any tax or accounting record-keeping requirements.
- [ ] **Property damage and liability:** the section is deliberately limited (reasonable care, report promptly,
  responsibility depends on the circumstances and the law, no exclusion of non-excludable liability, Consumer
  Protection Act, 2019 rights preserved). Confirm it, and whether any insurance or compensation commitment applies.
- [ ] **Scope wording:** "the agreed work covers only what is in the approved scope".
- [ ] **Contractor relationship** and how responsibility is allocated between the business and the people doing
  the work.
- [ ] **Acceptance by browsing** ("By using this website, you agree to these Terms").
- [ ] **Governing law and jurisdiction** clause, once the legal entity and contract structure are confirmed.
- [ ] **Intellectual property:** ownership of the logo and text; stock photographs are used under their licences
  (see "Image credits" in the README).

## 5. Before publishing

1. Fill in the confirmed values in `LEGAL` and `CONTACT` (`core/content.py`).
2. Apply any wording changes from the review to the two content templates.
3. Set `privacy_last_updated` and `terms_last_updated` to the publication date.
4. Run `python manage.py check --deploy`: no `core.W001` / `core.W002` warnings should remain.
5. Run `python manage.py test core`.
