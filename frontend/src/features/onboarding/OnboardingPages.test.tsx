import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import { OwnOnboardingPage } from "./OnboardingPages";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("idade fora da faixa deixa concluir pendente, com orientação e rascunho acessível", async () => {
  const request = vi.fn(async () => Response.json({
    rascunho: null, concluido: null, idade_atual: null,
  }));
  vi.stubGlobal("fetch", request);
  render(<MemoryRouter><OwnOnboardingPage csrf="csrf-sintetico" /></MemoryRouter>);
  expect(await screen.findByText(/Peça ao atendimento para corrigir/)).toBeTruthy();
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Salvar rascunho" }).disabled).toBe(false);
  fireEvent.click(screen.getByRole("button", { name: "Revisão" }));
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Concluir onboarding" }).disabled).toBe(true);
  expect(request).toHaveBeenCalledTimes(1);
});
