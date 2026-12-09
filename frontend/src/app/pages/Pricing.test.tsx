import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, expect, it, vi } from "vitest";
import Pricing from "./Pricing";

afterEach(() => vi.unstubAllEnvs());

it("takes visitors from the free plan to registration", () => {
  render(<MemoryRouter><Pricing /></MemoryRouter>);

  expect(screen.getByRole("link", { name: "Đăng ký miễn phí" }))
    .toHaveAttribute("href", "/register");
});

it("offers gift codes and simulated checkout through the test billing route", () => {
  vi.stubEnv("VITE_TEST_BILLING_ENABLED", "true");
  render(<MemoryRouter><Pricing /></MemoryRouter>);

  expect(screen.getByRole("link", { name: "Thử thanh toán hoặc dùng mã quà tặng" }))
    .toHaveAttribute("href", "/billing-test");
});
