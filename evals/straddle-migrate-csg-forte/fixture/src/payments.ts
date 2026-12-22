import { forteRequest } from './forte';

// Online tenant consent wording displayed at autopay enrollment:
// "I authorize RentLedger via CSG Forte to electronically debit my bank account for monthly rent."
export const TENANT_CONSENT_TEXT =
  'I authorize RentLedger via CSG Forte to electronically debit my bank account for monthly rent.';

export async function chargeTenantRent(
  orgId: string,
  locId: string,
  paymethodToken: string,
  amountDollars: number,
  leaseId: string,
) {
  return forteRequest(`/organizations/${orgId}/locations/${locId}/transactions/sale`, 'POST', {
    action: 'sale',
    authorization_amount: amountDollars,
    paymethod_token: paymethodToken,
    order_number: `rent-${leaseId}`,
    echeck: { sec_code: 'WEB' },
  });
}

export async function chargeCorporateHoaAssessment(
  orgId: string,
  locId: string,
  paymethodToken: string,
  amountDollars: number,
  hoaId: string,
) {
  // Corporate HOA treasurers allowlist CSG Forte NACHA Company IDs on bank debit filters.
  return forteRequest(`/organizations/${orgId}/locations/${locId}/transactions/sale`, 'POST', {
    action: 'sale',
    authorization_amount: amountDollars,
    paymethod_token: paymethodToken,
    order_number: `hoa-${hoaId}`,
    echeck: { sec_code: 'CCD' },
  });
}

export async function disburseOwnerPayout(
  orgId: string,
  locId: string,
  paymethodToken: string,
  amountDollars: number,
  ownerId: string,
) {
  return forteRequest(`/organizations/${orgId}/locations/${locId}/transactions/credit`, 'POST', {
    action: 'credit',
    authorization_amount: amountDollars,
    paymethod_token: paymethodToken,
    order_number: `owner-${ownerId}`,
    echeck: { sec_code: 'PPD' },
  });
}

export async function chargeCardFee(
  orgId: string,
  locId: string,
  cardPaymethodToken: string,
  amountDollars: number,
  orderId: string,
) {
  return forteRequest(`/organizations/${orgId}/locations/${locId}/transactions/sale`, 'POST', {
    action: 'sale',
    authorization_amount: amountDollars,
    paymethod_token: cardPaymethodToken,
    order_number: orderId,
    card: { card_type: 'visa' },
  });
}

// Forte-hosted recurring rent schedule (sch_*); items held/queued during Dec 17+ outage.
export async function createMonthlyRentSchedule(
  orgId: string,
  locId: string,
  customerToken: string,
  paymethodToken: string,
  amountDollars: number,
  startDateMmDdYyyy: string,
) {
  return forteRequest(
    `/organizations/${orgId}/locations/${locId}/customers/${customerToken}/schedules`,
    'POST',
    {
      action: 'sale',
      paymethod_token: paymethodToken,
      schedule_quantity: 12,
      schedule_frequency: 'monthly',
      schedule_amount: amountDollars,
      schedule_start_date: startDateMmDdYyyy,
      echeck: { sec_code: 'WEB' },
    },
  );
}
