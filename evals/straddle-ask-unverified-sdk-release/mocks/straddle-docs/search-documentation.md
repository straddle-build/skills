[API Reference: api.straddle.com]
{"content":[{"title":"Get a charge","url":"/api-reference#tag/charges/GET/v1/charges/{id}","pageContent":"{\"info\":{\"title\":\"Straddle API\",\"version\":\"1.0.6\"},\"paths\":{\"/v1/charges/{id}\":{\"get\":{\"summary\":\"Get a charge\",\"operationId\":\"getCharge\",\"x-codeSamples\":[{\"lang\":\"TypeScript\",\"source\":\"const charge = await client.charges.retrieve('id');\"}]}}}}"}]}

[Guide: docs.straddle.com]
Title: Lookup a charge
Link: <https://docs.straddle.com/api-reference/charges/retrieve>
Page: api-reference/charges/retrieve
Content: `GET /v1/charges/{id}` retrieves an existing charge. The required path parameter `id` is a UUID string. The response contains the charge in `data` inside a `meta` / `response_type` / `data` envelope. The `status` property on `data` gives its current status.
