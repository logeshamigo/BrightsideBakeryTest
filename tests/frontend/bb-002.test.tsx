// @vitest-environment jsdom
import "@testing-library/jest-dom/vitest";
import { render } from "@testing-library/react";
import { vi, test, expect } from "vitest";

vi.mock("../../frontend/src/content.json", async () => {
  const actual: any = await vi.importActual("../../frontend/src/content.json");
  const base = actual.default ?? actual;
  const copy = JSON.parse(JSON.stringify(base));
  copy.Menu.cardItems[1] = {
    imgSrc: "img/new-croissant.png",
    imgAlt: "A chocolate croissant",
    h3: "Chocolate croissant",
    p: "Dark chocolate, laminated dough.",
    price: "$6",
  };
  return { default: copy };
});

import App from "../../frontend/src/App";
import original from "../../frontend/src/content.json";

test("changed croissant entry shows new values, other two cards unchanged", async () => {
  const orig: any = await vi.importActual("../../frontend/src/content.json");
  const o = (orig.default ?? orig).Menu.cardItems;
  const { container } = render(<App />);
  const cards = Array.from(container.querySelectorAll("li.card"));
  expect(cards).toHaveLength(3);

  const croissant = cards[1];
  expect(croissant.querySelector("h3")).toHaveTextContent("Chocolate croissant");
  expect(croissant.querySelector("p")).toHaveTextContent("Dark chocolate, laminated dough.");
  expect(croissant.querySelector(".price")).toHaveTextContent("$6");
  const img = croissant.querySelector("img")!;
  expect(img).toHaveAttribute("src", "img/new-croissant.png");
  expect(img).toHaveAttribute("alt", "A chocolate croissant");

  for (const i of [0, 2]) {
    const card = cards[i];
    expect(card.querySelector("h3")).toHaveTextContent(o[i].h3);
    expect(card.querySelector("p")).toHaveTextContent(o[i].p);
    expect(card.querySelector(".price")).toHaveTextContent(o[i].price);
    expect(card.querySelector("img")).toHaveAttribute("src", o[i].imgSrc);
  }
  // the rest of the page is untouched
  const oc: any = orig.default ?? orig;
  expect(container.querySelector("h1")).toHaveTextContent(oc.Hero.h1);
  expect(container.querySelector(".menu h2")).toHaveTextContent(oc.Menu.h2);
  expect(container.querySelector(".foot")).toHaveTextContent(oc.Visit.strong);
  expect(original).toBeTruthy();
});
