import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "../../App";
import type { Context, Workout } from "./api";

const clientId = "cliente-sintetico";
const route = "/area/instrutor/clientes/" + clientId + "/treinos";
const api = "/api/v1/treinos/clientes/" + clientId;
const context: Context = {
  cliente_nome: "Cliente sintético", onboarding: { id: "onboarding-sintetico", numero: 1 },
  avaliacoes: [], equipamentos: [], versao_atual_id: null,
  exercicios: [{ id: "exercicio-sintetico", nome: "Movimento sintético", descricao: "Movimento de teste",
    grupo_muscular: "Grupo sintético", dispensa_equipamento: true, combinacoes_disponiveis: [[]] }],
};
const workout: Workout = {
  id: "rascunho-sintetico", numero: 1, origem: "MANUAL", autor_id: "instrutor-sintetico",
  onboarding_id: "onboarding-sintetico", avaliacao_id: null, versao_base_id: null,
  estado_publicacao: "RASCUNHO", revisao: 1,
  dias: [{ titulo: "Dia A", itens: [{
    exercicio_id: "exercicio-sintetico", equipamento_ids: [], series: 3,
    repeticoes: "8 a 12", carga_kg: "12.50", intervalo_segundos: 60,
    cadencia: "2-0-2", observacoes: null,
    exercicio_snapshot: { nome: "Movimento sintético" },
  }] }],
};

function session(role = "INSTRUTOR") {
  return Response.json({
    user_id: "instrutor-sintetico", roles: [role],
    expires_at: new Date(Date.now() + 60_000).toISOString(), csrf_token: "csrf-sintetico",
  });
}
function history(...items: Workout[]) {
  return Response.json({ itens: items, pagina: 1, limite: 20, total: items.length });
}
function mount(...responses: Array<Response | Error>) {
  const request = vi.fn<(url: string, options: RequestInit) => Promise<Response>>();
  for (const response of responses) {
    if (response instanceof Error) request.mockRejectedValueOnce(response);
    else request.mockResolvedValueOnce(response);
  }
  vi.stubGlobal("fetch", request);
  render(<MemoryRouter initialEntries={[route]}><App /></MemoryRouter>);
  return request;
}
const click = (name: string) => fireEvent.click(screen.getByRole("button", { name }));
const fill = (name: string, value: string) => fireEvent.change(screen.getByLabelText(name), { target: { value } });

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

test("salva um rascunho por dias e retém a edição em falha de rede", async () => {
  const request = mount(session(), Response.json(context), history(), new Error("offline"),
    Response.json(workout, { status: 201 }), Response.json(context), history(workout));
  await screen.findByText("Cliente sintético");
  click("Novo rascunho manual");
  click("Adicionar dia");
  fill("Título do dia", "Dia A");
  click("Adicionar exercício");
  fill("Exercício", "exercicio-sintetico");
  fill("Séries", "3");
  fill("Repetições", "8 a 12");
  fill("Carga (kg)", "12.50");
  fill("Intervalo (segundos)", "60");
  fill("Cadência", "2-0-2");
  click("Salvar rascunho");
  expect((await screen.findByRole("alert")).textContent).toMatch(/edição continua/);
  expect(screen.getByLabelText<HTMLInputElement>("Repetições").value).toBe("8 a 12");
  click("Salvar rascunho");
  expect(await screen.findByText("Rascunho salvo.")).toBeTruthy();
  const writes = request.mock.calls.filter(([, options]) => options.method);
  expect(writes.map(([url, options]) => [url, options.method])).toEqual([[api + "/rascunhos", "POST"], [api + "/rascunhos", "POST"]]);
  expect(writes[0][1].body).toBe(writes[1][1].body);
  expect(JSON.parse(String(writes[0][1].body))).toMatchObject({
    onboarding_id: context.onboarding?.id, versao_base_id: null, avaliacao_id: null,
    dias: [{ titulo: "Dia A", itens: [{ exercicio_id: "exercicio-sintetico", equipamento_ids: [],
      series: 3, repeticoes: "8 a 12", carga_kg: "12.50", intervalo_segundos: 60, cadencia: "2-0-2" }] }],
  });
  expect(writes[0][1].headers).toMatchObject({ "X-CSRF-Token": "csrf-sintetico" });
});

test("rejeita repetições negativas, excessivas e faixas invertidas sem enviar o rascunho", async () => {
  const request = mount(session(), Response.json(context), history());
  await screen.findByText("Cliente sintético");
  click("Novo rascunho manual");
  click("Adicionar dia");
  click("Adicionar exercício");
  fill("Exercício", "exercicio-sintetico");
  fill("Séries", "3");
  const field = screen.getByLabelText<HTMLInputElement>("Repetições");
  const form = field.form!;
  for (const repetitions of ["-1", "1000000000", "12 a 8"]) {
    fill("Repetições", repetitions);
    fireEvent.submit(form);
    expect((await screen.findByRole("alert")).textContent).toMatch(/1 a 100 repetições/);
    expect(field.value).toBe(repetitions);
  }
  expect(request.mock.calls.filter(([, options]) => options.method)).toEqual([]);
});

test("editar conteúdo publicado cria outro rascunho com a base atual", async () => {
  const published: Workout = { ...workout, estado_publicacao: "PUBLICADO" };
  const current = { ...context, versao_atual_id: published.id };
  const request = mount(session(), Response.json(current), history(published), Response.json(published),
    Response.json({ ...workout, id: "nova-versao", numero: 2 }, { status: 201 }),
    Response.json(current), history(published));
  await screen.findByText("Cliente sintético");
  click("Copiar para novo rascunho 1");
  await screen.findByText("Conteúdo copiado da versão 1.");
  expect(screen.getByLabelText<HTMLInputElement>("Repetições").value).toBe("8 a 12");
  fill("Séries", "4");
  click("Salvar rascunho");
  await screen.findByText("Rascunho salvo.");
  const [write] = request.mock.calls.filter(([, options]) => options.method);
  expect(write[0]).toBe(api + "/rascunhos");
  expect(write[1].method).toBe("POST");
  expect(JSON.parse(String(write[1].body))).toMatchObject({ versao_base_id: published.id });
});

test("salva exercício sem exigir título, intervalo, carga ou cadência digitados", async () => {
  const request = mount(session(), Response.json(context), history(),
    Response.json(workout, { status: 201 }), Response.json(context), history(workout));
  await screen.findByText("Cliente sintético");
  click("Novo rascunho manual");
  click("Adicionar dia");
  click("Adicionar exercício");
  fill("Exercício", "exercicio-sintetico");
  fill("Séries", "2");
  fill("Repetições", "10");
  expect(screen.getByLabelText<HTMLInputElement>("Título do dia").required).toBe(false);
  expect(screen.getByLabelText<HTMLInputElement>("Intervalo (segundos)").required).toBe(false);
  click("Salvar rascunho");
  await screen.findByText("Rascunho salvo.");
  const [write] = request.mock.calls.filter(([, options]) => options.method === "POST");
  expect(JSON.parse(String(write[1].body))).toMatchObject({
    dias: [{ titulo: "Dia 1", itens: [{ intervalo_segundos: 60, carga_kg: null, cadencia: null, observacoes: null }] }],
  });
});

test("cliente sem papel de instrutor não abre a manutenção de fichas", async () => {
  const request = mount(session("CLIENTE"));
  expect(await screen.findByRole("heading", { name: "Acesso não permitido" })).toBeTruthy();
  expect(request.mock.calls.map(([url]) => url)).toEqual(["/api/v1/auth/session"]);
});

test("conflito preserva o rascunho local até abrir explicitamente a revisão salva", async () => {
  const latest = { ...workout, revisao: 2, dias: [{ ...workout.dias[0], titulo: "Dia salvo em outra aba" }] };
  const request = mount(session(), Response.json(context), history(workout), Response.json(workout),
    new Response(null, { status: 409 }), Response.json(latest));
  await screen.findByText("Cliente sintético");
  click("Editar rascunho 1");
  await screen.findByLabelText("Título do dia");
  fill("Título do dia", "Alteração local");
  click("Salvar rascunho");
  expect((await screen.findByRole("alert")).textContent).toMatch(/alterações locais continuam/);
  expect(screen.getByLabelText<HTMLInputElement>("Título do dia").value).toBe("Alteração local");
  click("Descartar edição e abrir revisão salva");
  await screen.findByText("Revisão salva 2");
  expect(screen.getByLabelText<HTMLInputElement>("Título do dia").value).toBe("Dia salvo em outra aba");
  expect(request.mock.calls.filter(([, options]) => options.method === "PUT")).toHaveLength(1);
});

test("perda da designação ao salvar retira o cliente e os campos da tela", async () => {
  mount(session(), Response.json(context), history(workout), Response.json(workout), new Response(null, { status: 403 }));
  await screen.findByText("Cliente sintético");
  click("Editar rascunho 1");
  await screen.findByLabelText("Título do dia");
  click("Salvar rascunho");
  await screen.findByText("Seu acesso ao treino deste cliente não está disponível.");
  expect(screen.queryByText("Cliente sintético")).toBeNull();
  expect(screen.queryByLabelText("Título do dia")).toBeNull();
});
