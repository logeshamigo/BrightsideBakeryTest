// @vitest-environment jsdom
import "@testing-library/jest-dom/vitest";
import { render, screen } from "@testing-library/react";
import { vi, test, expect } from "vitest";

vi.mock("../../frontend/src/content.json", () => ({
  default: {
    Hero: { eyebrow: "E-x", h1: "Headline-x", lede: "L", ctaHref: "#go", cta: "CTA-x", batchLabel: "BL", batchTime: "9:99", batchNote: "BN" },
    Menu: {
      h2: "Menu-x",
      cardItems: [
        { imgSrc: "img/a.png", imgAlt: "alt a", h3: "Card A", p: "pa", price: "$1" },
        { imgSrc: "img/b.png", imgAlt: "alt b", h3: "Card B", p: "pb", price: "$2" },
      ],
    },
  },
}));

import Menu from "../../frontend/src/sections/Menu";
import Hero from "../../frontend/src/sections/Hero";

test("menu cards are rendered from the content list", () => {
  const { container } = render(<Menu />);
  expect(screen.getByRole("heading", { name: "Menu-x" })).toBeInTheDocument();
  expect(container.querySelectorAll("li.card")).toHaveLength(2);
  expect(screen.getByAltText("alt b")).toHaveAttribute("src", "img/b.png");
  expect(screen.getByText("$2")).toHaveClass("price");
});

test("hero text and link come from content", () => {
  render(<Hero />);
  expect(screen.getByRole("heading", { name: "Headline-x" })).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "CTA-x" })).toHaveAttribute("href", "#go");
});
