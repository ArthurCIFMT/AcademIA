import { randomUUID } from "node:crypto";
import { expect, test } from "@playwright/test";
import { completeOnboarding, fixture, generate, mailLink, manualEditor, mutate, publishManual, review, signIn } from "./helpers";

test("onboarding, ficha manual, treino realizado e indisponibilidade de IA no Compose", async ({ browser, baseURL }) => {
  const admin = await browser.newPage({ baseURL });
  const coach = await browser.newPage({ baseURL });
  const client = await browser.newPage({ baseURL, viewport: { width: 390, height: 844 } });
  const person = fixture.usuarios.manual;
  const exercise = "Rosca de bíceps com halteres";

  await signIn(admin, fixture.usuarios.admin.email);
  const start = new Date(Date.now() + 48 * 3600000);
  const end = new Date(start.getTime() + 45 * 60000);
  const className = "Aula sintética INF-07 " + fixture.sufixo;
  const createdClass = await mutate(admin, "/v1/admin/aulas", {
    solicitacao_id: randomUUID(), nome: className, inicio: start.toISOString(), fim: end.toISOString(),
  });
  expect(createdClass.status()).toBe(201);
  const invitation = await mutate(admin, "/v1/onboarding/clientes/" + person.id + "/convite", { solicitacao_id: randomUUID() });
  expect(invitation.status()).toBe(201);
  await client.goto(await mailLink(person.email, "/onboarding/convite"));
  await client.getByRole("button", { name: "Abrir formulário", exact: true }).click();
  await completeOnboarding(client);
  await expect(client.getByText(/Onboarding concluído/)).toBeVisible();
  await signIn(client, person.email);
  const agenda = await client.request.get("/api/v1/aulas");
  expect(agenda.status()).toBe(200);
  expect((await agenda.json()).itens.some((row: {nome: string}) => row.nome === className)).toBeTruthy();
  expect((await mutate(client, "/v1/admin/aulas", { nome: "Negado" })).status()).toBe(403);

  await signIn(coach, fixture.usuarios.instrutor.email);
  await manualEditor(coach, person.id, exercise);
  const published = await publishManual(coach);
  expect(published.treino.parecer.estado).toBe("PENDENTE");
  await client.goto("/area/cliente/treinos");
  await expect(client.getByText(exercise, { exact: true })).toBeVisible();
  await expect(client.getByText(/Parecer.*Pendente/)).toBeVisible();
  const sessions = client.getByRole("region", { name: "Sessões de treino" });
  await sessions.getByRole("button", { name: /^Iniciar sessão/ }).click();
  await sessions.getByLabel("Carga usada (kg)").first().fill("12,50");
  await sessions.getByLabel("Total de repetições realizadas").first().fill("8");
  await sessions.getByRole("button", { name: "Marcar como feito", exact: true }).first().click();
  await expect(sessions.getByRole("button", { name: "Desmarcar feito" })).toBeVisible();
  await client.reload();
  await sessions.getByRole("button", { name: "Histórico de sessões", exact: true }).click();
  await sessions.getByRole("button", { name: /^Sessão 1 · / }).click();
  await expect(sessions.getByLabel("Total de repetições realizadas").first()).toHaveValue("8");
  await expect(sessions.getByRole("button", { name: "Desmarcar feito" })).toBeVisible();

  await review(coach, person.id, published.treino.ficha.id, "ACEITO");
  const answer = await mutate(client, "/v1/ia/chat", { solicitacao_id: randomUUID(), mensagem: "Como faço a rosca bíceps?" });
  expect(answer.status()).toBe(200);
  const failure = await answer.json();
  expect(failure.resposta).toBeNull();
  expect(failure.motivo).toBe("CREDENCIAL_AUSENTE");
  const gen = await generate(client);
  expect(gen.estado).toMatch(/FALHA|INDISPONIVEL/);
  expect(gen.versao_publicada_id).toBeNull();
  await client.goto("/area/cliente/treinos");
  await expect(client.getByText(exercise, { exact: true })).toBeVisible();
  expect(await client.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
});
