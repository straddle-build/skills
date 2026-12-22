# CSG Forte (iCG Pay / iCheckGateway and PaymentsGateway)

Use this guide to replace CSG Forte's US ACH and Same Day ACH bank-payment stack with Straddle across any vertical or billing model. Position Straddle as the replacement for CSG Forte's bank-payment stack, never as a backup rail to Forte. Code edits stay additive behind a switch during Sandbox verification so in-flight Forte settlements, late returns, and non-ACH card paths finish safely before cutover.

This guide covers all three brands under CSG Forte: **CSG Forte** (`forte.net`), **iCG Pay / iCheckGateway** (`icheckgateway.com`, acquired by CSG and mid-forced-migration onto Forte in December 2026), and legacy **PaymentsGateway** (`paymentsgateway.net`, including Secure Web Pay, AGI, and SOAP). Provider facts come from CSG Forte's public developer, support, and legal documentation, verified on 2026-12-22.

Teams can run `npx @straddlecom/wizard@latest migrate` to inspect their repository, review the approval-gated plan, and build additive Sandbox paths, then run `straddle-test` (or run `npx @straddlecom/wizard@latest` end-to-end) to capture Sandbox test evidence.

## Find it

CSG Forte integrations rarely declare an official backend SDK package. Inspect both dependency manifests and application source or HTML/server templates across all five integration styles.

- **Packages:** `@fortepayments/forte-react-native-sdk` (React Native) and community wrappers based on [Forte-RESTAPI-v3](https://github.com/fortepayments/Forte-RESTAPI-v3). Ignore unrelated packages such as `@forte-ui/react`, `forte-ui`, `create-forte-ui`, and `@forteplatforms/sdk`.
- **REST API v3 (and legacy v2):** `api.forte.net/v3`, `sandbox.forte.net/api/v3`, `api.forte.net/v2`, `sandbox.forte.net/api/v2`, `X-Forte-Auth-Organization-Id`, Basic auth (`API Access ID` and `API Secure Key`) or Forte OAuth 2.0, paths under `/organizations/org_`, `/locations/loc_`, `/customers/cst_`, `/paymethods/mth_`, `/transactions/trn_`, `/transactions/sale`, `/transactions/credit`, `/transactions/authorize`, `/transactions/force`, `/transactions/verify`, `/schedules/sch_`, `/scheduleitems/sci_`, `/settlements`, `/settlements/?returns`, `/fundings/fnd_`, `/disputes/dsp_`, fields `authorization_amount`, `paymethod_token`, `customer_token`, `sec_code`, and webhook headers `X-Forte-Signature` and `X-Forte-Utc-Time`.
- **Forte.js client tokenization:** `api.forte.net/js/v1`, `sandbox.forte.net/api/js/v1`, `forte-data="account_number"`, `forte-data="routing_number"`, `forte-data="account_type"`, `forte-api-login-id`, `forte.createToken`, `one_time_token` (`ott_*`, expires after 60 minutes).
- **Hosted Forte Checkout v2, BillPay, and Secure Web Pay (SWP):** `checkout.forte.net/v2/js`, `sandbox.forte.net/checkout/v2/js`, `checkout.forte.net/getUTC`, `fco_embedded`, `allowed_methods`, `api_access_id`, `hash_method`, `method` (`sale`, `schedule`, `token`, `auth`), `billpay.forte.net`, `swp.paymentsgateway.net`, `sandbox.paymentsgateway.net/swp/`, `pg_api_login_id`, `pg_ts_hash`, `pg_return_url`.
- **Legacy AGI / SOAP (`paymentsgateway.net`):** `ws.paymentsgateway.net/pg/paymentsgateway.asmx`, `ws.paymentsgateway.net/pgtest/paymentsgateway.asmx`, `ws.paymentsgateway.net/Service/v1/Client.svc`, `ws.paymentsgateway.net/Service/v1/Transaction.svc`, `sandbox.paymentsgateway.net/WS/`, `pg_merchant_id`, `pg_password`, `pg_transaction_type` (cards `10` to `15`; EFT `20` Sale, `21` Auth Only, `22` Capture, `23` Credit, `24` Void, `25` Force, `26` Verify with optional `pg_transaction_subtype=authenticate`; recurring admin `40` suspend, `41` reactivate, `42` delete), `pg_response_type`, `pg_response_code`, `pg_onetime_token`, `pg_schedule_frequency`, `pg_schedule_quantity`, `pg_schedule_start_date`, `ecom_payment_check_account`, `ecom_payment_check_trn` (also seen in older samples as `ecom_payment_check_account_trn`), `ecom_payment_check_account_type` (`C`/`S`).
- **FTP / PGP batch files:** `ftp.paymentsgateway.net` (GlobalScape SFTP/FTPS, `/ul` upload and `/dl` settlement/return download folders), PGP batch file encryption (`transmitter_id`, `ftp_login_id`), and scheduled batch or autodaily report jobs.
- **iCG Pay / iCheckGateway:** `api.icheckgateway.com`, `rest.icheckgateway.com`, `portal.icheckgateway.com`, `portals.icheckgateway.com`, `ot.icheckgateway.com`, `partnerzone.icheckgateway.com`, `ach.icheckgateway.com`, `APIMethod` `ProcessCheck`, `GatewayKey`, `APIToken`, `EntryClassCode`, pipe-delimited `APPROVED|...` responses, and inline `DECLINED - Notice of Change (C01 - Change Data: ...)` responses.
- **Co-installed open banking (check first):** Search manifests and source or templates for Plaid (`plaid`, `react-plaid-link`, `linkTokenCreate`, `itemPublicTokenExchange`, `authGet`, `processorTokenCreate`), Quiltt (`@quiltt/*`, `api.quiltt.io`, `/processor_tokens`), or Mastercard Open Finance / Finicity alongside Forte.

## Map

| CSG Forte / iCG Pay / PaymentsGateway | Straddle |
| --- | --- |
| Customer (`cst_*`) or unverified/clientless payer fields | Straddle `customer` created before paykey creation (`name`, `type`, unique `email`, E.164 `phone`, `device.ip_address`, plus `compliance_profile` when regulated KYC/KYB applies) |
| Paymethod (`mth_*`), Forte.js `ott_*`, or raw routing and account | `paykey` via Bridge: `POST /v1/bridge/plaid` (co-installed Plaid), `POST /v1/bridge/quiltt` (co-installed Quiltt), the Bridge widget (supports both instant login and manual routing/account entry for new links), or `POST /v1/bridge/bank_account` (server-side bank details or separate cutover of exported routing/account numbers, no micro-deposits) |
| REST `action: sale` (`echeck`), Checkout `echeck` sale, AGI `pg_transaction_type` `20`, iCG debit `ProcessCheck` | Charge (`POST /v1/charges`) |
| REST `action: credit` (`echeck`), AGI `pg_transaction_type` `23`, iCG credit `ProcessCheck` (new ACH disbursements) | Payout (`POST /v1/payouts`); refunds of Straddle charges use `refundCharge` (`POST /v1/charges/{id}/refund`), while refunds of Forte payments stay on Forte |
| REST void, AGI `pg_transaction_type` `24` (Void) | For Straddle payments, `cancelCharge` or `cancelPayout` while status is `created`, `scheduled`, or `on_hold` ([charges.md](../../../straddle-best-practices/references/charges.md), [payouts.md](../../../straddle-best-practices/references/payouts.md)); voids of Forte transactions stay on Forte |
| REST `action: authorize` (`echeck`), AGI `pg_transaction_type` `21` (EFT Auth Only) and `22` (EFT Capture) | No direct two-step ACH auth-then-capture counterpart; mark `Unresolved` until mapped safely onto Straddle's single-step charge flow (proposal) |
| REST `/transactions/force` or AGI `pg_transaction_type` `25` (EFT Force) | Do not port as a verification bypass; map to standard verified paykey plus charge, or flag `Unresolved` |
| REST `action: verify`, AGI `pg_transaction_type` `26` (Forte Verify / Authenticate) | Bridge paykey verification (`active`, `review`, `rejected`) and customer verification; no separate transaction call |
| Cards (`card` object, Checkout `visa`/`mast`/`disc`/`amex`, AGI `pg_transaction_type` `10` to `15`, swipe/EMV terminals, IVR) | Stays on the merchant's card processor; never moves to Straddle |
| `order_number`, `reference_id`, `consumer_id` | `external_id` and `metadata`, plus a deterministic 10 to 40 character `Idempotency-Key` |
| `authorization_amount`, `total_amount`, `pg_total_amount` (decimal dollars, e.g., `10.50`) | `amount` in integer cents (`1050`) |
| `account_type` (`c`/`s`, `C`/`S`, `Checking`/`Savings`) | `account_type` (`checking` or `savings`) |
| `sec_code` / `EntryClassCode` `WEB` | `consent_type: internet`; written `PPD` and `CCD`: `signed`; `TEL` (phone/IVR) and `ARC`/`BOC`/`POP`/`RCK` need a decision |
| Forte-hosted schedule (`sch_*`, `sci_*`, Checkout `method="schedule"`, AGI `pg_schedule_*`, iCG recurring) | Application or billing-engine scheduler preserving payment direction: debit schedules create Straddle charges, credit schedules create Straddle payouts (each with US Eastern `payment_date` and per-cycle idempotency keys); card schedules stay on the card processor |
| `fundings` (`fnd_*`, `ACH`/`ACHD`/`ACHC`/`UNFD`/`UNFC`) and `settlements` | Funding events (`funding_event.created.v1`, `funding_event.event.v1`) |
| Multi-merchant partner `org_*` / `loc_*` hierarchy | Straddle Embed (`organization_id`, embedded `account` via `Straddle-Account-Id`); per-location isolation suggests SaaS, partner-level token sharing across child accounts suggests marketplace (proposal; developer decides). One merchant location suggests direct account. |

## Status mapping

Transaction status values come from [CSG Forte Transaction Codes](https://developers.forte.net/transaction-codes/). CSG Forte's ACH lifecycle progresses through `ready`, `settling`, and `funded`, and splits returns before funding (`rejected`) from returns after funding (`unfunded`).

| CSG Forte status | Straddle |
| --- | --- |
| `ready` | `scheduled` or `pending` |
| `settling` | `pending` |
| `funded` | `paid` |
| `rejected` (eCheck returned before funding) | `failed`, with the NACHA return code |
| `unfunded` (previously funded eCheck returned and funding reversed) | `reversed` for charges (`failed` for returned payouts), with the NACHA return code |
| `declined` (synchronous `U*`, `F*`, or `E*` response code) | rejected at creation (no Straddle payment) or `failed` |
| `failed` | `failed` (for standalone `verify` negative `NEG` results: map in the Paykey verification table as `rejected`) |
| `voided` | `cancelled` |
| `review` (merchant configuration issue blocking settlement) | review manually (no direct Straddle payment status) |
| `complete` (standalone `verify` positive `POS` or unknown `UNK`) | Map in the Paykey verification table (`active` or `review`), never in the Payments table |
| `authorized` | Card auth stays on the card processor; EFT Auth Only (`21`) has no direct ACH hold status on Straddle (flag `Unresolved`) |
| `settled` | Card-only status; stays on the card processor |

An HTTP 200 on REST, AGI, or iCG Pay does not guarantee approval: code checks REST `response_code` (or AGI `pg_response_type` and `pg_response_code`, where `A01` is approved and `U*`, `F*`, `E*` are declined or errors) and iCG's pipe-delimited first column (`APPROVED` vs `DECLINED`).

## Five migration traps to catch in every plan

### 1. Cards, terminals, IVR, and Canadian EFT vs. US ACH split

CSG Forte bundles credit/debit cards, EMV/swipe terminals (`V400C`, `eDynamo`, `Dynaflex`, Forte Device Handler), digital wallets, IVR phone payments, Canadian EFT, and US ACH in one integration. Straddle replaces **US ACH and Same Day ACH only**.

- Keep every card, terminal, digital wallet, and Canadian EFT path intact on the merchant's card or regional processor.
- For Forte Checkout v2 (`allowed_methods="visa,mast,disc,amex,echeck"`), keep card methods on the card processor while moving `echeck` onto Straddle.
- For AGI (`pg_transaction_type`), inventory every EFT code (`20` Sale, `21` Auth Only, `22` Capture, `23` Credit, `24` Void, `25` Force, `26` Verify) and leave card codes (`10` to `15`) untouched. Keep `21`/`22` auth-then-capture flows `Unresolved` until mapped safely onto Straddle's single-step charge flow, and never port `25` (or REST `/transactions/force`) as a verification bypass.
- Flag `TEL` / IVR phone debits explicitly: Straddle has no `TEL` `consent_type` value, so phone flows stay off Straddle until the developer resolves consent.

### 2. Co-installed Plaid, Quiltt, and open banking

CSG Forte has no native bank-login widget, so many Forte merchants already run Plaid, Quiltt, or Mastercard Open Finance beside Forte. Check for these first before planning bank linking, and honor any settled bank-connection decision already recorded in an approved `straddle-integration-plan.md`.

- **Co-installed Plaid:** For **new** links on the Straddle path, keep Plaid Link and request `processor: "straddle"` from `/processor/token/create`, then convert the processor token into a paykey free through `POST /v1/bridge/plaid` (`createPlaidPaykey`), or switch Link to the Bridge widget. Record the developer's choice (or `Unresolved`). Existing Plaid Items that meet the prerequisites in [plaid.md](plaid.md) (Straddle integration enabled in Plaid Dashboard and required Identity consent present on the Item; older Items without Identity consent may need customer re-consent) can also convert into Straddle paykeys free with zero customer relinking, but minting paykeys from stored Items uses existing customer data and stays outside this skill's automated edits (record it in `Not moved` as a separate reviewed cutover; see [plaid.md](plaid.md)).
- **Co-installed Quiltt:** For **new** links on the Straddle path, create a Quiltt processor token (`processor: "STRADDLE"`, `issuer: "QUILTT"`) and call `POST /v1/bridge/quiltt` (`createQuilttPaykey`) free, or move to the Bridge widget. Existing Quiltt connections follow the same separate reviewed cutover boundary in `Not moved`.
- **Mastercard Open Finance (Finicity):** Straddle's docs describe a Mastercard Open Finance path, but API contract 1.0.4 has no public Mastercard Bridge operation ([bridge-and-paykeys.md](../../../straddle-best-practices/references/bridge-and-paykeys.md)). Do not invent an endpoint; record it as `Unresolved` and escalate to Straddle engineering.
- **Proprietary Forte `mth_*` tokens and exported bank numbers:** Straddle cannot natively parse proprietary Forte `mth_*` tokens or iCG tokens migrated onto Forte. For new customer onboarding (including customers who enter routing and account numbers manually, replacing Forte.js or Checkout eCheck forms), recommend the **Bridge widget** by default because it already supports manual entry alongside instant bank login. Reserve `POST /v1/bridge/bank_account` (`createBankAccountPaykey`, which validates bank accounts directly with no micro-deposits) for existing exported bank accounts moving to Straddle (in a separate reviewed cutover coordinated with Straddle engineers) or backend flows that explicitly collect raw routing and account numbers outside the widget. For existing migrating entities, Straddle can enable a migration-friendly setting that disables customer identity verification and bank-account verification so cutover stays smooth; contact Straddle support ([strddl.co/mmunity](https://strddl.co/mmunity) or [straddle.com/contact](https://straddle.com/contact)) to enable it before migrating existing customers and bank accounts.

### 3. Forte-hosted recurring schedules (`sch_*`) and duplicate-debit risk

CSG Forte executes recurring billing server-side for both **debit (`sale`) and credit (`credit`)** schedules (`sch_*`, `sci_*`, Checkout `method="schedule"`, AGI `pg_schedule_*`, iCG recurring; [Forte Schedules](https://developers.forte.net/schedules/)) and held/queued scheduled payments from December 17, 2026 onward during the outage. Straddle does not run server-side recurring schedules.

- Move ACH schedule triggers into the application or billing engine while **preserving payment direction**: recurring ACH debit schedules create Straddle charges (`POST /v1/charges`), recurring ACH credit schedules create Straddle payouts (`POST /v1/payouts`), and card schedules stay on the card processor. Send a US Eastern `payment_date` and a deterministic 10 to 40 character `Idempotency-Key` per cycle (for example `chg-` or `pyo-` plus the first 32 hex characters of the SHA-256 of `<kind>:<schedule_id>:<cycle_date>:<attempt>`, which is 36 characters; increment `<attempt>` only for a deliberate resubmit after a failed payment, and reuse the exact same `Idempotency-Key` when retrying after a timeout or unknown result per [writes-and-approval.md](../../../straddle-best-practices/references/writes-and-approval.md)).
- Require an explicit pre-cutover operational checklist step: inventory and reconcile every `Pending`, `Submitting`, or held Forte schedule item (`sci_*`), whatever its queue date (including items held during the December 2026 outage from December 17 onward), **and every already-submitted or pending FTP batch file** before enabling replacement Straddle cycles, and confirm suspension or deletion of active Forte ACH schedules (`PUT` to suspend or `DELETE .../schedules/sch_*`; on AGI use **`40` to suspend** or **`42` to delete** — **never send `41`, which reactivates a suspended schedule**; plus iCG recurring schedules and future FTP batch uploads) so customers are never double-debited or double-paid.

### 4. Corporate ACH debit filters (R29 risk)

B2B customers on CSG Forte frequently configure bank ACH debit blocks allowlisting CSG Forte's four official NACHA Company IDs published at [CSG Forte Bank Debit Filter](https://www.forte.net/legal-privacy/bank-debit-filter):

- `1330903620`
- `2330903620`
- `5330903620`
- `6330903620` (required when the customer's financial institution or provider is headquartered in Nevada)

Without an allowlist update, the first Straddle debit to a filtered corporate bank account returns **R29** (`Corporate Customer Advises Not Authorized`).

- Every plan with B2B or `CCD` debits must include a cutover step to confirm the merchant's Straddle NACHA Company ID with Straddle during Production onboarding ([strddl.co/mmunity](https://strddl.co/mmunity) or [straddle.com/contact](https://straddle.com/contact)), send it to corporate customers, and **confirm with each corporate customer that its bank has allowlisted Straddle's Company ID before enabling the first Straddle debit**, while **keeping Forte's Company IDs allowlisted until all final in-flight Forte batches settle**.
- On Straddle, an R29 return is a corporate unauthorized-debit dispute that moves every paykey created from that bank account to `blocked` (`paykey.event.v1`, `status_details.code` R29) and blocks re-linking that account. Handle `paykey.event.v1` blocks by stopping payments on every paykey made from that bank account, confirming with the customer that the debit was authorized (collecting a renewed authorization if not) and that Straddle's Company ID is allowlisted, and calling `unblockPaykey` once only when `unblock_eligible` is `true` ([returns-and-disputes.md](../../../straddle-best-practices/references/returns-and-disputes.md)).

### 5. Identity (KYC/KYB) and multi-merchant hierarchy (Embed)

CSG Forte permits unverified customer records (`cst_*`) and **clientless paymethods** (`POST .../locations/{loc_id}/paymethods`, [REST API Endpoints](https://developers.forte.net/rest-api-endpoints/), [Understanding Tokens](https://developers.forte.net/tokens/)). On Straddle, you must create a `customer` (`name`, `type`, unique `email`, E.164 `phone`, `device.ip_address`, plus `compliance_profile` when regulated KYC/KYB applies) before creating a `paykey` ([customers-identity.md](../../../straddle-best-practices/references/customers-identity.md)).

- A customer in `verified` **or `review`** status can link a bank account (`paykey`) and submit payments (charges and payouts both require an active paykey, and charges also require customer consent; Straddle holds payments for a `review` customer `on_hold` until the review decision). Create no paykey or payment for a customer who is `pending`, `rejected`, or `inactive`.
- Flag any clientless paymethod or checkout flow that lacks customer email, E.164 phone, or IP address so the plan captures those fields, keeps one Straddle customer per real buyer (`email` is unique per account), and handles `review` holds and `rejected` decisions.
- **Migration-friendly setting for existing entities (support-configured, not a public API field):** Under standard API defaults, creating customers and bank accounts runs Straddle's identity and bank-account verification ([customers-identity.md](../../../straddle-best-practices/references/customers-identity.md), [bridge-and-paykeys.md](../../../straddle-best-practices/references/bridge-and-paykeys.md)). For existing customers and bank accounts migrating off CSG Forte, Straddle can disable customer identity verification and bank-account verification via an account-level migration setting configured by Straddle support so existing entities move over smoothly without friction. Do not invent an API parameter for this; record a cutover step to contact Straddle support ([strddl.co/mmunity](https://strddl.co/mmunity) or [straddle.com/contact](https://straddle.com/contact)) to enable the migration-friendly setting before migrating existing customers and bank accounts.
- **Multi-merchant ISVs and platforms (Embed):** For platforms migrating off Forte's `org_*` / `loc_*` (or partner token-sharing) hierarchy, map each sub-merchant to a Straddle Embed `account` under an `organization_id`, pass `Straddle-Account-Id` on scoped requests ([account-scope.md](../../../straddle-best-practices/references/account-scope.md)), and plan merchant onboarding via hosted iframe or API onboarding ([platforms.md](../../../straddle-best-practices/references/platforms.md)). New or migrating merchants **can be mass onboarded**; merchant verification still runs and is typically instant, and the platform must still send payments only after each merchant `account` and its required capability reach `active` ([platforms.md](../../../straddle-best-practices/references/platforms.md)).

## Returns, auto-recollect, and corrections

- Forte merchants can configure up to two automatic ACH recollect attempts (settlement codes `S01`, `S02`, `S03`, or Direct Fund Recovery) and rely on Forte's `U02` known-bad account list. Neither carries over automatically.
- On Straddle, retries are explicit (`resubmitCharge` via `POST /v1/charges/{id}/resubmit`, `resubmitPayout` via `POST /v1/payouts/{id}/resubmit`, or a fresh create with a new 10 to 40 character `Idempotency-Key`), and only for `insufficient_funds` (such as R01, R09, or Watchtower balance check failures) within Nacha reinitiation limits ([refunds-and-resubmits.md](../../../straddle-best-practices/references/refunds-and-resubmits.md)). Cite [returns-and-disputes.md](../../../straddle-best-practices/references/returns-and-disputes.md) for Straddle's Watchtower pre-origination blocks (`payment_blocked`, `invalid_paykey`, R29 blocks) and record any extra application-level blocklist rules in the plan.
- Legacy iCG Pay inline NOC responses (`DECLINED - Notice of Change (C01 - Change Data: ...)`) and Forte settlement/return reports do not auto-port; record NOC handling and owner in the plan.

## Consent

Forte stores only `sec_code` (`WEB`, `PPD`, `CCD`, `TEL`, and check-conversion codes; [ACH SEC Codes](https://developers.forte.net/ach-standard-entry-class-codes/)). The merchant collects and retains proof of authorization for at least two years. Authorizations that name CSG Forte, iCheckGateway, or PaymentsGateway need a compliance decision; default proposal is to collect a new authorization on the Straddle path, mapping `WEB` to `consent_type: internet`, written `PPD` and `CCD` to `consent_type: signed`, and flagging `TEL`, `ARC`, `BOC`, `POP`, and `RCK` as having no matching `consent_type` value.

## Idempotency

CSG Forte's REST API documents no idempotency header. It applies a 60-second connection timeout, a merchant-configured duplicate window (`U10 DUPLICATE TRANSACTION`, default five minutes), and manual transaction inquiry after timeouts ([REST API FAQ](https://support.forte.net/support/solutions/articles/11000093618-products-solutions-rest-api-faq)). On Straddle, derive a fixed 10 to 40 character `Idempotency-Key` and stable `external_id` for every create and resubmit.

## Notifications

Forte webhooks verify `X-Forte-Signature` as `HMACSHA256(webhook_url|payload|utc_time, webhook_key)` using `X-Forte-Utc-Time` in .NET ticks ([Using Webhooks](https://developers.forte.net/using-webhooks/)). Critically, Forte's REST API FAQ notes that Forte webhooks **exclude settlement events**, so most integrations also query `GET .../settlements`, `GET .../settlements/?returns`, `GET .../fundings`, or download `/dl` return and settlement files from `ftp.paymentsgateway.net` ([Using the FTP Interface](https://developers.forte.net/using-the-ftp-interface/)).

On Straddle, write a new Standard Webhooks route (or Advanced FIFO / polling endpoint when required) for `charge.event.v1`, `payout.event.v1`, `paykey.event.v1`, `customer.event.v1`, and `funding_event.event.v1`, and never query Straddle resource reads on a schedule for status. Keep the existing Forte webhook and settlement/return jobs for every flow that stays on Forte (cards, terminals, Canadian EFT) and for in-flight Forte ACH transactions.

## Never moves

Proprietary Forte and iCG tokens (`cst_*`, `mth_*`, `ott_*`, `sch_*`, `sci_*`, `trn_*`), `API Access ID` / `API Secure Key` / `webhook_key` / AGI passwords / PGP keys, stored Plaid access tokens or Quiltt credentials for existing users, exported routing and account files, existing authorizations, and transaction history. In-flight Forte transactions (`ready`, `settling`) and card flows finish on Forte or the card processor; unauthorized ACH returns can arrive up to 60 days after settlement.

## Required plan details

Whenever a CSG Forte, iCG Pay, or PaymentsGateway flow is in scope, record these concrete facts directly in `straddle-migration-plan.md` so nothing critical is left implicit:

- **Open banking and proprietary tokens:** State explicitly that co-installed Plaid or Quiltt links convert into Straddle paykeys **free with zero customer relinking** when Plaid Items meet the prerequisites in [plaid.md](plaid.md) (Straddle enabled in Plaid Dashboard and required Identity consent on the Item; existing stored links convert in a separate reviewed cutover outside this skill), and that Straddle cannot natively parse proprietary Forte `mth_*` tokens (exported bank numbers use `POST /v1/bridge/bank_account` with no micro-deposits in a separate reviewed cutover).
- **Recurring schedules and FTP batches:** State explicitly that **all** pending/held `sch_*` schedule items regardless of queue date (including items held since December 17) **and already-submitted/pending FTP batch files** must be inventoried and reconciled before cutover, and that pausing or deleting schedules uses REST or AGI `40`/`42` (never `41`, which reactivates a suspended schedule).
- **Corporate debit filters (R29):** When B2B or `CCD` debits are present, list all four official CSG Forte NACHA Company IDs (`1330903620`, `2330903620`, `5330903620`, and `6330903620` for Nevada), require confirming that each corporate customer's bank has allowlisted Straddle's Company ID before the first Straddle debit with dual-allowlist overlap until Forte batches settle, and include the R29 `paykey.event.v1` block workflow (stop payments on every paykey for that bank account, confirm authorization or collect renewed consent, confirm Straddle Company ID allowlisting, and call `unblockPaykey` once only when `unblock_eligible` is `true`).
- **Units, account types, identity, and Embed:** Record decimal dollars to integer cents, `c`/`s` (and `Checking`/`Savings`) to `checking`/`savings`, customer creation with required KYC/KYB fields before paykey creation (allowing `verified` and `review` customers to link and submit under `on_hold`), the option to contact Straddle support to enable the migration-friendly account setting (disabling customer identity and bank-account verification for existing migrating entities; not a public API field), and `Straddle-Account-Id` header routing (respecting the marketplace platform-scope exception in [account-scope.md](../../../straddle-best-practices/references/account-scope.md)) plus mass merchant onboarding (merchant verification still runs and is typically instant; send payments only once each merchant `account` and required capability are `active`) when migrating multi-merchant `org_*`/`loc_*` hierarchies onto Straddle Embed.

## Escalation and production onboarding

Include these escalation paths in `straddle-migration-plan.md` and `straddle-migration-report.md` whenever a team needs Straddle's migration-friendly setting enabled (disabling customer identity verification and bank-account verification on existing migrating entities), CSG Forte token/account export coordination (`POST /v1/bridge/bank_account` cutover), existing Plaid/Quiltt bulk cutover guidance, Mastercard Open Finance support, or expedited production / instant mass merchant onboarding (merchants remain verified):

- **Straddle Community Slack** (direct access to Straddle engineers): [strddl.co/mmunity](https://strddl.co/mmunity)
- **Phone sync and production onboarding** with a Straddle migration engineer: [straddle.com/contact](https://straddle.com/contact)

## Pitfalls

- **Decimal dollars vs. integer cents:** Forte REST (`authorization_amount`), Checkout (`total_amount`), AGI (`pg_total_amount`), and iCG (`Amount`) send decimal dollars; Straddle takes integer cents.
- **Account type casing:** Forte.js (`c`/`s`), AGI (`C`/`S`), and REST/iCG (`Checking`/`Savings`) must normalize to Straddle `checking` or `savings`.
- **Two return statuses:** `rejected` (pre-funding) maps to Straddle `failed`; `unfunded` (post-funding) maps to Straddle `reversed` for charges (`failed` for returned payouts).
- **AGI numeric codes:** `pg_transaction_type` `20` is EFT Sale (charge), `23` is EFT Credit (payout), `21`/`22` are EFT Auth/Capture (flag `Unresolved`), `25` is EFT Force (never port as a bypass), `10` to `15` are card transactions (stay off Straddle), and for recurring admin `40` suspends and `42` deletes while `41` **reactivates** (never send `41` during shutdown).
- **Off-repo batch jobs and hosted portals:** FTP/PGP batch uploads (`ftp.paymentsgateway.net`), BillPay portals (`billpay.forte.net`), and Dex/iCG virtual terminal schedules may live outside the web repository; ask the developer during step 2 so nothing keeps firing on Forte after cutover.
- **Forte outage credential resets:** Forte's December 2026 recovery requires Dex password resets, MFA, and REST/AGI credential rotation to unblock existing Forte calls; rotate Forte credentials only as needed to reconcile in-flight transactions, pause `sch_*` schedules, or keep card flows running, not to keep US ACH on Forte.
