const assert = require("node:assert/strict");
const path = require("node:path");
const dependencies = path.resolve(__dirname, "../../frontend/node_modules");
const { chromium, expect } = require(path.join(dependencies, "@playwright/test"));

async function verify() {
  const origin = process.env.ACADEMIA_SMOKE_ORIGIN;
  const browser = await chromium.launch({ channel: "msedge" });
  try {
    const page = await browser.newPage({ baseURL: origin, viewport: { width: 390, height: 844 } });
    await page.goto("/login");
    await page.getByLabel("E-mail", { exact: true }).fill(process.env.ACADEMIA_SMOKE_EMAIL);
    await page.getByLabel("Senha", { exact: true }).fill(process.env.ACADEMIA_SMOKE_PASSWORD);
    await page.getByRole("button", { name: "Entrar", exact: true }).click();
    await expect(page).toHaveURL(/\/area\/administracao(?:\/|$)/);

    await page.goto("/area/administracao/equipamentos");
    await page.getByRole("button", { name: "Cadastrar equipamento", exact: true }).click();
    const name = "Equipamento Sintético INF-05";
    await page.getByLabel("Nome", { exact: true }).fill(name);
    const input = page.getByLabel("Foto (JPG ou PNG)", { exact: true });
    async function choose() {
      const file = page.waitForEvent("filechooser");
      await input.click();
      return file;
    }
    await (await choose()).setFiles([]);
    await expect(input).toHaveValue("");
    await expect(page.getByRole("heading", { name: "Novo equipamento" })).toBeVisible();

    const encoded = await page.evaluate(() => {
      const canvas = document.createElement("canvas");
      canvas.width = canvas.height = 96;
      const context = canvas.getContext("2d");
      context.fillStyle = "#467354";
      context.fillRect(0, 0, 96, 96);
      return canvas.toDataURL("image/png").split(",")[1];
    });
    const file = await choose();
    let release;
    const held = new Promise(resolve => { release = resolve; });
    await page.route("**/api/v1/auth/session", async route => {
      await held;
      await route.continue();
    }, { times: 1 });
    const revalidationStarted = page.waitForRequest(r => r.url().endsWith("/auth/session"));
    const revalidationFinished = page.waitForResponse(r => r.url().endsWith("/auth/session"));
    try {
      await page.evaluate(() => window.dispatchEvent(new Event("focus")));
      await revalidationStarted;
      await file.setFiles({ name: "sintetico.png", mimeType: "image/png", buffer: Buffer.from(encoded, "base64") });
      await expect(input).toHaveValue(/sintetico\.png$/);
    } finally {
      release();
    }
    assert.equal((await revalidationFinished).status(), 200);
    await expect(input).toHaveValue(/sintetico\.png$/);
    await expect(page).toHaveURL(/\/area\/administracao\/equipamentos$/);

    await page.getByRole("button", { name: "Salvar equipamento", exact: true }).click();
    const photo = page.getByRole("img", { name: "Foto de " + name });
    await expect(photo).toBeVisible();
    const source = await photo.getAttribute("src");
    assert.ok(source);
    await page.reload();
    await expect(photo).toBeVisible();
    await photo.scrollIntoViewIfNeeded();
    await expect.poll(() => photo.evaluate(image => image.naturalWidth)).toBe(96);
    const storedPhoto = await page.request.get(source);
    assert.equal(storedPhoto.status(), 200);
    assert.equal(storedPhoto.headers()["content-type"], "image/png");
    const bytes = await storedPhoto.body();

    await page.getByRole("button", { name: "Editar " + name, exact: true }).click();
    await (await choose()).setFiles({ name: "invalida.jpg", mimeType: "image/jpeg", buffer: Buffer.from("inválida") });
    const rejected = page.waitForResponse(r => r.request().method() === "PUT" &&
      r.url().includes("/admin/equipamentos/"));
    await page.getByRole("button", { name: "Salvar equipamento", exact: true }).click();
    assert.equal((await rejected).status(), 422);
    await expect(page.getByRole("alert")).toContainText("use uma imagem JPG ou PNG válida");
    assert.deepEqual(await (await page.request.get(source)).body(), bytes);

    await page.goto("/equipamentos");
    await expect(photo).toBeVisible();
    await photo.scrollIntoViewIfNeeded();
    await expect.poll(() => photo.evaluate(image => image.naturalWidth)).toBe(96);
    console.log("Microsoft Edge " + browser.version() +
      " aprovado em 390 px: seletor, cancelamento, revalidação, PNG persistido e JPG inválido.");
  } finally {
    await browser.close();
  }
}

verify().catch(error => { console.error(error); process.exitCode = 1; });
