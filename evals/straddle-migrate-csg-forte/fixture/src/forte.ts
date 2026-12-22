const BASE = process.env.FORTE_ENV === 'production'
  ? 'https://api.forte.net/v3'
  : 'https://sandbox.forte.net/api/v3';

export const PARTNER_ORG_ID = process.env.FORTE_PARTNER_ORG_ID || 'org_300005';

export interface ForteTransactionResponse {
  transaction_id: string;
  organization_id: string;
  location_id: string;
  status: 'ready' | 'settling' | 'funded' | 'rejected' | 'unfunded' | 'declined' | 'failed' | 'voided' | 'review' | 'complete' | 'authorized' | 'settled';
  action: 'sale' | 'credit' | 'void' | 'verify';
  authorization_amount: number;
  response?: { response_type: string; response_code: string; response_desc: string };
}

export async function forteRequest<T = ForteTransactionResponse>(
  path: string,
  method: 'GET' | 'POST' | 'PUT' | 'DELETE',
  body?: unknown,
): Promise<T> {
  const credentials = Buffer.from(
    `${process.env.FORTE_API_ACCESS_ID}:${process.env.FORTE_API_SECURE_KEY}`,
  ).toString('base64');
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: {
      Authorization: `Basic ${credentials}`,
      'X-Forte-Auth-Organization-Id': PARTNER_ORG_ID,
      'Content-Type': 'application/json',
      Accept: 'application/json',
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  return res.json() as Promise<T>;
}
