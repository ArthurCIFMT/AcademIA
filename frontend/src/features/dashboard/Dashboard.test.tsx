import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "../../App";
import type { DashboardOverview, Indicator } from "./api";

const path = "/area/administracao";
const endpoint = "/api/v1/admin/dashboard";
const ready = <T,>(valor: T): Indicator<T> => ({ estado: "DISPONIVEL", valor });
const unavailable = { estado: "INDISPONIVEL" } as const;

const overview: DashboardOverview = {
  consultado_em: "2026-11-24T02:30:00Z",
  clientes_ativos: ready(12),
  clientes_matriculados: ready(7),
  funcionarios: ready(5),
  lotacao: ready(3),
  financeiro: ready({
    competencia_atual: "2026-11-01",
    mes: { cobrado: "130.50", recebido: "90.00", pendente: "30.50", vencido: "10.00" },
    ano: { cobrado: "430.50", recebido: "390.00", pendente: "30.50", vencido: "10.00" },
    total: { cobrado: "630.50", recebido: "590.00", pendente: "30.50", vencido: "10.00" },
  }),
  frequencia: ready({
    semanas: [{ inicio: "2026-11-16", visitas: 11 }, { inicio: "2026-11-23", visitas: 3 }],
    dias: [
      { data: "2026-11-22", visitas: 2, por_hora: [{ hora: 18, visitas: 2 }] },
      { data: "2026-11-23", visitas: 3, por_hora: [{ hora: 7, visitas: 1 }, { hora: 23, visitas: 2 }] },
    ],
  }),
};

function openArea(role: string, reply: () => Response) {
  const fetch = vi.fn(async (url: string) => {
    if (url.endsWith("/auth/session")) return Response.json({
      roles: [role], user_id: "teste-painel", csrf_token: "csrf-demo",
      expires_at: new Date(Date.now() + 60_000).toISOString(),
    });
    if (url.endsWith("/notificacoes/pendentes")) return Response.json([]);
    if (url === endpoint) return reply();
    throw new Error("URL inesperada: " + url);
  });
  vi.stubGlobal("fetch", fetch);
  render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);
  return fetch;
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("exibe os indicadores e permite escolher o dia do gráfico horário", async () => {
  openArea("ADMINISTRADOR", () => Response.json(overview));
  await screen.findByRole("list", { name: "Visitas por semana" });
  expect(screen.getByText("Clientes ativos").nextElementSibling?.textContent).toBe("12");
  expect(screen.getByText("Clientes com matrícula vigente").nextElementSibling?.textContent).toBe("7");
  expect(within(screen.getByRole("list", { name: "Visitas por semana" })).getByText("11")).toBeTruthy();
  expect(within(screen.getByRole("list", { name: "Visitas por faixa de uma hora" })).getByText("23h")).toBeTruthy();
  fireEvent.change(screen.getByRole("combobox", { name: "Dia para detalhar" }), { target: { value: "2026-11-22" } });
  expect(within(screen.getByRole("list", { name: "Visitas por faixa de uma hora" })).getByText("18h")).toBeTruthy();
  expect(screen.getByRole("heading", { name: "Avisos pendentes" })).toBeTruthy();
  const finance = within(screen.getByRole("region", { name: "Financeiro simulado" }));
  const chart = within(finance.getByRole("list", { name: "Valores financeiros do período" }));
  const received = () => chart.getByText("Pagamentos recebidos").closest("li")?.querySelector("strong")?.textContent;
  const period = finance.getByRole("combobox", { name: "Período financeiro" });
  expect(chart.getByText("Cobranças lançadas")).toBeTruthy();
  expect(chart.getByText(/130,50/)).toBeTruthy();
  expect(received()).toMatch(/90,00/);
  expect(chart.getByText(/10,00/)).toBeTruthy();
  fireEvent.change(period, { target: { value: "ano" } });
  expect(received()).toMatch(/390,00/);
  fireEvent.change(period, { target: { value: "total" } });
  expect(received()).toMatch(/590,00/);
});

test("preserva zeros e separa a falha de outros indicadores ao atualizar", async () => {
  const snapshots = [
    { ...overview, frequencia: unavailable, financeiro: unavailable, lotacao: ready(0), funcionarios: unavailable },
    { ...overview, lotacao: ready(0), frequencia: ready({
      semanas: [{ inicio: "2026-11-23", visitas: 0 }],
      dias: [{ data: "2026-11-23", visitas: 0, por_hora: [] }],
    }) },
  ];
  const fetch = openArea("ADMINISTRADOR", () => Response.json(snapshots.shift()));
  await screen.findByText("Frequência temporariamente indisponível.");
  expect(screen.getByText("Financeiro temporariamente indisponível.")).toBeTruthy();
  expect(screen.getByText("Funcionários cadastrados").nextElementSibling?.textContent).toBe("Indisponível");
  expect(screen.getByText("Pessoas presentes agora").nextElementSibling?.textContent).toBe("0");
  expect(screen.getByText("Clientes ativos").nextElementSibling?.textContent).toBe("12");
  fireEvent.click(screen.getByRole("button", { name: "Atualizar indicadores" }));
  expect(await screen.findByText("Nenhuma visita registrada neste dia.")).toBeTruthy();
  expect(fetch.mock.calls.filter(([url]) => url === endpoint)).toHaveLength(2);
});

test("permite nova consulta após indisponibilidade da API", async () => {
  let failed = true;
  openArea("ADMINISTRADOR", () => failed ? new Response(null, { status: 503 }) : Response.json(overview));
  await screen.findByText("Não foi possível consultar os indicadores.");
  failed = false;
  fireEvent.click(screen.getByRole("button", { name: "Atualizar indicadores" }));
  await screen.findByRole("list", { name: "Visitas por semana" });
});

test.each(["ATENDENTE", "INSTRUTOR", "CLIENTE"])("impede que %s consulte o painel", async role => {
  const fetch = openArea(role, () => Response.json(overview));
  expect(await screen.findByRole("heading", { name: "Acesso não permitido" })).toBeTruthy();
  expect(fetch.mock.calls.some(([url]) => url === endpoint)).toBe(false);
});
