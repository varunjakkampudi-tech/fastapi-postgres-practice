import React, { act } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";

jest.mock("axios", () => ({
  create: () => ({
    get: async () => ({
      data: [
        { id: 1, title: "Zebra stand", price: 10, quantity: 2 },
        { id: 2, title: "Adapter", price: 20, quantity: 3 },
      ],
    }),
  }),
}));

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
