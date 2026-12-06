import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "../../App";
import type { Membership, Plan } from "./api";

const plan: Plan = {
  id: "plano-teste", nome: "Mensal", duracao_dias: 30,
  limite_acessos: 2, preco_base: null, ativo: true, revisao: 1,
};
const historyPath = "/api/v1/atendimento/clientes/cliente-teste/matriculas";
const paths = {
  admin: "/area/administracao/planos",
  attendant: "/area/atendimento/matriculas",
};

function session(role: string) {
  return Response.json({
    user_id: "usuario-de-teste", roles: [role], csrf_token: "csrf-demo",
    expires_at: new Date(Date.now() + 60_000).toISOString(),
  });
}

function page<T>(items: T[]) {
  return Response.json({ itens: items, pagina: 1, limite: 20, total: items.length });
}

function mount(path: string) {
  render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("administra plano e pode desativá-lo pela tela", async () => {
  const writes: Record<string, unknown>[] = [];
  const mockFetch = vi.fn(async (url: string, options: RequestInit) => {
    if (url.endsWith("/auth/session")) return session("ADMINISTRADOR");
    if (url.startsWith("/api/v1/admin/planos?")) return page([{ ...plan, ativo: writes.length === 0 }]);
    if (url === "/api/v1/admin/planos/plano-teste" && options.method === "PUT") {
      expect(options.headers).toMatchObject({ "X-CSRF-Token": "csrf-demo" });
      writes.push(JSON.parse(String(options.body)));
      return Response.json({ ...plan, ativo: false, revisao: 2 });
    }
    throw new Error("Rota inesperada: " + url);
  });
  vi.stubGlobal("fetch", mockFetch);
  mount(paths.admin);
  fireEvent.click(await screen.findByRole("button", { name: "Editar plano Mensal" }));
  fireEvent.change(screen.getByLabelText("Preço simulado em reais"), { target: { value: "149,90" } });
  fireEvent.click(screen.getByRole("checkbox", { name: "Plano ativo" }));
  fireEvent.click(screen.getByRole("button", { name: "Salvar plano" }));
  expect(await screen.findByText("Plano salvo.")).toBeTruthy();
  expect(await screen.findByText("Inativo")).toBeTruthy();
  expect(writes).toEqual([{
    nome: plan.nome, duracao_dias: 30,
    limite_acessos: 2, preco_base: "149.90", ativo: false, revisao: 1,
  }]);
});

test("admin recebe orientação ao tentar salvar uma duração fora do calendário civil", async () => {
  const mockFetch = vi.fn(async (url: string) => {
    if (url.endsWith("/auth/session")) return session("ADMINISTRADOR");
    if (url.startsWith("/api/v1/admin/planos?")) return page([plan]);
    throw new Error("Rota inesperada: " + url);
  });
  vi.stubGlobal("fetch", mockFetch);
  mount(paths.admin);
  fireEvent.click(await screen.findByRole("button", { name: "Novo plano" }));
  const form = screen.getByRole("form", { name: "Novo plano" });
  const duration = within(form).getByLabelText<HTMLInputElement>("Duração em dias");
  fireEvent.change(duration, { target: { value: "1000000000" } });
  expect(duration.validity.rangeOverflow).toBe(true);
  fireEvent.submit(form);
  expect((await screen.findByRole("alert")).textContent).toMatch(/calcular o fim da matrícula/);
  expect(mockFetch).toHaveBeenCalledTimes(2);
});

test("atendente matricula cliente pelo plano ativo e consulta a renovação", async () => {
  const writes: Record<string, unknown>[] = [];
  let entries: Membership[] = [];
  let reference = false;
  let sessionChecks = 0;
  let finishSessionCheck: ((response: Response) => void) | undefined;
  const client = {
    id: "cliente-teste", nome: "Cliente de exemplo", email: "cliente@example.test",
    ativo: true, estado_conta: "CONVIDADO", idade: 32, revisao: 1,
  };
  const mockFetch = vi.fn(async (url: string, options: RequestInit) => {
    if (url.endsWith("/auth/session")) {
      sessionChecks += 1;
      if (sessionChecks === 2) {
        return new Promise<Response>(resolve => { finishSessionCheck = resolve; });
      }
      if (sessionChecks === 3) return new Response(null, { status: 401 });
      return session("ATENDENTE");
    }
    if (url.startsWith("/api/v1/clientes?")) return page([client]);
    if (url === "/api/v1/clientes/" + client.id) return Response.json(client);
    if (url.endsWith("/ultima-compra-simulada")) return Response.json(null);
    if (url.startsWith("/api/v1/atendimento/planos?")) return page([
      plan, { ...plan, id: "plano-legado", nome: "Legado", duracao_dias: 1_000_000_000 },
    ]);
    if (url.startsWith(historyPath + "?")) return page(entries);
    if (url.endsWith("/biometria")) {
      if (options.method === "POST") reference = true;
      return Response.json({ cadastrada: reference, elegivel: true,
        disponivel: true, atualizada_em: null, pendencia: null });
    }
    if (url === historyPath && options.method === "POST") {
      expect(options.headers).toMatchObject({ "X-CSRF-Token": "csrf-demo" });
      writes.push(JSON.parse(String(options.body)));
      const saved: Membership = {
        id: "matricula-teste", cliente_id: "cliente-teste", plano_id: plan.id,
        atendente_id: "atendente-teste", inicio: "2026-12-01", fim: "2026-12-30",
        estado: "ATIVA", situacao: "FUTURA", proxima_cobranca_em: "2026-12-31",
        limites_snapshot: { limite_acessos: 2, janela_limite: "DIA_CIVIL" },
      };
      entries = [saved];
      return Response.json(saved, { status: 201 });
    }
    throw new Error("Rota inesperada: " + url);
  });
  vi.stubGlobal("fetch", mockFetch);
  mount(paths.attendant);
  fireEvent.click(await screen.findByRole("button", { name: "Matrícula e acesso de Cliente de exemplo" }));
  const selection = await screen.findByLabelText("Plano");
  expect((selection as HTMLSelectElement).matches(":disabled")).toBe(true);
  expect(writes).toHaveLength(0);
  fireEvent.change(await screen.findByLabelText("Selecionar foto"), {
    target: { files: [new File(["foto"], "referencia.jpg", { type: "image/jpeg" })] },
  });
  fireEvent(window, new Event("focus"));
  expect(sessionChecks).toBe(2);
  expect(screen.getByRole("heading", { name: "Matrícula e acesso" })).toBeTruthy();
  expect(screen.getByText("Foto selecionada para envio · referencia.jpg")).toBeTruthy();
  await act(async () => { finishSessionCheck?.(session("ATENDENTE")); });
  fireEvent.click(screen.getByRole("button", { name: "Cadastrar foto" }));
  expect(await screen.findByText("Referência cadastrada")).toBeTruthy();
  expect((selection as HTMLSelectElement).matches(":disabled")).toBe(false);
  fireEvent.change(selection, { target: { value: "plano-legado" } });
  fireEvent.change(screen.getByLabelText("Início"), { target: { value: "2026-12-01" } });
  expect((screen.getByRole("alert")).textContent).toMatch(/ultrapassa a última data válida/);
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Registrar matrícula" }).disabled).toBe(true);
  fireEvent.change(selection, { target: { value: plan.id } });
  expect(screen.getByText(/Válida até 30\/12\/2026, inclusive/)).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Registrar matrícula" }));
  expect(await screen.findByText("Matrícula registrada até 30/12/2026.")).toBeTruthy();
  const history = await screen.findByRole("list", { name: "Histórico de matrículas" });
  expect(within(history).getByText("Futura · 2 entradas por dia")).toBeTruthy();
  expect(within(history).getByText("31/12/2026")).toBeTruthy();
  expect(await screen.findByText("Renovar matrícula")).toBeTruthy();
  expect((screen.getByLabelText("Início") as HTMLInputElement).value).toBe("2026-12-31");
  expect(writes).toEqual([{
    solicitacao_id: expect.any(String), plano_id: plan.id, plano_revisao: 1, inicio: "2026-12-01",
  }]);

  fireEvent(window, new Event("focus"));
  expect(await screen.findByText("Sua sessão expirou. Entre novamente.")).toBeTruthy();
});

test("atendente corrige o início de um plano vencido e conserva os dois registros", async () => {
  const client = {
    id: "cliente-teste", nome: "Cliente de exemplo", email: "cliente@example.test",
    ativo: true, estado_conta: "ATIVO", idade: 32, revisao: 1,
  };
  const past: Membership = {
    id: "matricula-antiga", cliente_id: client.id, plano_id: plan.id, plano_nome: "Plano anterior",
    atendente_id: "atendente-teste", inicio: "2025-01-01", fim: "2025-01-30",
    estado: "ATIVA", situacao: "VENCIDA", proxima_cobranca_em: "2025-01-31",
    limites_snapshot: { limite_acessos: 2, janela_limite: "DIA_CIVIL" },
  };
  const writes: Record<string, unknown>[] = [];
  let entries = [past];
  vi.stubGlobal("fetch", vi.fn(async (url: string, options: RequestInit) => {
    if (url.endsWith("/auth/session")) return session("ATENDENTE");
    if (url.startsWith("/api/v1/clientes?")) return page([client]);
    if (url === "/api/v1/clientes/" + client.id) return Response.json(client);
    if (url.endsWith("/ultima-compra-simulada")) return Response.json(null);
    if (url.endsWith("/biometria")) return Response.json({ cadastrada: false, elegivel: true, disponivel: true });
    if (url.startsWith("/api/v1/atendimento/planos?")) return page([plan]);
    if (url.startsWith(historyPath + "?")) return page(entries);
    if (url === historyPath + "/" + past.id + "/correcao" && options.method === "POST") {
      const payload = JSON.parse(String(options.body));
      writes.push(payload);
      const replacement = { ...past, id: payload.solicitacao_id, inicio: payload.inicio, fim: "2025-01-31" };
      entries = [replacement, { ...past, estado: "ENCERRADA", situacao: "ENCERRADA" }];
      return Response.json(replacement);
    }
    throw Error("Rota inesperada: " + url);
  }));
  mount(paths.attendant);
  fireEvent.click(await screen.findByRole("button", { name: "Matrícula e acesso de Cliente de exemplo" }));
  fireEvent.click(await screen.findByRole("button", { name: "Corrigir matrícula" }));
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Salvar correção" }).disabled).toBe(true);
  fireEvent.change(screen.getByLabelText("Início corrigido"), { target: { value: "2025-01-02" } });
  fireEvent.change(screen.getByLabelText("Motivo da correção"), { target: { value: "periodo_incorreto" } });
  fireEvent.click(screen.getByRole("button", { name: "Salvar correção" }));
  expect(await screen.findByText(/Matrícula corrigida/)).toBeTruthy();
  const history = await screen.findByRole("list", { name: "Histórico de matrículas" });
  expect(within(history).getAllByText("Plano anterior")).toHaveLength(2);
  expect(within(history).getByText(/Encerrada ·/)).toBeTruthy();
  expect(writes).toEqual([{ solicitacao_id: expect.any(String), inicio: "2025-01-02", motivo: "periodo_incorreto" }]);
});

test.each([paths.admin, paths.attendant])("cliente não carrega a tela protegida %s", async (path) => {
  const mockFetch = vi.fn(async (url: string) => {
    if (url.endsWith("/auth/session")) return session("CLIENTE");
    throw new Error("Rota inesperada: " + url);
  });
  vi.stubGlobal("fetch", mockFetch);
  mount(path);
  expect(await screen.findByRole("heading", { name: "Acesso não permitido" })).toBeTruthy();
  expect(mockFetch).toHaveBeenCalledTimes(1);
});
