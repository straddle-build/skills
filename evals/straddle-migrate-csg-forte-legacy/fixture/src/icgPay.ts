// Legacy iCG Pay / iCheckGateway SOAP/REST integration (tokens migrated by CSG onto Forte in Dec 2026).
const ICG_ENDPOINT = 'https://api.icheckgateway.com/service.asmx';
export const ICG_PORTAL_URL = 'https://portal.icheckgateway.com/utility-pay';

const NOC_MATCHER = /DECLINED - Notice of Change \((\w{3}) - Change Data: (\d+)\)/;

export async function processUtilityEcheck(params: {
  amountDollars: string;
  routingNumber: string;
  accountNumber: string;
  accountType: 'Checking' | 'Savings';
  secCode: 'WEB' | 'TEL' | 'CCD';
  accountHolder: string;
}) {
  const payload = {
    APIMethod: 'ProcessCheck',
    GatewayKey: process.env.ICG_GATEWAY_KEY,
    APIToken: process.env.ICG_API_TOKEN,
    Amount: params.amountDollars,
    RoutingNumber: params.routingNumber,
    AccountNumber: params.accountNumber,
    AccountType: params.accountType,
    EntryClassCode: params.secCode,
    AccountHolder: params.accountHolder,
  };
  const res = await fetch(ICG_ENDPOINT, { method: 'POST', body: JSON.stringify(payload) });
  const raw = await res.text();
  const cols = raw.split('|');
  if (cols[0] === 'APPROVED') return { status: 'approved', confirmation: cols[7] };
  const noc = NOC_MATCHER.exec(cols[0] || '');
  if (noc) return { status: 'noc', code: noc[1], correctedData: noc[2] };
  return { status: 'declined', raw };
}
