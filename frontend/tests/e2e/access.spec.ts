import { basename } from "node:path";
import { expect, test, type Page } from "@playwright/test";

import { fixture, signIn } from "./helpers";

const name = "Cliente seguranca";
const plan = "Plano experimental";
const person = fixture.usuarios.seguranca;

async function menu(page: Page, name: string) {
  const disclosure = page.locator(".site-mobile-menu summary");
  if (await disclosure.isVisible()) await disclosure.click();
  await page.getByRole("navigation", { name: "Seções da área", exact: true })
    .getByRole("link", { name, exact: true }).click();
}

const profilePhotoPath = "/api/v1/meu-perfil/foto";

async function capture(page: Page, name: string) {
  await page.screenshot({ path: process.env.ACADEMIA_E2E_OUTPUT + "/" + name + ".png", fullPage: true });
}

async function openProfilePhotoChooser(page: Page) {
  const event = page.waitForEvent("filechooser");
  await page.getByLabel("Selecionar foto de perfil").click();
  return event;
}

async function submitProfilePhoto(page: Page, status: number) {
  const response = page.waitForResponse(response =>
    response.url().endsWith(profilePhotoPath) && response.request().method() === "POST");
  await page.getByRole("button", { name: "Salvar foto", exact: true }).click();
  expect((await response).status()).toBe(status);
}

async function verifyProfilePhoto(page: Page, file: string) {
  await page.getByRole("link", { name: "Meu perfil", exact: true }).click();
  const pathname = new URL(page.url()).pathname;
  const input = page.getByLabel("Selecionar foto de perfil");
  const heading = page.getByRole("heading", { name: "Meu perfil", exact: true });
  const chooser = await openProfilePhotoChooser(page);
  let release = () => {};
  const pending = new Promise<void>(resolve => { release = resolve; });
  await page.route("**/api/v1/auth/session", async route => {
    await pending;
    await route.continue();
  }, { times: 1 });
  const requested = page.waitForRequest(request => request.url().endsWith("/auth/session"));
  const checked = page.waitForResponse(response => response.url().endsWith("/auth/session"));
  try {
    await page.evaluate(() => window.dispatchEvent(new Event("focus")));
    await requested;
    await expect(heading).toBeVisible();
    await chooser.setFiles(file);
    await expect(page.getByText(basename(file), { exact: true })).toBeVisible();
    await expect(input).toBeVisible();
  } finally {
    release();
  }
  expect((await checked).status()).toBe(200);
  await expect(heading).toBeVisible();
  expect(new URL(page.url()).pathname).toBe(pathname);
  await expect(page.getByRole("link", { name: "Meu perfil", exact: true })).toBeVisible();

  const cancelled = await openProfilePhotoChooser(page);
  await cancelled.setFiles([]);
  await expect(page.getByText(basename(file), { exact: true })).toBeVisible();
  await submitProfilePhoto(page, 204);
  await expect(page.getByText("Foto salva.", { exact: true })).toBeVisible();
  await page.reload();
  const avatar = page.getByRole("img", { name: "Minha foto de perfil" });
  await expect(avatar).toBeVisible();
  await expect.poll(() => avatar.evaluate((image: HTMLImageElement) => image.naturalWidth)).toBeGreaterThan(0);

  const current = await page.request.get(profilePhotoPath);
  expect(current.status()).toBe(200);
  const invalid = await openProfilePhotoChooser(page);
  await invalid.setFiles({ name: "invalida.jpg", mimeType: "image/jpeg", buffer: Buffer.from("imagem inválida") });
  await submitProfilePhoto(page, 422);
  await expect(page.getByRole("alert")).toContainText("Escolha uma foto JPEG ou PNG válida");
  expect(await (await page.request.get(profilePhotoPath)).body()).toEqual(await current.body());
  await expect(avatar).toBeVisible();
}

async function enter(page: Page, outcome: string) {
  await page.getByLabel("Selecionar foto", { exact: true }).setInputFiles((process.env.ACADEMIA_E2E_ACCESS_CAPTURE ?? process.env.ACADEMIA_E2E_ACCESS_PHOTO)!);
  await page.getByRole("button", { name: "Registrar entrada", exact: true }).click();
  await expect(page.getByText(outcome, { exact: true })).toBeVisible();
}

test("cliente móvel, atendente e administrador conferem matrícula, passagem e frequência", async ({ browser, baseURL }) => {
  const adminContext = await browser.newContext({ baseURL });
  const staffContext = await browser.newContext({ baseURL });
  const clientContext = await browser.newContext({
    baseURL, viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true,
  });
  const admin = await adminContext.newPage();
  const staff = await staffContext.newPage();
  const client = await clientContext.newPage();
  const today = new Intl.DateTimeFormat("sv-SE", { timeZone: "America/Sao_Paulo" }).format(new Date());
  try {
    await signIn(admin, fixture.usuarios.admin.email);
    await expect(admin.getByRole("heading", { name: "Indicadores da academia" })).toBeVisible();
    const metric = (label: string) => admin.locator(".dashboard-metric").filter({ hasText: label }).locator("dd");
    await expect(metric("Pessoas presentes agora")).toHaveText("0");
    await menu(admin, "Gerenciar planos");
    await admin.getByRole("button", { name: "Novo plano" }).click();
    await admin.getByLabel("Nome", { exact: true }).fill(plan);
    await admin.getByLabel("Duração em dias").fill("30");
    await admin.getByLabel("Entradas por dia").fill("1");
    await admin.getByLabel("Preço simulado em reais").fill("129,90");
    await admin.getByRole("button", { name: "Salvar plano" }).click();
    await expect(admin.getByText("Plano salvo.", { exact: true })).toBeVisible();

    await signIn(staff, fixture.usuarios.atendente.email);
    await verifyProfilePhoto(staff, process.env.ACADEMIA_E2E_ACCESS_PHOTO!);
    await menu(staff, "Clientes e convites");
    await expect(staff.getByRole("link", { name: "Frequência de " + name, exact: true }))
      .toHaveAttribute("data-variant", "secondary");
    await staff.getByRole("button", { name: "Matrícula e acesso de " + name, exact: true }).click();
    await expect(staff.getByText(/Nenhuma compra simulada registrada/)).toBeVisible();
    await expect(staff.getByRole("button", { name: "Registrar matrícula" })).toBeDisabled();
    const picker = staff.getByRole("button", { name: "Escolher foto", exact: true });
    await expect(picker).toHaveCount(1);
    await expect(staff.locator('input[type="file"]')).toHaveCount(1);
    const chooserPromise = staff.waitForEvent("filechooser");
    await picker.click();
    const chooser = await chooserPromise;
    await chooser.setFiles(process.env.ACADEMIA_E2E_ACCESS_PHOTO!);
    await expect(staff.getByText(/Foto selecionada para envio/)).toBeVisible();
    const revalidated = staff.waitForResponse(response => response.url().endsWith("/auth/session"));
    await staff.evaluate(() => window.dispatchEvent(new Event("focus")));
    expect((await revalidated).status()).toBe(200);
    await expect(staff.getByRole("heading", { name: "Matrícula e acesso" })).toBeVisible();
    await expect(staff.getByText(/Foto selecionada para envio/)).toBeVisible();
    const preview = staff.getByRole("img", { name: "Prévia da foto selecionada" });
    await expect(preview).toBeVisible();
    await expect(preview).toHaveJSProperty("complete", true);
    expect(await preview.evaluate((image: HTMLImageElement) => image.naturalWidth)).toBeGreaterThan(0);
    await staff.setViewportSize({ width: 375, height: 812 });
    await expect(preview).toBeVisible();
    expect(await staff.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    await staff.setViewportSize({ width: 1280, height: 720 });
    await staff.getByRole("button", { name: "Cadastrar foto", exact: true }).click();
    await expect(staff.getByText("Referência cadastrada", { exact: true })).toBeVisible();
    await staff.reload();
    await staff.getByRole("button", { name: "Matrícula e acesso de " + name, exact: true }).click();
    await expect(staff.getByText("Referência cadastrada", { exact: true })).toBeVisible();
    const planSelect = staff.getByRole("combobox", { name: "Plano", exact: true });
    await planSelect.selectOption({ label: plan + " · 30 dias" });
    await staff.getByLabel("Início", { exact: true }).fill(today);
    await staff.getByRole("button", { name: "Registrar matrícula" }).click();
    await expect(staff.getByText(/Matrícula registrada até/)).toBeVisible();
    await expect(staff.getByText(/Próximo ciclo de cobrança em/)).toBeVisible();

    await signIn(client, person.email);
    await verifyProfilePhoto(client, process.env.ACADEMIA_E2E_PROFILE_PNG!);
    const address = client.getByRole("region", { name: "Endereço", exact: true });
    const addressField = address.getByRole("textbox", { name: "Endereço (opcional)" });
    await expect(addressField).toHaveCount(0);
    await address.getByRole("button", { name: "Adicionar endereço" }).click();
    await addressField.fill("Rua de teste, 123");
    await address.getByRole("button", { name: "Salvar endereço" }).click();
    await expect(address.getByText("Rua de teste, 123", { exact: true })).toBeVisible();
    await expect(addressField).toHaveCount(0);
    await client.reload();
    await address.getByRole("button", { name: "Alterar endereço" }).click();
    await expect(addressField).toHaveValue("Rua de teste, 123");
    await addressField.fill("Alteração cancelada");
    await address.getByRole("button", { name: "Cancelar" }).click();
    await expect(address.getByText("Rua de teste, 123", { exact: true })).toBeVisible();
    await menu(client, "Minha frequência");
    await expect(client.getByText("Nenhuma visita registrada neste período.")).toBeVisible();
    await menu(client, "Lotação atual");
    await expect(client.getByRole("status")).toHaveText("0 pessoas presentes");
    expect(await client.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);

    await menu(staff, "Biometria catraca");
    await enter(staff, "Entrada registrada.");
    await expect(staff.getByText("Lotação atual · 1", { exact: true })).toBeVisible();
    await expect(staff.getByText(name, { exact: true })).toBeVisible();
    await client.getByRole("button", { name: "Atualizar lotação" }).click();
    await expect(client.getByRole("status")).toHaveText("1 pessoa presente");
    await capture(client, "val02-lotacao-375");
    const aggregate = await client.request.get("/api/v1/acesso/lotacao");
    expect(await aggregate.json()).toEqual({ total_presentes: 1 });
    await menu(client, "Minha frequência");
    const ownVisits = client.getByRole("list", { name: "Visitas confirmadas" });
    await expect(ownVisits.locator("time")).toHaveCount(1);
    await expect(ownVisits.getByText(/Saída/)).toHaveCount(0);
    expect(await client.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);

    await menu(admin, "Painel");
    await expect(metric("Clientes com matrícula vigente")).toHaveText("1");
    await expect(metric("Pessoas presentes agora")).toHaveText("1");
    await expect(admin.getByRole("list", { name: "Visitas por semana" }).getByRole("listitem").last().locator("strong")).toHaveText("1");
    await menu(admin, "Gerenciar clientes");
    await admin.getByRole("link", { name: "Frequência de " + name, exact: true }).click();
    await expect(admin.getByRole("heading", { name })).toBeVisible();
    const adminVisits = admin.getByRole("list", { name: "Visitas confirmadas" });
    await expect(adminVisits.locator("time")).toHaveCount(1);
    await expect(adminVisits.getByText(/Saída/)).toHaveCount(0);
    await client.goto("/area/administracao/clientes/frequencia/" + person.id);
    await expect(client.getByRole("heading", { name: "Acesso não permitido" })).toBeVisible();
    expect((await client.request.get("/api/v1/clientes/" + fixture.usuarios.manual.id + "/frequencia")).status()).toBe(403);

    const exitPanel = staff.getByRole("region", { name: "Saída da academia" });
    const exitButton = exitPanel.getByRole("button", { name: "Registrar saída", exact: true });
    const entryGroup = staff.getByRole("group", { name: "Foto para a entrada" });
    for (const width of [1280, 375]) {
      await staff.setViewportSize({ width, height: 812 });
      // Measure both rectangles in one layout after the viewport has settled.
      await expect(entryGroup).toBeVisible();
      await expect.poll(() => exitPanel.evaluate(panel => {
        const entry = panel.previousElementSibling?.querySelector("fieldset");
        return entry ? panel.getBoundingClientRect().top - entry.getBoundingClientRect().bottom : 0;
      })).toBeGreaterThan(0);
      expect(await staff.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
    }
    await exitButton.focus();
    await expect(exitButton).toBeFocused();
    await capture(staff, "val02-catraca-375");
    await exitButton.press("Enter");
    await expect(staff.getByText("Saída registrada.", { exact: true })).toBeVisible();
    await expect(staff.getByText("Lotação atual · 0", { exact: true })).toBeVisible();
    await staff.getByRole("button", { name: "Registrar saída", exact: true }).click();
    await expect(staff.getByText("Não há pessoas na academia para registrar uma saída.")).toBeVisible();
    await enter(staff, "O cliente já entrou nas últimas 12 horas.");
    await expect(staff.getByText("Lotação atual · 0", { exact: true })).toBeVisible();
    await menu(staff, "Clientes e convites");
    await staff.getByRole("link", { name: "Frequência de " + name, exact: true }).click();
    const visits = staff.getByRole("list", { name: "Visitas confirmadas" });
    await expect(visits.getByRole("listitem")).toHaveCount(1);
    await expect(visits.locator("time")).toHaveCount(1);
    await admin.getByRole("button", { name: "Consultar frequência" }).click();
    await expect(admin.getByRole("list", { name: "Visitas confirmadas" }).locator("time")).toHaveCount(1);
    await menu(admin, "Lotação atual");
    await expect(admin.getByRole("status")).toHaveText("0 pessoas presentes");
    await menu(admin, "Painel");
    await expect(metric("Pessoas presentes agora")).toHaveText("0");
    await admin.setViewportSize({ width: 375, height: 812 });
    await expect(admin.getByRole("combobox", { name: "Dia para detalhar" })).toBeVisible();
    expect(await admin.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);

    await menu(admin, "Gerenciar clientes");
    await admin.getByRole("link", { name: "Pagamentos de " + name, exact: true }).click();
    await admin.getByRole("button", { name: "Registrar pagamento" }).click();
    await admin.getByLabel("Valor em reais", { exact: true }).fill("149,90");
    await admin.getByLabel("Data do pagamento", { exact: true }).fill(today);
    await admin.getByRole("combobox", { name: "Forma de pagamento" }).selectOption("PIX");
    await admin.getByLabel("Referência fictícia do pagamento", { exact: true }).fill("MEM00-EXEMPLO-EDGE");
    await admin.getByRole("button", { name: "Salvar registro" }).click();
    await expect(admin.getByText("Pagamento registrado.", { exact: true })).toBeVisible();
    await expect(admin.getByText("Confirmado", { exact: true })).toBeVisible();

    await admin.getByRole("button", { name: "Corrigir", exact: true }).click();
    await admin.getByLabel("Valor em reais", { exact: true }).fill("129,90");
    await admin.getByLabel("Motivo", { exact: true }).fill("Correção de valor de teste.");
    await admin.getByRole("button", { name: "Salvar registro" }).click();
    await expect(admin.getByText("Correção registrada. O pagamento anterior permanece no histórico.")).toBeVisible();
    await expect(admin.getByText("Anulado", { exact: true })).toHaveCount(1);

    await admin.getByRole("button", { name: "Anular", exact: true }).click();
    await admin.getByLabel("Motivo", { exact: true }).fill("Anulação de teste.");
    await admin.getByRole("button", { name: "Confirmar anulação" }).click();
    await expect(admin.getByText("Anulado", { exact: true })).toHaveCount(2);

    await menu(admin, "Gerenciar clientes");
    await admin.getByRole("link", { name: "Cobranças de " + name, exact: true }).click();
    await admin.getByRole("button", { name: "Nova cobrança" }).click();
    await admin.getByLabel("Competência", { exact: true }).fill(today.slice(0, 7));
    await admin.getByLabel("Vencimento", { exact: true }).fill(today);
    await admin.getByLabel("Valor em reais", { exact: true }).fill("95,50");
    const membership = admin.getByRole("combobox", { name: /Matrícula vinculada/ });
    await expect(membership.getByRole("option", { name: new RegExp(plan) })).toBeAttached();
    await membership.selectOption({ index: 1 });
    await admin.getByRole("button", { name: "Salvar cobrança" }).click();
    await expect(admin.getByText("Cobrança salva.", { exact: true })).toBeVisible();

    await client.goto("/area/cliente");
    await expect(client.getByRole("heading", { name: "Área do cliente" })).toBeVisible();
    await menu(client, "Minhas cobranças");
    await expect(client.getByText("Em aberto", { exact: true })).toBeVisible();
    await expect(client.getByRole("button", { name: "Editar" })).toHaveCount(0);
    await admin.getByRole("link", { name: "Registrar pagamento", exact: true }).click();
    await admin.getByLabel("Valor em reais", { exact: true }).fill("95,50");
    await admin.getByRole("combobox", { name: "Forma de pagamento" }).selectOption("PIX");
    await admin.getByLabel("Referência fictícia do pagamento", { exact: true }).fill("FIN01-EXEMPLO-EDGE");
    await admin.getByRole("button", { name: "Salvar registro" }).click();
    await expect(admin.getByText("Pagamento registrado.", { exact: true })).toBeVisible();
    await admin.getByRole("link", { name: "Voltar às cobranças", exact: true }).click();
    await expect(admin.getByText("Quitada", { exact: true })).toBeVisible();
    await client.reload();
    await expect(client.getByText("Quitada", { exact: true })).toBeVisible();

    const purchaseSummary = "/api/v1/atendimento/clientes/" + person.id + "/ultima-compra-simulada";
    expect((await client.request.get(purchaseSummary)).status()).toBe(403);
    await menu(staff, "Clientes e convites");
    await staff.getByRole("searchbox", { name: "Nome ou e-mail" }).fill(person.email);
    await staff.getByRole("button", { name: "Pesquisar" }).click();
    await staff.getByRole("button", { name: "Matrícula e acesso de " + name, exact: true }).click();
    await staff.getByRole("button", { name: "Registrar pagamento do plano", exact: true }).click();
    const paidPlan = staff.getByRole("combobox", { name: "Plano pago", exact: true });
    await paidPlan.selectOption({ index: 1 });
    await expect(staff.getByLabel("Valor recebido")).toHaveValue("129.90");
    await staff.getByRole("button", { name: "Confirmar pagamento do plano" }).click();
    await expect(staff.getByText("Pagamento do plano registrado.")).toBeVisible();
    await expect(staff.getByText(/Plano experimental · Confirmada/)).toBeVisible();
    await expect(staff.getByRole("list", { name: "Histórico de matrículas" }).getByRole("listitem")).toHaveCount(1);

    await client.goto("/area/cliente/compra-simulada");
    await expect(client).toHaveURL(/\/area\/cliente\/cobrancas$/);
    await expect(client.getByRole("heading", { name: "Minhas cobranças" })).toBeVisible();
    const receipt = client.getByRole("list", { name: "Pagamentos de planos" }).getByRole("listitem");
    await expect(receipt.getByRole("heading", { name: plan })).toBeVisible();
    await expect(receipt.getByText(/Valor simulado.*129,90/)).toBeVisible();
    await client.reload();
    await expect(receipt.getByText("Confirmado", { exact: true })).toBeVisible();
    await expect(receipt.getByText(/Referência|[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}/i)).toHaveCount(0);
    await expect(client.getByRole("link", { name: "Simular compra de plano" })).toHaveCount(0);
    await capture(client, "val02-recibo-375");
    await staff.getByRole("link", { name: "Frequência", exact: true }).click();
    await expect(staff.getByRole("list", { name: "Visitas confirmadas" }).locator("time")).toHaveCount(1);
    await staff.getByRole("link", { name: "Voltar à lista de clientes" }).click();
    await expect(staff.getByRole("heading", { name: "Matrícula e acesso" })).toBeVisible();
    await staff.getByRole("button", { name: "Voltar à lista", exact: true }).click();
    await staff.reload();
    await expect(staff.getByRole("searchbox", { name: "Nome ou e-mail" })).toHaveValue(person.email);
    await menu(admin, "Painel");
    await expect(admin.getByRole("heading", { name: "Financeiro simulado" })).toBeVisible();
    const finance = admin.getByRole("list", { name: "Valores financeiros do período" });
    const received = finance.getByRole("listitem").filter({ hasText: "Pagamentos recebidos" });
    const period = admin.getByRole("combobox", { name: "Período financeiro" });
    await period.selectOption("total");
    await expect(received.locator("strong")).not.toHaveText(/R\$\s*0,00/);
    const plot = admin.getByRole("list", { name: "Visitas por semana" }).getByRole("listitem").last();
    for (const width of [375, 1280]) {
      await admin.setViewportSize({ width, height: 812 });
      expect(await admin.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
      expect((await plot.locator(".dashboard-chart-fill").boundingBox())!.height).toBeGreaterThan(0);
      expect((await received.locator(".dashboard-chart-fill").boundingBox())!.width).toBeGreaterThan(0);
      await capture(admin, "val02-painel-" + width);
    }
  } finally {
    await Promise.all([adminContext.close(), staffContext.close(), clientContext.close()]);
  }
});
