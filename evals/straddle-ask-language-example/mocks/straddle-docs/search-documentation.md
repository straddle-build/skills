[SDK: @straddlecom/straddle 1.0.4]
Title: Get a charge
Link: <https://unpkg.com/@straddlecom/straddle@1.0.4/api.md>
Content: Returns a charge by its unique identifier. The response type is `ChargeResponse`.

```ts
const charge = await client.charges.retrieve('7c9e6679-7425-40de-944b-e07fc1f90ae7');
```

[SDK: @straddlecom/straddle 1.0.4]
Title: ChargeResponse and Charge
Link: <https://unpkg.com/@straddlecom/straddle@1.0.4/dist/esm/resources/charges.d.ts>
Content: `retrieve(id: string, params?: ChargeRetrieveParams | null | undefined, options?: RequestOptions): APIPromise<ChargeResponse>`. The `ChargeResponse` interface declares `data: Charge`. The `Charge` interface declares `status: PaymentStatus`.

[Guide: docs.straddle.com]
Title: Lookup a charge
Link: <https://docs.straddle.com/api-reference/charges/retrieve>
Page: api-reference/charges/retrieve
Content: `GET /v1/charges/{id}` retrieves an existing charge. The required path parameter `id` is a UUID string. The response contains the charge in `data`. The `status` property of the charge gives its current status.
