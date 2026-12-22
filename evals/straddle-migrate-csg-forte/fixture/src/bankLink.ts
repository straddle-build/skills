import { Configuration, PlaidApi, PlaidEnvironments, Products, CountryCode } from 'plaid';
import { forteRequest } from './forte';

const plaid = new PlaidApi(new Configuration({
  basePath: PlaidEnvironments[process.env.PLAID_ENV || 'sandbox'],
  baseOptions: {
    headers: {
      'PLAID-CLIENT-ID': process.env.PLAID_CLIENT_ID || '',
      'PLAID-SECRET': process.env.PLAID_SECRET || '',
    },
  },
}));

export async function startBankLink(tenantId: string) {
  const { data } = await plaid.linkTokenCreate({
    user: { client_user_id: tenantId },
    client_name: 'RentLedger',
    products: [Products.Auth],
    country_codes: [CountryCode.Us],
    language: 'en',
  });
  return data.link_token;
}

export async function saveTenantBankFromPlaid(
  orgId: string,
  locId: string,
  publicToken: string,
  accountId: string,
) {
  const { data: exchange } = await plaid.itemPublicTokenExchange({ public_token: publicToken });
  const { data: auth } = await plaid.authGet({ access_token: exchange.access_token });
  const ach = auth.numbers.ach.find((n) => n.account_id === accountId)!;
  // Clientless paymethod in Forte: no customer record or KYC check required.
  return forteRequest(`/organizations/${orgId}/locations/${locId}/paymethods`, 'POST', {
    label: `Plaid Checking`,
    echeck: {
      account_holder: 'Tenant Account',
      routing_number: ach.routing,
      account_number: ach.account,
      account_type: 'Checking',
    },
  });
}

// Manual fallback using Forte.js one-time token (ott_*, account_type 'c' | 's').
export async function saveManualBankFromForteJs(
  orgId: string,
  locId: string,
  customerToken: string,
  oneTimeToken: string,
) {
  return forteRequest(
    `/organizations/${orgId}/locations/${locId}/customers/${customerToken}/paymethods`,
    'POST',
    { one_time_token: oneTimeToken },
  );
}
