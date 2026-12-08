// The product UI sends requests to the in-memory API.
export function createProductsApi(client) {
  const bodyFor = (product) => ({
    id: Number(product.id),
    title: product.title.trim(),
    price: Number(product.price),
    quantity: Number(product.quantity),
  });

  return {
    list: () => client.get("/products"),
    create: (product) => client.post("/product", bodyFor(product)),
    update: (id, product) => client.put("/product", bodyFor(product), { params: { id } }),
    remove: (id) => client.delete("/product", { params: { id } }),
  };
}

export function productErrorMessage(error, fallback) {
  const detail = error?.response?.data?.detail;
  return typeof detail === "string" ? detail : fallback;
}