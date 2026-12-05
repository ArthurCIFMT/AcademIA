import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { ClientBiometrics } from "./ClientBiometrics";

const path = "/api/v1/atendimento/clientes/aluno-teste/biometria";
const ready = {
  cadastrada: false, elegivel: true, disponivel: true, atualizada_em: null, pendencia: null,
};

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("oculta o envio quando o perfil do cliente está inabilitado", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => Response.json({ ...ready, elegivel: false })));
  render(<ClientBiometrics clientId="aluno-teste" csrf="csrf" />);
  expect(await screen.findByText(/exige um cliente habilitado/)).toBeTruthy();
  expect(screen.queryByLabelText("Selecionar foto")).toBeNull();
});

test("envia a foto por JSON e exibe somente o estado da referência", async () => {
  const fetchMock = vi.fn(async (url: string, options: RequestInit) => {
    expect(url).toBe(path);
    if (options.method !== "POST") return Response.json(ready);
    expect(options.headers).toMatchObject({ "X-CSRF-Token": "csrf", "Content-Type": "application/json" });
    expect(JSON.parse(String(options.body))).toEqual({ imagem_base64: "Zm90bw==" });
    return Response.json({ ...ready, cadastrada: true });
  });
  vi.stubGlobal("fetch", fetchMock);
  render(<ClientBiometrics clientId="aluno-teste" csrf="csrf" />);
  const createObjectURL = vi.fn(() => "blob:preview");
  const revokeObjectURL = vi.fn();
  vi.stubGlobal("URL", class extends URL {
    static createObjectURL = createObjectURL;
    static revokeObjectURL = revokeObjectURL;
  });
  expect(await screen.findAllByRole("button", { name: "Escolher foto" })).toHaveLength(1);
  expect(screen.queryByRole("button", { name: "Tirar foto" })).toBeNull();
  const file = new File(["foto"], "teste.jpg", { type: "image/jpeg" });
  fireEvent.change(screen.getByLabelText("Selecionar foto"), { target: { files: [file] } });
  expect(screen.getByText("Foto selecionada para envio · teste.jpg")).toBeTruthy();
  expect(screen.getByRole("img", { name: "Prévia da foto selecionada" }).getAttribute("src")).toBe("blob:preview");
  expect(createObjectURL).toHaveBeenCalledWith(file);
  fireEvent.click(screen.getByRole("button", { name: "Cadastrar foto" }));
  expect(await screen.findByText("Foto enviada. Referência facial cadastrada.")).toBeTruthy();
  expect(screen.queryByText(/Foto selecionada para envio/)).toBeNull();
  expect(screen.queryByRole("img")).toBeNull();
  expect(revokeObjectURL).toHaveBeenCalledWith("blob:preview");
});

test("retoma troca pendente sem reenviar a imagem", async () => {
  const fetchMock = vi.fn(async (url: string, options: RequestInit) => {
    if (url === path) return Response.json({ ...ready, cadastrada: true, pendencia: "TROCA" });
    expect(url).toBe(path + "/pendencia");
    expect(options.method).toBe("POST");
    expect(options.body).toBeUndefined();
    return Response.json({ ...ready, cadastrada: true });
  });
  vi.stubGlobal("fetch", fetchMock);
  render(<ClientBiometrics clientId="aluno-teste" csrf="csrf" />);
  fireEvent.click(await screen.findByRole("button", { name: "Verificar pendência" }));
  expect(await screen.findByText("Pendência verificada. Há uma referência confirmada.")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Substituir foto" })).toBeTruthy();
});

test("retém a foto selecionada após falha recuperável do provedor", async () => {
  const fetchMock = vi.fn(async (_url: string, options: RequestInit) =>
    options.method === "POST" ? new Response(null, { status: 503 }) : Response.json(ready));
  vi.stubGlobal("fetch", fetchMock);
  render(<ClientBiometrics clientId="aluno-teste" csrf="csrf" />);
  fireEvent.change(await screen.findByLabelText("Selecionar foto"), {
    target: { files: [new File(["foto"], "captura.jpg", { type: "image/jpeg" })] },
  });
  fireEvent.click(screen.getByRole("button", { name: "Cadastrar foto" }));
  expect(await screen.findByRole("alert")).toHaveProperty("textContent", expect.stringContaining("CompreFace está indisponível"));
  expect(await screen.findByText("Foto selecionada para envio · captura.jpg")).toBeTruthy();
  expect(screen.queryByText("Foto enviada. Referência facial cadastrada.")).toBeNull();
});
