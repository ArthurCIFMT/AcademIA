import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "../../App";
import type { ClientDetail } from "./api";

const base = "/api/v1/clientes";
const attendantPath = "/area/atendimento/clientes";
const client: ClientDetail = {
  id: "cd45f050-4b76-43fa-a313-eb0ca1612cd3",
  nome: "Cliente Sintético",
  email: "cliente@example.test",
  idade: 36,
  data_nascimento: "1990-01-01",
  telefone: null,
  cpf: "01234567890",
  ativo: true,
  estado_conta: "CONVIDADO",
  revisao: 1,
  convite: { estado: "FALHOU", expira_em: "2026-11-11T12:00:00Z" },
};

function session(roles: string[]) {
  return Response.json({
    user_id: "7424b406-dae0-4bda-914b-3e85e120c80d",
    expires_at: new Date(Date.now() + 60_000).toISOString(),
    csrf_token: "csrf-sintetico",
    roles,
  });
}

function mount(path: string) {
  render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("atendente cadastra, reenvia convite, pesquisa e inativa um cliente", async () => {
  let record: ClientDetail | null = null;
  const request = vi.fn(async (url: string, options: RequestInit) => {
    if (url.endsWith("/auth/session")) return session(["ATENDENTE"]);
    if (url.startsWith(base + "?")) {
      return Response.json({ itens: record ? [record] : [], pagina: 1, limite: 20, total: record ? 1 : 0 });
    }
    if (url === base && options.method === "POST") {
      record = client;
      return Response.json(record, { status: 201 });
    }
    if (url.endsWith("/convite")) {
      record = { ...client, revisao: 2, convite: { estado: "ENVIADO", expira_em: "2026-11-11T12:00:00Z" } };
      return Response.json(record);
    }
    if (url === base + "/" + client.id && options.method === "PUT") {
      record = { ...client, revisao: 3, ativo: false };
      return Response.json(record);
    }
    if (url === base + "/" + client.id) return Response.json(record);
    throw Error("Rota inesperada.");
  });
  vi.stubGlobal("fetch", request);
  mount(attendantPath);
  fireEvent.click(await screen.findByRole("button", { name: "Cadastrar cliente" }));
  fireEvent.change(screen.getByLabelText("Nome", { exact: true }), { target: { value: client.nome } });
  fireEvent.change(screen.getByLabelText("Data de nascimento"), { target: { value: client.data_nascimento } });
  expect(screen.queryByText(/menos de 100 anos/)).toBeNull();
  fireEvent.change(screen.getByLabelText("CPF (opcional)"), { target: { value: "012.345.678-90" } });
  fireEvent.change(screen.getByLabelText("E-mail", { exact: true }), { target: { value: client.email } });
  fireEvent.click(screen.getByRole("button", { name: "Salvar cadastro" }));
  expect(await screen.findByText("Cliente cadastrado.")).toBeTruthy();
  expect(screen.getByText("Idade atual · 36 anos")).toBeTruthy();
  expect(screen.getByText(/Falha no envio do convite/)).toBeTruthy();
  expect(request).toHaveBeenCalledWith(base, expect.objectContaining({
    method: "POST", headers: expect.objectContaining({ "X-CSRF-Token": "csrf-sintetico" }),
    body: JSON.stringify({
      nome: client.nome, data_nascimento: client.data_nascimento, telefone: null, cpf: "012.345.678-90",
      email: client.email, vincular_existente: false,
    }),
  }));

  fireEvent.click(screen.getByRole("button", { name: "Reenviar convite" }));
  expect(await screen.findByText(/Convite enviado/)).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Voltar à lista" }));
  fireEvent.change(screen.getByLabelText("Nome ou e-mail"), { target: { value: client.email } });
  fireEvent.click(screen.getByRole("button", { name: "Pesquisar" }));
  expect(await screen.findByRole("heading", { name: "Cliente Sintético" })).toBeTruthy();
  expect(screen.getByText(/36 anos ·/)).toBeTruthy();
  fireEvent.click(await screen.findByRole("button", { name: "Consultar Cliente Sintético" }));
  expect(request).toHaveBeenCalledWith(base + "?pagina=1&busca=cliente%40example.test", expect.anything());
  await screen.findByRole("heading", { name: "Editar cliente" });
  expect((screen.getByLabelText("CPF (opcional)") as HTMLInputElement).value).toBe(client.cpf);
  fireEvent.click(screen.getByLabelText("Perfil de cliente ativo"));
  fireEvent.click(screen.getByRole("button", { name: "Salvar alterações" }));
  expect(await screen.findByText("Alterações salvas.")).toBeTruthy();
  expect(request).toHaveBeenCalledWith(base + "/" + client.id, expect.objectContaining({
    method: "PUT",
    body: JSON.stringify({
      nome: client.nome, data_nascimento: client.data_nascimento, telefone: null, cpf: client.cpf,
      revisao: 2, ativo: false,
    }),
  }));
});

test("sinaliza a data inválida na lista e deixa a data original disponível para correção", async () => {
  const historic = { ...client, idade: null, data_nascimento: "1913-01-01" };
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    if (url.endsWith("/auth/session")) return session(["ATENDENTE"]);
    if (url.startsWith(base + "?")) return Response.json({ itens: [historic], pagina: 1, limite: 20, total: 1 });
    if (url === base + "/" + client.id) return Response.json(historic);
    throw Error("Rota inesperada.");
  }));
  mount(attendantPath);
  expect(await screen.findByText(/Data de nascimento a corrigir ·/)).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Consultar Cliente Sintético" }));
  expect(await screen.findByText(/Confira a data com o cliente/)).toBeTruthy();
  expect(screen.getByLabelText<HTMLInputElement>("Data de nascimento").value).toBe("1913-01-01");
});


test("cliente recebe acesso negado antes de a tela consultar dados administrativos", async () => {
  const request = vi.fn().mockResolvedValueOnce(session(["CLIENTE"]));
  vi.stubGlobal("fetch", request);
  mount("/area/administracao/clientes");
  expect(await screen.findByRole("heading", { name: "Acesso não permitido" })).toBeTruthy();
  expect(request).toHaveBeenCalledTimes(1);
});
