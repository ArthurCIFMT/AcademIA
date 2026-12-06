import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";
import { AITrainingPage } from "./AITraining";
import type { Receipt } from "./api";
import { sampleContext } from "./fixtures";

const id = "11111111-1111-4111-8111-111111111111";
function receipt(estado = "PUBLICADA"): Receipt {
  return { solicitacao_id: id, estado, motivo: "TESTE", versao_publicada_id: estado === "PUBLICADA" ? "version" : null };
}
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

test("quota esgotada explica a falha sem repetir a chamada", async () => {
  const fetcher = mount(async () => Response.json({ execucao: { ...receipt("FALHA"), motivo: "QUOTA_EXCEDIDA" }, geracao: null }), "?solicitacao=" + id);
  expect(await screen.findByRole("alert")).toHaveProperty("textContent", expect.stringContaining("limite de uso da IA gratuita"));
  expect(fetcher.mock.calls.every(([, init]) => init.method !== "POST")).toBe(true);
});

test("mostra o modelo após a troca e mantém a ficha publicada no acompanhamento", async () => {
  const execucao = { ...receipt(), houve_troca_modelo: true, modelo: "gemini-3.5-flash-lite" };
  mount(async () => Response.json({ execucao, geracao: sampleContext }), "?solicitacao=" + id);
  expect(await screen.findByText(/Troca de provedor por limite de cota.*gemini-3.5-flash-lite/)).toBeTruthy();
  expect(screen.getByText("Movimento sintético")).toBeTruthy();
});

test("limite HTTP de geração permanece legível enquanto a consulta retorna 404", async () => {
  const fetcher = mount(async (_, init) => new Response(null, { status: init.method === "POST" ? 429 : 404 }));
  click("Solicitar geração");
  expect(await screen.findByText(/O limite de solicitações foi atingido/)).toBeTruthy();
  expect(screen.queryByText(/Consultando solicitação/)).toBeNull();
  expect(fetcher.mock.calls.filter(([, init]) => init.method === "POST")).toHaveLength(1);
});

function mount(handler: (url: string, init: RequestInit) => Promise<Response>, query = "") {
  const fetcher = vi.fn(handler);
  vi.stubGlobal("fetch", fetcher);
  vi.spyOn(crypto, "randomUUID").mockReturnValue(id);
  render(<MemoryRouter initialEntries={["/area/cliente/treino-ia" + query]}><AITrainingPage csrf="csrf-test" /></MemoryRouter>);
  return fetcher;
}
const click = (name: string) => fireEvent.click(screen.getByRole("button", { name }));

test("gera uma vez, mostra a ficha antes do parecer e consulta sem repetir POST", async () => {
  const fetcher = mount(async (_, init) => Response.json(init.method === "POST" ? receipt() : { execucao: receipt(), geracao: sampleContext }));
  click("Solicitar geração");
  expect(await screen.findByText("Movimento sintético")).toBeTruthy();
  expect(screen.getByText(/Aguardando designação/)).toBeTruthy();
  expect(screen.getByText("Orientação em português.")).toBeTruthy();
  expect(screen.getByRole("link", { name: "Literatura de teste" }).getAttribute("href")).toBe("https://example.test/livro");
  click("Consultar estado salvo");
  await waitFor(() => expect(fetcher.mock.calls.length).toBeGreaterThan(2));
  const writes = fetcher.mock.calls.filter(([, init]) => init.method === "POST");
  expect(writes).toHaveLength(1);
  expect(JSON.parse(String(writes[0][1].body))).toEqual({ solicitacao_id: id });
  expect(writes[0][1].headers).toMatchObject({ "X-CSRF-Token": "csrf-test" });
});

test.each([
  ["BLOQUEADA", "Geração bloqueada pela triagem"],
  ["DADOS_INSUFICIENTES", "É necessário completar ou conferir o onboarding"],
  ["ABSTENCAO", "Não há suporte suficiente para gerar esta ficha"],
  ["TIMEOUT", "O tempo da geração foi excedido"],
])("retoma %s sem repetir geração nem esconder o histórico", async (status, label) => {
  const fetcher = mount(async () => Response.json({ execucao: receipt(status), geracao: null }), "?solicitacao=" + id);
  expect(await screen.findByText(label)).toBeTruthy();
  expect(screen.getByText(/Seus treinos já existentes continuam/)).toBeTruthy();
  expect(screen.getByRole("link", { name: "Meus treinos e histórico" })).toBeTruthy();
  expect(fetcher.mock.calls.every(([, init]) => init.method !== "POST")).toBe(true);
});

test.each([
  ["BLOQUEADA", "ALERTA_GRAVE_TEXTO", /análise do texto do onboarding/],
  ["ABSTENCAO", "SUPORTE_SAUDE_INSUFICIENTE", /não confirmou evidência suficiente/],
])("mostra o motivo salvo de %s sem repetir a geração", async (estado, motivo, explanation) => {
  const fetcher = mount(async () => Response.json({ execucao: { ...receipt(estado), motivo }, geracao: null }), "?solicitacao=" + id);
  expect((await screen.findByRole("alert")).textContent).toMatch(explanation);
  expect(fetcher.mock.calls.every(([, init]) => init.method !== "POST")).toBe(true);
});

test("indica a resposta pendente e abre a etapa de saúde sem repetir a geração", async () => {
  const execucao = { ...receipt("DADOS_INSUFICIENTES"), motivo: "PENDENCIA_LIMITACOES" };
  const fetcher = mount(async () => Response.json({ execucao, geracao: null }), "?solicitacao=" + id);
  expect((await screen.findByRole("alert")).textContent).toMatch(/dor, lesão ou limitação/);
  expect(screen.getByRole("link", { name: "Conferir meus dados de treino" }).getAttribute("href"))
    .toBe("/area/cliente/onboarding?etapa=saude");
  expect(fetcher.mock.calls.every(([, init]) => init.method !== "POST")).toBe(true);
});

test("cancelamento em voo não abre segunda geração", async () => {
  let state = "EM_EXECUCAO";
  let finish: (response: Response) => void = () => {};
  const pending = new Promise<Response>((resolve) => { finish = resolve; });
  const fetcher = mount(async (_, init) => {
    if (init.method === "POST") return pending;
    if (init.method === "DELETE") { state = "CANCELADA"; return Response.json(receipt(state)); }
    return Response.json({ execucao: receipt(state), geracao: null });
  });
  click("Solicitar geração");
  await screen.findByText("Geração em andamento");
  click("Cancelar solicitação");
  expect(await screen.findByText("Solicitação cancelada")).toBeTruthy();
  finish(Response.json(receipt("CANCELADA")));
  await waitFor(() => expect(screen.getByRole("button", { name: "Preparar nova solicitação" })).toBeTruthy());
  expect(fetcher.mock.calls.filter(([, init]) => init.method === "POST")).toHaveLength(1);
});

test("perda de autorização na consulta aborta geração concorrente", async () => {
  let finish!: (response: Response) => void;
  const pending = new Promise<Response>(resolve => { finish = resolve; });
  const fetcher = mount(async (_, init) => init.method === "POST" ? pending : new Response(null, { status: 401 }));
  click("Solicitar geração");
  await screen.findByText(/Seu acesso a esta solicitação/);
  expect(fetcher.mock.calls.find(([, init]) => init.method === "POST")?.[1].signal?.aborted).toBe(true);
  finish(Response.json(receipt()));
  expect(screen.queryByText("Ficha publicada")).toBeNull();
  expect(screen.queryByRole("button", { name: "Solicitar geração" })).toBeNull();
});

test("perda de autorização remove ficha e fontes do acompanhamento", async () => {
  let denied = false;
  mount(async () => denied ? new Response(null, { status: 403 }) : Response.json({ execucao: receipt(), geracao: sampleContext }), "?solicitacao=" + id);
  await screen.findByText("Movimento sintético");
  denied = true;
  click("Consultar estado salvo");
  await screen.findByRole("alert");
  expect(screen.queryByText("Movimento sintético")).toBeNull();
  expect(screen.queryByText("Literatura de teste")).toBeNull();
});

test("identificador desconhecido não dispara POST e URL maliciosa não vira link", async () => {
  const fetcher = mount(async () => new Response(null, { status: 404 }), "?solicitacao=" + id);
  await screen.findByRole("alert");
  expect(fetcher.mock.calls).toHaveLength(1);
  cleanup();
  const unsafe = structuredClone(sampleContext);
  unsafe.fontes[0].origem_url = "javascript:alert(1)";
  unsafe.fontes_alteradas = true;
  mount(async () => Response.json({ execucao: receipt(), geracao: unsafe }), "?solicitacao=" + id);
  await screen.findByText("Literatura de teste");
  expect(screen.queryByRole("link", { name: "Literatura de teste" })).toBeNull();
  expect(screen.getByText(/Uma fonte utilizada não está mais aprovada/)).toBeTruthy();
});
