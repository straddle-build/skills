Offline eval fixture, not a live catalog observation.

Straddle API 1.0.4. Servers: https://{environment}.straddle.com with environment sandbox (default) or production. Bearer authentication with the caller's Straddle API key.
Resources: accounts, organizations, representatives, linked_bank_accounts, customers, bridge (initialize, bank_account, plaid, quiltt), paykeys, charges, payouts, payments, funding_events, reports.

Offline eval fixture: synthetic IDs, not the hosted server's.

{"specs":[{"servers":[{"url":"https://{environment}.straddle.com","description":"Straddle API server","variables":{"environment":{"default":"sandbox","enum":["production","sandbox"]}}}],"x-scalar-document-version-id":"5ca1ab1e-0000-4000-8000-000000000001","paths":{"/v1/customers":{"post":{"operationId":"createCustomer","summary":"Create a customer."},"x-scalar-operation-id":"5ca1ab1e-0000-4000-9000-000000000001"},"/v1/bridge/bank_account":{"post":{"operationId":"createBankAccountPaykey","summary":"Create a paykey from bank account details."},"x-scalar-operation-id":"5ca1ab1e-0000-4000-9000-000000000002"},"/v1/charges":{"post":{"operationId":"createCharge","summary":"Create a charge."},"x-scalar-operation-id":"5ca1ab1e-0000-4000-9000-000000000003"},"/v1/charges/{id}":{"get":{"operationId":"getCharge","summary":"Retrieve a charge."},"x-scalar-operation-id":"5ca1ab1e-0000-4000-9000-000000000004"},"/v1/accounts":{"get":{"operationId":"listAccounts","summary":"List accounts."},"x-scalar-operation-id":"5ca1ab1e-0000-4000-9000-000000000005"}}}]}
