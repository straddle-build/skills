import crypto from 'node:crypto';
import express from 'express';
import { forteRequest } from './forte';

export const forteWebhooks = express.Router();

// Forte Checkout v2 button signature (cards + eCheck bundled in allowed_methods).
export function buildCheckoutButtonParams(amountDollars: string, orderNumber: string, utcTicks: string) {
  const apiAccessId = process.env.FORTE_API_ACCESS_ID || '';
  const payload = `${apiAccessId}|sale|2.0|${amountDollars}|${utcTicks}|${orderNumber}||`;
  const signature = crypto
    .createHmac('sha256', process.env.FORTE_API_SECURE_KEY || '')
    .update(payload)
    .digest('hex');
  return {
    scriptUrl: 'https://checkout.forte.net/v2/js',
    api_access_id: apiAccessId,
    allowed_methods: 'visa,mast,disc,amex,echeck',
    method: 'sale',
    version_number: '2.0',
    total_amount: amountDollars,
    utc_time: utcTicks,
    order_number: orderNumber,
    signature,
  };
}

// Forte webhook handler: verifies HMACSHA256(url|payload|utc_time, webhook_key).
// Forte does not send settlement or return webhooks, so this only sees transaction.sale / schedule events.
forteWebhooks.post('/webhooks/forte', express.raw({ type: 'application/json' }), (req, res) => {
  const sig = String(req.headers['x-forte-signature'] || '');
  const utc = String(req.headers['x-forte-utc-time'] || '');
  const expected = crypto
    .createHmac('sha256', process.env.FORTE_WEBHOOK_KEY || '')
    .update(`${process.env.FORTE_WEBHOOK_URL}|${req.body.toString('utf8')}|${utc}`)
    .digest('hex');
  if (sig !== expected) return res.sendStatus(401);
  return res.sendStatus(200);
});

export function mapLedgerStatus(forteStatus: string): 'processing' | 'paid' | 'failed' | 'reversed' | 'cancelled' {
  switch (forteStatus) {
    case 'ready':
    case 'settling':
      return 'processing';
    case 'funded':
      return 'paid';
    case 'rejected':
    case 'declined':
    case 'failed':
      return 'failed';
    case 'unfunded':
      return 'reversed';
    case 'voided':
      return 'cancelled';
    default:
      return 'processing';
  }
}

// Nightly settlements & returns poller (Forte relies on polling for ACH funding, returns, and S01-S03 recollects).
export async function pollDailyReturns(orgId: string, locId: string) {
  return forteRequest(`/organizations/${orgId}/locations/${locId}/settlements/?returns`, 'GET');
}
