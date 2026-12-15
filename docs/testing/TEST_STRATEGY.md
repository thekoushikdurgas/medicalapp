# Test Strategy

## Test layers

### Backend unit tests
- Pricing and discount calculations.
- GST/rounding behavior from configured inputs.
- FEFO eligibility and ordering.
- State transition guards.
- Credit policy calculation.
- Permission policy functions.

### Backend integration tests
- Database constraints and migrations.
- Order placement with concurrent stock requests.
- Receipt-to-inventory posting.
- Invoice and ledger transactionality.
- Idempotent payment and order mutations.
- Supplier and chemist tenant isolation.
- POD authorization and status transition.

### Frontend tests
- Form validation and accessible labels.
- Role-based navigation (as usability only; backend remains authority).
- Loading/empty/error states.
- Cart totals presentation against API result.
- Confirmation dialogs and duplicate-submit prevention.

### Android tests
- Domain use cases and repository behavior.
- Authentication and session expiry.
- Cart and order submission.
- Offline/timeout behavior.
- Compose critical screens and accessibility semantics.

### End-to-end tests
Critical paths:
1. Chemist registration → approval → login.
2. Supplier offer → purchase order → physical receipt → accepted batch.
3. Chemist catalogue → order → FEFO allocation → pick/pack → dispatch → POD.
4. Invoice → payment/advance → ledger reconciliation.
5. Invoice return → credit note → quarantined stock.

## Mandatory negative tests

- Unapproved chemist order attempt.
- Unauthorized role mutation.
- Cross-customer and cross-supplier object access.
- Expired/quarantined batch allocation.
- Over-credit order.
- Duplicate request retry.
- Invalid state transition.
- Missing/invalid POD.
- Return quantity greater than eligible original quantity.

## Test data

Use synthetic medicines, businesses, licences and payment references. Never copy production data into test environments without an approved masking process.

## Reporting

Record command, commit, environment, pass/fail count and skipped tests. Do not claim a test passed if it was not executed.
