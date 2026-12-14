import React, { act } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";

jest.mock("axios", () => ({
  create: () => ({
    get: (...args) => mockList(...args),
    delete: (...args) => mockRemove(...args),
  }),
}));

const mockCatalog = [];
const mockList = jest.fn();
const mockRemove = jest.fn();
const fixture = [
  { id: 1, title: "Zebra stand", price: 10, quantity: 2 },
  { id: 2, title: "Adapter", price: 20, quantity: 3 },
];

beforeEach(() => {
  mockList.mockReset().mockImplementation(async () => ({ data: [...mockCatalog] }));
  mockCatalog.splice(0, mockCatalog.length, ...fixture);
  mockRemove.mockReset();
  mockRemove.mockImplementation(async (_url, { params: { id } }) => {
    const index = mockCatalog.findIndex((product) => product.id === id);
    if (index !== -1) mockCatalog.splice(index, 1);
  });
});

test("sort controls expose only the active direction and reorder product rows", async () => {
  const previousActEnvironment = globalThis.IS_REACT_ACT_ENVIRONMENT;
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  const container = document.createElement("div");
  document.body.append(container);
  const root = createRoot(container);
  const headers = () => Array.from(container.querySelectorAll("th[aria-sort]"));
  const rowIds = () => Array.from(container.querySelectorAll("tbody tr td:first-child"), ({ textContent }) => textContent);

  try {
    await act(async () => { root.render(<App />); });
    const productRegion = container.querySelector('[role="region"]');
    expect(productRegion.tabIndex).toBe(0);
    expect(container.querySelector(`#${productRegion.getAttribute("aria-labelledby")}`).textContent).toBe("Products");
    expect(productRegion.querySelector("table")).not.toBeNull();
    const buttons = productRegion.querySelectorAll("th button");
    expect(buttons).toHaveLength(4);
    expect(Array.from(buttons, (button) => button.type)).toEqual(Array(4).fill("button"));
    expect(headers()).toHaveLength(1);
    expect(headers()[0]).toBe(buttons[0].closest("th"));
    expect(headers()[0].getAttribute("aria-sort")).toBe("ascending");
    expect(rowIds()).toEqual(["1", "2"]);

    buttons[1].focus();
    act(() => buttons[1].click());
    expect(document.activeElement).toBe(buttons[1]);
    expect(headers()).toHaveLength(1);
    expect(headers()[0]).toBe(buttons[1].closest("th"));
    expect(headers()[0].getAttribute("aria-sort")).toBe("ascending");
    expect(rowIds()).toEqual(["2", "1"]);

    act(() => buttons[1].click());
    expect(headers()[0].getAttribute("aria-sort")).toBe("descending");
    expect(rowIds()).toEqual(["1", "2"]);
  } finally {
    act(() => root.unmount());
    container.remove();
    globalThis.IS_REACT_ACT_ENVIRONMENT = previousActEnvironment;
  }
});

test("catalog fields have visible associated labels", async () => {
  const previousActEnvironment = globalThis.IS_REACT_ACT_ENVIRONMENT;
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  const container = document.createElement("div");
  document.body.append(container);
  const root = createRoot(container);

  try {
    await act(async () => { root.render(<App />); });
    const fields = Array.from(container.querySelectorAll(".search input, .product-form input"));
    expect(fields).toHaveLength(5);
    expect(fields.map((field) => Array.from(field.labels, (label) => label.textContent)))
      .toEqual([["Search products"], ["Product ID"], ["Title"], ["Price"], ["Quantity"]]);
    expect(fields.every((field) => field.labels[0].control === field)).toBe(true);
  } finally {
    act(() => root.unmount());
    container.remove();
    globalThis.IS_REACT_ACT_ENVIRONMENT = previousActEnvironment;
  }
});

test("a successful delete closes only the matching editor; a failed delete keeps it open", async () => {
  const previousActEnvironment = globalThis.IS_REACT_ACT_ENVIRONMENT;
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  const confirm = jest.spyOn(window, "confirm").mockReturnValue(true);
  const container = document.createElement("div");
  document.body.append(container);
  const root = createRoot(container);
  const button = (id, action) => [...container.querySelectorAll("tbody tr")]
    .find((row) => row.cells[0].textContent === String(id))
    .querySelector(`.btn-${action}`);
  const editor = () => container.querySelector(".form-card h2").textContent;
  const title = () => container.querySelector("#product-title").value;

  try {
    await act(async () => { root.render(<App />); });
    const status = container.querySelector('[role="status"]');
    const alert = container.querySelector('[role="alert"]');
    expect(status).not.toBeNull();
    expect(alert).not.toBeNull();
    expect(status.textContent).toBe("");
    expect(alert.textContent).toBe("");
    act(() => button(1, "edit").click());
    expect(editor()).toBe("Edit Product");

    await act(async () => { button(2, "delete").click(); });
    expect(editor()).toBe("Edit Product");
    expect(title()).toBe("Zebra stand");

    mockRemove.mockRejectedValueOnce(new Error("Request failed"));
    await act(async () => { button(1, "delete").click(); });
    expect(container.querySelector(".error-msg")).toBe(alert);
    expect(alert.textContent).toBe("Delete failed");
    expect(status.textContent).toBe("");
    expect(editor()).toBe("Edit Product");
    expect(title()).toBe("Zebra stand");

    await act(async () => { button(1, "delete").click(); });
    expect(container.querySelector(".success-msg")).toBe(status);
    expect(status.textContent).toBe("Product deleted successfully");
    expect(alert.textContent).toBe("");
    expect(editor()).toBe("Add Product");
    expect(title()).toBe("");
    expect(container.querySelector("#product-id").disabled).toBe(false);
    expect(mockRemove.mock.calls.map((call) => call[1].params.id)).toEqual([2, 1, 1]);
  } finally {
    act(() => root.unmount());
    container.remove();
    confirm.mockRestore();
    globalThis.IS_REACT_ACT_ENVIRONMENT = previousActEnvironment;
  }
});

test("an unavailable catalog is not empty, and Refresh can recover to an empty catalog", async () => {
  const previousActEnvironment = globalThis.IS_REACT_ACT_ENVIRONMENT;
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  const container = document.createElement("div");
  document.body.append(container);
  const root = createRoot(container);
  mockList.mockRejectedValueOnce(new Error("Unavailable")).mockResolvedValueOnce({ data: [] });

  try {
    await act(async () => { root.render(<App />); });
    expect(container.querySelector('[role="alert"]').textContent).toBe("Failed to fetch products");
    expect(container.querySelector(".list-card").textContent).toContain("Product list unavailable");
    expect(container.querySelector(".stats").textContent).not.toContain("Total: 0");
    expect(container.querySelector("table")).toBeNull();

    await act(async () => { container.querySelector(".top-actions button").click(); });
    expect(container.querySelector('[role="alert"]').textContent).toBe("");
    expect(container.querySelector("table").textContent).toContain("No products found.");
    expect(container.querySelector(".stats").textContent).toContain("Total: 0");
    expect(mockList).toHaveBeenCalledTimes(2);
  } finally {
    act(() => root.unmount());
    container.remove();
    globalThis.IS_REACT_ACT_ENVIRONMENT = previousActEnvironment;
  }
});
