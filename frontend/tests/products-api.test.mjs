import assert from "node:assert/strict";
import test from "node:test";
import { createProductsApi, productErrorMessage } from "../src/products-api.mjs";

test("the UI client calls the public in-memory API with its record shape", async () => {
  const calls = [];
  const client = Object.fromEntries(["get", "post", "put", "delete"].map(
    (method) => [method, async (...args) => calls.push([method, ...args])]
  ));
  const api = createProductsApi(client);
  const input = { id: "0", title: " Adapter ", price: "12.50", quantity: "4", ignored: "field" };
  const body = { id: 0, title: "Adapter", price: 12.5, quantity: 4 };
  await api.list();
  await api.create(input);
  await api.update(0, input);
  await api.remove(0);
  assert.deepEqual(calls, [
    ["get", "/products"],
    ["post", "/product", body],
    ["put", "/product", body, { params: { id: 0 } }],
    ["delete", "/product", { params: { id: 0 } }],
  ]);
});

test("FastAPI validation arrays never reach React as rendered objects", () => {
  assert.equal(productErrorMessage(
    { response: { data: { detail: "Product not found" } } }, "fallback"
  ), "Product not found");
  assert.equal(productErrorMessage(
    { response: { data: { detail: [{ msg: "Not a number" }] } } }, "fallback"
  ), "fallback");
});