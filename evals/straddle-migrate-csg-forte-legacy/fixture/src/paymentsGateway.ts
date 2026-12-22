// Legacy PaymentsGateway AGI/SOAP + Secure Web Pay + BillPay + FTP/PGP batch integration.
export const AGI_SOAP_URL = 'https://ws.paymentsgateway.net/pg/paymentsgateway.asmx';
export const SWP_CHECKOUT_URL = 'https://swp.paymentsgateway.net/swp/co/default.aspx';
export const BILLPAY_PORTAL_URL = 'https://billpay.forte.net/civicwater';
export const BATCH_FTP_HOST = 'ftp.paymentsgateway.net';

// Online autopay consent text shown in portal:
// "I authorize CivicWater via PaymentsGateway to debit my checking or savings account each billing cycle."
export const UTILITY_CONSENT =
  'I authorize CivicWater via PaymentsGateway to debit my checking or savings account each billing cycle.';

export function buildAgiEftSale(accountNumber: string, routingNumber: string, amountDollars: string, recurring: boolean) {
  return {
    pg_merchant_id: process.env.FORTE_MERCHANT_ID,
    pg_password: process.env.FORTE_AGI_PASSWORD,
    pg_transaction_type: '20', // EFT Sale (debit)
    pg_total_amount: amountDollars,
    ecom_payment_check_trn: routingNumber,
    ecom_payment_check_account: accountNumber,
    ecom_payment_check_account_type: 'C',
    ...(recurring ? { pg_schedule_frequency: '20', pg_schedule_quantity: '0' } : {}),
  };
}

export function buildAgiEftRefundCredit(accountNumber: string, routingNumber: string, amountDollars: string) {
  return {
    pg_merchant_id: process.env.FORTE_MERCHANT_ID,
    pg_password: process.env.FORTE_AGI_PASSWORD,
    pg_transaction_type: '23', // EFT Credit (disbursement / refund)
    pg_total_amount: amountDollars,
    ecom_payment_check_trn: routingNumber,
    ecom_payment_check_account: accountNumber,
    ecom_payment_check_account_type: 'C',
  };
}

export function buildAgiCardSale(amountDollars: string) {
  return {
    pg_merchant_id: process.env.FORTE_MERCHANT_ID,
    pg_password: process.env.FORTE_AGI_PASSWORD,
    pg_transaction_type: '10', // Credit Card Sale (stays on card processor)
    pg_total_amount: amountDollars,
  };
}

// Co-installed Quiltt Connector fetches bank account details for customers before batch upload.
export async function fetchQuilttAccount(accountId: string) {
  const res = await fetch(`https://api.quiltt.io/v1/accounts/${accountId}`, {
    headers: { Authorization: `Bearer ${process.env.QUILTT_API_KEY}` },
  });
  return res.json();
}

// Nightly PGP-encrypted batch file uploaded to ftp.paymentsgateway.net/ul and returns downloaded from /dl.
export function formatFtpBatchLine(customerId: string, routing: string, account: string, amountDollars: string) {
  return `${customerId},20,${routing},${account},C,${amountDollars}`;
}
