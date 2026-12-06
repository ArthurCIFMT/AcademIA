import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { AcademicTurnstile } from "./AcademicTurnstile";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("vincula entrada à foto e registra a saída sem enviar foto nem cliente", async () => {
  const writes: Record<string, unknown>[] = [];
  const fetchMock = vi.fn(async (url: string, options: RequestInit) => {
    if (url.endsWith("/acesso/lotacao")) return Response.json({ total_presentes: 0 });
    writes.push(JSON.parse(String(options.body)));
    if (url.endsWith("/entradas")) return Response.json({
      resultado: "ENTRADA_PERMITIDA", total_presentes: 1, passagem_id: "entrada",
      cliente_nome: "Cliente sintético",
    });
    if (url.endsWith("/saidas")) return Response.json({
      resultado: "SAIDA_PERMITIDA", total_presentes: 0, passagem_id: "saida",
    });
    throw Error("Rota inesperada.");
  });
  vi.stubGlobal("fetch", fetchMock);
  render(<AcademicTurnstile csrf="teste" />);
  await screen.findByText("Lotação atual · 0");
  fireEvent.change(screen.getByLabelText("Selecionar foto"), {
    target: { files: [new File(["foto"], "sintetica.jpg", { type: "image/jpeg" })] },
  });
  fireEvent.click(screen.getByRole("button", { name: "Registrar entrada" }));
  expect(await screen.findByText("Entrada registrada.")).toBeTruthy();
  expect(screen.getByText("Cliente sintético")).toBeTruthy();
  expect(screen.getByText("Lotação atual · 1")).toBeTruthy();
  const exit = screen.getByRole("region", { name: "Saída da academia" });
  fireEvent.click(within(exit).getByRole("button", { name: "Registrar saída" }));
  expect(await screen.findByText("Saída registrada.")).toBeTruthy();
  expect(screen.getByText("Lotação atual · 0")).toBeTruthy();
  expect(writes).toEqual([
    { evento_id: expect.any(String), imagem_base64: "Zm90bw==" },
    { evento_id: expect.any(String) },
  ]);
});
