import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import { RegisterPlanPayment } from "./Checkout";
import { App } from "../../App";
import type { Receipt } from "./api";

const route = "/area/cliente/compra-simulada";
const api = "/api/v1/cliente/compra-simulada";
const plan = { id: "plano-sintetico", nome: "Plano mensal", duracao_dias: 30, preco_base: "129.90" };

function session(role: string) {
  return Response.json({
    roles: [role], user_id: "sessao-teste", csrf_token: "csrf-demo",
    expires_at: new Date(Date.now() + 60_000).toISOString(),
  });
}

function page<T>(items: T[]) {
  return Response.json({ itens: items, pagina: 1, limite: 20, total: items.length });
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const attendantApi = "/api/v1/atendimento/clientes/cliente-teste/pagamentos-plano";
const receipt: Receipt = {
  id: "comprovante-sintetico", plano_id: plan.id, plano_nome_snapshot: plan.nome,
  estado: "CONFIRMADO", valor: "129.90", simulado: true,
  simulado_em: "2026-11-24T12:00:00Z", confirmado_em: "2026-11-24T12:00:00Z", pago_em: "2026-11-24",
};

test("atendente registra pagamento e reutiliza o ID após erro recuperável", async () => {
  const submitted: Record<string, unknown>[] = [];
  const saved = vi.fn();
  vi.stubGlobal("fetch", vi.fn(async (url: string, options: RequestInit) => {
    if (url.startsWith(attendantApi + "/planos?")) return page([plan]);
    if (url === attendantApi && options.method === "POST") {
      expect(options.headers).toMatchObject({ "X-CSRF-Token": "csrf-demo" });
      submitted.push(JSON.parse(String(options.body)));
      return submitted.length === 1 ? Response.json({}, { status: 503 }) : Response.json(receipt, { status: 201 });
    }
    throw new Error("Rota inesperada: " + url);
  }));
  render(<RegisterPlanPayment clientId="cliente-teste" csrf="csrf-demo" onSaved={saved} />);
  fireEvent.change(await screen.findByLabelText("Plano pago"), { target: { value: plan.id } });
  fireEvent.change(screen.getByLabelText("Data do pagamento do plano"), { target: { value: "2025-10-01" } });
  const submit = screen.getByRole("button", { name: "Confirmar pagamento do plano" });
  fireEvent.change(screen.getByLabelText("Valor recebido"), { target: { value: "0" } });
  fireEvent.click(submit);
  expect(await screen.findByText(/Informe um valor positivo/)).toBeTruthy();
  expect(submitted).toHaveLength(0);
  fireEvent.change(screen.getByLabelText("Valor recebido"), { target: { value: "129,90" } });
  fireEvent.click(submit);
  expect(await screen.findByText(/Não foi possível confirmar o pagamento/)).toBeTruthy();
  fireEvent.click(submit);
  expect(await screen.findByText("Pagamento do plano registrado.")).toBeTruthy();
  expect(await screen.findByText(receipt.id)).toBeTruthy();
  expect(saved).toHaveBeenCalledTimes(1);
  expect(submitted).toEqual([
    { solicitacao_id: expect.any(String), plano_id: plan.id, valor: "129.90", pago_em: "2025-10-01" },
    submitted[0],
  ]);
});

test("endereço antigo abre Minhas cobranças com recibo e sem opção de registrar", async () => {
  const fetch = vi.fn(async (url: string) => {
    if (url.endsWith("/auth/session")) return session("CLIENTE");
    if (url.startsWith("/api/v1/cliente/cobrancas?")) return page([]);
    if (url.startsWith(api + "?")) return page([receipt]);
    throw new Error("Rota inesperada: " + url);
  });
  vi.stubGlobal("fetch", fetch);
  render(<MemoryRouter initialEntries={[route]}><App /></MemoryRouter>);
  expect(await screen.findByRole("heading", { name: "Minhas cobranças" })).toBeTruthy();
  const list = await screen.findByRole("list", { name: "Pagamentos de planos" });
  expect(within(list).getByText(plan.nome)).toBeTruthy();
  expect(within(list).getByText("Confirmado")).toBeTruthy();
  expect(within(list).queryByText(receipt.id)).toBeNull();
  expect(within(list).queryByText(/Referência/)).toBeNull();
  expect(screen.queryByText("Simular compra de plano")).toBeNull();
  expect(screen.queryByRole("button", { name: /pagamento do plano/i })).toBeNull();
  expect(fetch.mock.calls.some(([url]) => url.includes("/pagamentos-plano"))).toBe(false);
});
