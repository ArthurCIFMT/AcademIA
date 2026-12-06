/* Abre a SPA e o mostruário React com fixtures, sem iniciar backend ou LLM. */
const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");
const fs = require("node:fs/promises");
const http = require("node:http");
const path = require("node:path");
const { once } = require("node:events");
const { pathToFileURL } = require("node:url");
const { fixtures, cases } = require("./verificar-ux01.cjs");
const demonstration = require("../../database/seeds/catalogo-demonstracao-v1.json");

const frontend = path.resolve(__dirname, "../../frontend");
const deps = path.join(frontend, "node_modules");
const { chromium } = require(path.join(deps, "playwright"));
const [dist, output] = process.argv.slice(2).map(value => path.resolve(value));
const preview = "/src/ui/preview/index.html";
const widths = [320, 390, 768, 1440];
const mime = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".webp": "image/webp", ".txt": "text/plain" };
const admin = ["ADMINISTRADOR"];
const samples = [
  ...cases,
  ["inicio", "/", [], "AcademIA"],
  ["editor", "/area/instrutor/clientes/cliente/treinos", ["INSTRUTOR"], "Cliente de exemplo"],
  ["atendimento", "/area/atendimento/clientes", ["ATENDENTE"], "cliente@example.test"],
  ["funcionarios", "/area/administracao/funcionarios", admin, "Atendente de exemplo"],
  ["designacoes", "/area/administracao/designacoes?cliente=cliente", admin, "Responsável atual: Nenhum"],
  ["inventario", "/area/administracao/equipamentos", admin, "Remo de exemplo"],
  ["exercicios", "/area/administracao/exercicios", admin, "Remada de exemplo"],
  ["catalogo-publico", "/equipamentos", [], "Remo de exemplo"],
  ["catalogo-cliente", "/area/cliente/equipamentos", ["CLIENTE"], "Remo de exemplo"],
  ["agenda-publica", "/aulas", [], "Pilates de exemplo"],
  ["agenda-cliente", "/area/cliente/aulas", ["CLIENTE"], "Pilates de exemplo"],
  ["agenda-administracao", "/area/administracao/aulas", admin, "Pilates de exemplo"],
];
const actions = {
  entrada: "Entrar", onboarding: "Concluir onboarding", duvida: "Enviar dúvida",
  quota: "Consultar estado salvo", ficha: "Exportar ficha em JSON", parecer: "Registrar parecer",
  cadastro: "Cadastrar cliente", atendimento: "Cadastrar cliente",
  funcionarios: "Cadastrar funcionário", designacoes: "Buscar instrutor",
  inventario: "Cadastrar equipamento", exercicios: "Cadastrar exercício",
  editor: "Novo rascunho manual",
  "agenda-administracao": "Cadastrar aula",
};
const rows = (...itens) => ({ itens, pagina: 1, limite: 20, total: itens.length });
const equipment = { id: "remo", nome: "Remo de exemplo", categoria: "Cardio",
  descricao: "Equipamento sintético", imagem_url: null, ativo: true, operacional: true, revisao: 1 };
const seedEquipment = { ...equipment, id: "c53f067e-e818-50b2-bbcd-779e99453bed",
  nome: "Esteira ergométrica", categoria: "Cardiorrespiratório" };
const uploadedPhotoPath = "/api/v1/equipamentos/remo/imagem";
const unavailablePhotoPath = "/api/v1/equipamentos/bicicleta/imagem";
const resource = { id: equipment.id, nome: equipment.nome, disponivel: true };
const scheduledClass = { id: "aula", nome: "Pilates de exemplo",
  inicio: "2030-02-02T02:30:00Z", fim: "2030-02-02T03:15:00Z",
  descricao: "Aula de exemplo." };
const directoryFixtures = {
  "/api/v1/aulas": rows(scheduledClass),
  "/api/v1/admin/aulas": rows(
    { ...scheduledClass, estado: "AGENDADA", revisao: 1 },
    { ...scheduledClass, id: "cancelada", nome: "Alongamento de exemplo", estado: "CANCELADA", revisao: 2 },
  ),
  "/api/v1/funcionarios": rows({ id: "atendente", nome: "Atendente de exemplo", papeis: ["ATENDENTE"], ativo: true }),
  "/api/v1/designacoes/clientes/cliente": { cliente: { id: "cliente", nome: "Cliente de exemplo" },
    cliente_elegivel: true, vigente: null, instrutor_ativo: false, historico: rows() },
  "/api/v1/designacoes/instrutores": rows({ id: "instrutor", nome: "Instrutor de exemplo", email: "instrutor@example.test" }),
  "/api/v1/admin/equipamentos": rows(equipment),
  "/api/health": { status: "ok" },
  "/api/v1/equipamentos": rows({ ...equipment, imagem_url: uploadedPhotoPath }, seedEquipment,
    { ...equipment, id: "bicicleta", nome: "Bicicleta de exemplo", imagem_url: unavailablePhotoPath },
    { ...equipment, id: "banco", nome: "Banco de exemplo" }),
  "/api/v1/exercicios": rows({ id: "remada", nome: "Remada de exemplo", descricao: "Exercício sintético",
    grupo_muscular: "Costas", ativo: true, elegivel: true, dispensa_equipamento: false, combinacoes: [[resource]] }),
  "/api/v1/exercicios/recursos": [resource],
  "/api/v1/treinos/clientes/cliente/contexto": { cliente_nome: "Cliente de exemplo", onboarding: { id: "onboarding", numero: 1 },
    avaliacoes: [], equipamentos: [resource], versao_atual_id: null, exercicios: [{
      id: "remada", nome: "Remada de exemplo", combinacoes_disponiveis: [["remo"]],
    }] },
  "/api/v1/treinos/clientes/cliente/versoes": rows(),
};

async function build() {
  process.env.VITE_API_BASE_URL = "/api";
  process.env.VITE_CORPUS_MAINTENANCE_ENABLED = "false";
  const vite = await import(pathToFileURL(require.resolve("vite", { paths: [frontend] })).href);
  await vite.build({
    root: frontend, configFile: path.join(frontend, "vite.config.ts"),
    build: { outDir: dist, emptyOutDir: false, rollupOptions: {
      input: { app: path.join(frontend, "index.html"), preview: path.join(frontend, preview.slice(1)) },
    } },
  });
}

function serve() {
  return http.createServer(async (request, response) => {
    try {
      const { pathname } = new URL(request.url, "http://127.0.0.1");
      const file = path.resolve(dist, path.extname(pathname) ? pathname.slice(1) : "index.html");
      if (!file.startsWith(dist + path.sep)) return response.writeHead(404).end();
      const content = await fs.readFile(file);
      response.writeHead(200, {
        "Content-Type": (mime[path.extname(file)] ?? "application/octet-stream") + "; charset=utf-8",
        "Content-Security-Policy": "default-src 'self'; style-src 'self'; frame-ancestors 'none'",
      }).end(content);
    } catch {
      if (!response.headersSent) response.writeHead(404);
      response.end();
    }
  });
}

async function withPage(browser, origin, width, roles, inspect) {
  const page = await browser.newPage({ viewport: { width, height: width <= 390 ? 844 : 1000 },
    hasTouch: width <= 390, deviceScaleFactor: 1 });
  const unexpected = [];
  page.on("pageerror", error => unexpected.push(error.message));
  await page.route("**/*", async route => {
    const { pathname, origin: target, hostname } = new URL(route.request().url());
    if (target !== origin) {
      if (hostname !== "me.kis.v2.scr.kaspersky-labs.com") unexpected.push(target);
      return route.abort();
    }
    if (!pathname.startsWith("/api/")) return route.continue();
    if (roles === null || route.request().method() !== "GET") {
      unexpected.push(pathname);
      return route.abort();
    }
    if (pathname === "/api/v1/auth/session") return roles.length
      ? route.fulfill({ json: { user_id: "cliente", roles, csrf_token: "sintetico", expires_at: "2099-01-01T00:00:00Z" } })
      : route.fulfill({ status: 401, json: {} });
    if (pathname === uploadedPhotoPath) return route.fulfill({
      path: path.join(dist, "images/equipamento-remo.webp"), contentType: "image/webp",
    });
    if (pathname === unavailablePhotoPath) return route.fulfill({ status: 404 });
    if (Object.hasOwn(directoryFixtures, pathname)) return route.fulfill({ json: directoryFixtures[pathname] });
    if (Object.hasOwn(fixtures, pathname)) return route.fulfill({ json: fixtures[pathname] });
    unexpected.push(pathname);
    return route.fulfill({ status: 404, json: {} });
  });
  try {
    const result = await inspect(page);
    assert.deepEqual(unexpected, [], `Conexão ou erro inesperado: ${page.url()}`);
    return result;
  } finally {
    await page.close();
  }
}

async function assertReflow(page, width, scenario) {
  const metrics = await page.evaluate(() => ({
    scroll: document.documentElement.scrollWidth, viewport: innerWidth,
  }));
  assert.equal(metrics.viewport, width);
  if (metrics.scroll > width) {
    const overflow = await page.evaluate(() => [...document.querySelectorAll("body *")]
      .filter(element => element.getBoundingClientRect().right > innerWidth + 1)
      .slice(0, 8).map(element => element.tagName + "." + element.className));
    assert.fail(`Rolagem da página: ${scenario} (${width} → ${metrics.scroll} px): ${overflow.join(", ")}`);
  }
}

async function checkSkipLink(page) {
  const skip = page.getByRole("link", { name: "Ir para o conteúdo" });
  await skip.focus();
  assert.ok(await skip.evaluate(element => {
    const style = getComputedStyle(element);
    return style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0;
  }), "Foco sem indicação visível no atalho");
  await skip.press("Enter");
  assert.ok(await page.getByRole("main").evaluate(element => element === document.activeElement),
    "O atalho não moveu o foco ao conteúdo");
}

async function capture(page, name, files) {
  await page.screenshot({ path: path.join(output, name), fullPage: true });
  files.push(name);
}

async function checkNavigationWords(locator, label) {
  const broken = await locator.evaluateAll(links => links.flatMap(link => {
    const node = link.firstChild;
    if (!node || node.nodeType !== Node.TEXT_NODE) return [];
    const bounds = link.getBoundingClientRect();
    const range = document.createRange();
    return [...node.textContent.matchAll(/\S+/gu)].flatMap(word => {
      range.setStart(node, word.index);
      range.setEnd(node, word.index + word[0].length);
      const rects = [...range.getClientRects()];
      return rects.length !== 1 || rects.some(rect => rect.left < bounds.left - 1 || rect.right > bounds.right + 1)
        ? [word[0]] : [];
    });
  }));
  assert.deepEqual(broken, [], `Rótulos partidos ou cortados: ${label}`);
}

async function checkEnlargedNavigation(page, width) {
  const shortcuts = page.getByRole("navigation", { name: "Atalhos da área" });
  const links = shortcuts.getByRole("link");
  assert.ok(await links.count() >= 2, "Atalhos esperados na área do cliente");
  await checkNavigationWords(links, `atalhos a ${width} px`);
  const summary = page.locator(".site-mobile-menu summary");
  await summary.press("Enter");
  const area = page.getByRole("navigation", { name: "Seções da área" });
  await area.waitFor();
  await checkNavigationWords(area.getByRole("link"), `menu aberto a ${width} px`);
  await assertReflow(page, width, "menu aberto com texto a 200%");
  await page.keyboard.press("Tab");
  const link = area.getByRole("link").first();
  await link.waitFor();
  assert.ok(await link.evaluate(element => {
    const style = getComputedStyle(element);
    return element === document.activeElement && style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0;
  }), "O teclado deve entrar no menu com foco visível");
  await page.keyboard.press("Escape");
  assert.ok(await area.isHidden(), "Escape deve recolher o menu");
  assert.ok(await summary.evaluate(element => element === document.activeElement), "O foco deve voltar ao menu");
}

// Usa as mesmas chaves de demonstração e o UUIDv5 da rotina Python de seed.
function demoId(key) {
  const hash = createHash("sha1").update(Buffer.from("6ba7b8119dad11d180b400c04fd430c8", "hex"))
    .update("seed.catalogo.demonstracao.v1/" + key).digest().subarray(0, 16);
  hash[6] = (hash[6] & 0x0f) | 0x50;
  hash[8] = (hash[8] & 0x3f) | 0x80;
  const hex = hash.toString("hex");
  return [hex.slice(0, 8), hex.slice(8, 12), hex.slice(12, 16), hex.slice(16, 20), hex.slice(20)].join("-");
}

async function inspectDemonstrationCatalog(browser, origin, width, files) {
  const items = demonstration.equipamentos.map(({ chave, ...item }) => ({
    ...item, id: demoId(chave), imagem_url: null,
  })).sort((first, second) => first.nome.localeCompare(second.nome, "pt-BR"));
  await withPage(browser, origin, width, [], async page => {
    await page.route(/\/api\/v1\/equipamentos\?pagina=1$/,
      route => route.fulfill({ json: rows(...items) }));
    await page.goto(origin + "/equipamentos");
    const catalog = page.getByRole("list", { name: "Equipamentos disponíveis" });
    await catalog.waitFor();
    const images = catalog.getByRole("img");
    assert.equal(await images.count(), items.length);
    assert.equal(await catalog.getByText("Imagem ilustrativa", { exact: true }).count(), items.length);
    assert.equal(await catalog.getByRole("img", { name: /^Ilustração de / }).count(), 6);
    for (const image of await images.all()) {
      await image.scrollIntoViewIfNeeded();
      await image.evaluate(element => element.decode());
      assert.ok(await image.evaluate(element => element.naturalWidth > 0));
    }
    await assertReflow(page, width, "catálogo de demonstração");
    await page.evaluate(() => window.scrollTo(0, 0));
    await capture(page, "catalogo-publico-" + width + ".png", files);
  });
}

async function inspectCatalog(page) {
  const real = page.getByRole("img", { name: "Foto de Remo de exemplo" });
  const example = page.getByRole("img", { name: "Foto de Esteira ergométrica" });
  for (const [image, src] of [[real, uploadedPhotoPath], [example, "/images/equipamento-esteira.webp"]]) {
    await image.scrollIntoViewIfNeeded();
    assert.equal(await image.getAttribute("src"), src);
    await image.evaluate(element => element.decode());
    assert.ok(await image.evaluate(element => element.naturalWidth > 0));
  }
  assert.equal(await page.getByText("Imagem ilustrativa", { exact: true }).count(), 1);
  await page.getByRole("heading", { name: "Bicicleta de exemplo" }).scrollIntoViewIfNeeded();
  await page.getByText("Foto indisponível", { exact: true }).waitFor();
  await page.getByText("Foto não cadastrada", { exact: true }).waitFor();
  const credits = page.getByRole("link", { name: "Créditos das imagens" });
  const response = await page.request.get(await credits.evaluate(element => element.href));
  assert.equal(response.status(), 200);
  assert.match(await response.text(), /Wikimedia Commons|commons\.wikimedia\.org/);
  await page.evaluate(() => window.scrollTo(0, 0));
}

async function checkIllustrationContrast(page, width) {
  const selector = ".site-welcome h1, .site-welcome > p, .site-entry-links a:not(:first-child), .site-service-status p";
  const text = page.locator(selector);
  const labels = await text.evaluateAll(elements => elements.map(element => {
    const range = document.createRange();
    range.selectNodeContents(element);
    const areas = Array.from(range.getClientRects(), rect => ({
      x: rect.x + scrollX, y: rect.y + scrollY, width: rect.width, height: rect.height,
    }));
    const { color } = getComputedStyle(element);
    element.style.visibility = "hidden";
    return { name: element.textContent.trim(), color, areas };
  }));
  try {
    const screenshot = await page.screenshot({ fullPage: true });
    return await page.evaluate(async ({ labels, screenshot, width }) => {
      const png = await createImageBitmap(new Blob([new Uint8Array(screenshot)], { type: "image/png" }));
      const canvas = document.createElement("canvas");
      canvas.width = png.width;
      canvas.height = png.height;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(png, 0, 0);
      const brightness = (red, green, blue) => [red, green, blue]
        .map(channel => channel / 255)
        .map(channel => channel <= .04045 ? channel / 12.92 : ((channel + .055) / 1.055) ** 2.4)
        .reduce((total, channel, index) => total + channel * [.2126, .7152, .0722][index], 0);
      let minimum = Infinity;
      for (const label of labels) {
        const channels = label.color.match(/\d+/g).slice(0, 3).map(Number);
        const foreground = brightness(...channels);
        for (const area of label.areas) {
          const pixels = ctx.getImageData(Math.ceil(area.x), Math.ceil(area.y),
            Math.max(1, Math.floor(area.width)), Math.max(1, Math.floor(area.height))).data;
          for (let i = 0; i < pixels.length; i += 4) {
            const background = brightness(pixels[i], pixels[i + 1], pixels[i + 2]);
            const ratio = (Math.max(foreground, background) + .05) / (Math.min(foreground, background) + .05);
            if (ratio < 4.5) throw new Error("Contraste de " + label.name + " a " + width + " px: " + ratio.toFixed(2));
            minimum = Math.min(minimum, ratio);
          }
        }
      }
      return Number(minimum.toFixed(2));
    }, { labels, screenshot: [...screenshot], width });
  } finally {
    await text.evaluateAll(elements => elements.forEach(element => element.style.removeProperty("visibility")));
  }
}

async function inspectIllustration(page, width, name) {
  const surface = page.locator(name === "inicio" ? ".site-welcome" : ".site-login .access-intro");
  const expected = name === "inicio" && width >= 768 ? "/images/academia.webp" : "/images/academia-mobile.webp";
  const actual = await surface.evaluate(element => {
    const [, href] = getComputedStyle(element).backgroundImage.match(/url\("([^"]+)"\)/);
    return new URL(href).pathname;
  });
  assert.equal(actual, expected);
  assert.equal(await surface.evaluate(async (_, source) => {
    const asset = new Image();
    asset.src = source;
    await asset.decode();
    return asset.naturalWidth > 0;
  }, actual), true);
  assert.equal(await surface.getByRole("img").count(), 0);
  if (name === "inicio") await page.getByText("Sistema disponível.").waitFor();
}

async function inspectApp(browser, origin, width, sample, files, artContrast) {
  const [name, url, roles, marker] = sample;
  await withPage(browser, origin, width, roles, async page => {
    await page.goto(origin + url);
    if (name === "onboarding") {
      const physical = page.getByRole("button", { name: "Dados físicos", exact: true });
      const height = page.getByLabel("Altura (cm)", { exact: true });
      await physical.or(height).waitFor({ timeout: 8000 });
      if (await physical.isVisible()) {
        await physical.press("Enter");
        await height.waitFor();
        await assertReflow(page, width, "onboarding em edição");
        await page.getByRole("button", { name: "Revisão", exact: true }).press("Enter");
      }
    }
    const content = name === "entrada" ? page.getByLabel(marker, { exact: true }) : name === "onboarding"
      ? page.getByText("Altura (cm)", { exact: true }) : name === "inicio"
        ? page.getByRole("heading", { name: marker, exact: true }) : page.getByText(marker).first();
    await content.waitFor({ timeout: 8000 });
    const catalog = name.startsWith("catalogo-");
    const illustrated = name === "inicio" || name === "entrada";
    if (catalog) await inspectCatalog(page);
    if (illustrated) await inspectIllustration(page, width, name);
    if (name === "inicio") artContrast[width] = await checkIllustrationContrast(page, width);
    await assertReflow(page, width, name);
    if (width === 390) await checkSkipLink(page);
    const action = actions[name] ? page.getByRole("button", { name: actions[name], exact: true }) : null;
    if (action) {
      await action.waitFor({ timeout: 3000 });
      const bounds = await action.boundingBox();
      assert.ok(bounds.width >= 44 && bounds.height >= 44, `Alvo principal menor que 44 px em ${name}`);
    }
    const formFields = { cadastro: "Data de nascimento", atendimento: "Data de nascimento",
      funcionarios: "Data de admissão", inventario: "Foto (JPG ou PNG)", exercicios: "Descrição do movimento",
      "agenda-administracao": "Data de início" };
    if (formFields[name]) {
      await action.click();
      await page.getByLabel(formFields[name], { exact: true }).waitFor();
      if (name === "exercicios") {
        await page.getByRole("button", { name: "Adicionar alternativa" }).click();
        await page.getByRole("checkbox", { name: equipment.nome, exact: true }).waitFor();
      }
      await assertReflow(page, width, name + " aberto");
    }
    if (name === "editor") {
      await action.press("Enter");
      await page.getByRole("button", { name: "Adicionar dia" }).press("Enter");
      await page.getByRole("button", { name: "Adicionar exercício" }).press("Enter");
      await page.getByLabel("Exercício", { exact: true }).selectOption("remada");
      for (const label of ["Remover exercício", "Remover dia"]) {
        const remove = page.getByRole("button", { name: label, exact: true });
        assert.equal(await remove.getAttribute("data-variant"), "danger");
      }
      await assertReflow(page, width, "editor com dia e exercício");
    }
    if ((width === 390 || width === 1440) && (cases.some(([key]) => key === name) || name === "editor" || name.startsWith("agenda-") || name === "catalogo-cliente" || illustrated)) {
      await capture(page, name + "-" + width + ".png", files);
    }
    if (width === 320 || width === 390) {
      await page.evaluate(() => { document.documentElement.style.fontSize = "200%"; });
      await assertReflow(page, width, name + " com texto a 200%");
      if (illustrated && width === 320) {
        await page.route("**/images/academia*.webp", route => route.abort());
        await page.reload();
        await page.evaluate(() => { document.documentElement.style.fontSize = "200%"; });
        await content.waitFor();
        await assertReflow(page, width, name + " sem arte e com texto a 200%");
        await capture(page, name + "-sem-arte-320.png", files);
      }
      if (name === "ficha") {
        await checkEnlargedNavigation(page, width);
        await capture(page, "ficha-" + width + "-ampliada.png", files);
      }
    }
  });
}

async function checkContrast(page) {
  const pairs = [
    ["Texto principal", "h1", "color", "body", "backgroundColor", 4.5],
    ["Texto secundário", ".preview-header p", "color", "body", "backgroundColor", 4.5],
    ["Botão principal", "button[type=submit]", "color", "button[type=submit]", "backgroundColor", 4.5],
    ["Botão secundário", "[data-variant=secondary]", "color", "[data-variant=secondary]", "backgroundColor", 4.5],
    ["Campo", ".ac-field-control", "borderTopColor", ".ac-field-control", "backgroundColor", 3],
    ["Foco", ":focus-visible", "outlineColor", "body", "backgroundColor", 3],
    ["Desabilitado", "button:disabled", "color", "button:disabled", "backgroundColor", 4.5],
    ...["success", "conflict", "error"].map(state =>
      [state, `[data-state=${state}]`, "color", `[data-state=${state}]`, "backgroundColor", 4.5]),
  ];
  const colors = await page.evaluate(pairs => pairs.map(([name, first, firstProperty, second, secondProperty, minimum]) =>
    ({ par: name, cores: [getComputedStyle(document.querySelector(first))[firstProperty],
      getComputedStyle(document.querySelector(second))[secondProperty]], minimo: minimum })), pairs);
  const luminance = color => color.match(/\d+/g).slice(0, 3)
    .map(channel => Number(channel) / 255)
    .map(channel => channel <= .04045 ? channel / 12.92 : ((channel + .055) / 1.055) ** 2.4)
    .reduce((sum, value, index) => sum + value * [.2126, .7152, .0722][index], 0);
  return colors.map(pair => {
    const [high, low] = pair.cores.map(luminance).sort((a, b) => b - a);
    const ratio = (high + .05) / (low + .05);
    assert.ok(ratio >= pair.minimo, `Contraste insuficiente: ${pair.par}`);
    return { ...pair, razao: Number(ratio.toFixed(2)) };
  });
}

async function inspectExamples(browser, origin, width, files) {
  return withPage(browser, origin, width, null, async page => {
    await page.goto(origin + preview);
    const submit = page.getByRole("button", { name: "Validar exemplo" });
    const field = page.getByRole("textbox", { name: "E-mail" });
    await submit.waitFor();
    await submit.click();
    assert.equal(await field.getAttribute("aria-invalid"), "true");
    assert.equal(await field.evaluate(el => el === document.activeElement), true);
    await field.fill("cliente@example.test");
    await field.press("Enter");
    await page.getByRole("status").filter({ hasText: "E-mail válido" }).waitFor();
    assert.equal(await field.getAttribute("aria-invalid"), null);

    const summary = page.locator(".ac-disclosure summary");
    await summary.focus();
    await page.keyboard.press("Enter");
    const link = page.getByRole("link", { name: "Formulário" });
    await link.waitFor();
    await link.focus();
    await page.keyboard.press("Escape");
    assert.equal(await summary.evaluate(el => el === document.activeElement), true);
    assert.equal(await link.isVisible(), false);
    if (width === 390) {
      await summary.tap();
      await link.waitFor();
      await summary.tap();
      assert.equal(await link.isVisible(), false);
    }
    await assertReflow(page, width, "mostruário");
    const table = page.getByRole("region", { name: "Equipamentos de exemplo" });
    await table.focus();
    if (width === 320) {
      assert.ok(await table.evaluate(el => el.scrollWidth > el.clientWidth));
      await page.keyboard.press("ArrowRight");
      await page.waitForFunction(() => document.querySelector(".ac-table-region").scrollLeft > 0, null, { timeout: 3000 });
      await table.evaluate(el => { el.scrollLeft = 0; });
    }
    const contrast = width === 390 ? await checkContrast(page) : null;
    if (width === 320 || width === 1440) await capture(page, "componentes-" + width + ".png", files);
    if (width === 390) {
      await page.evaluate(() => { document.documentElement.style.fontSize = "200%"; });
      await assertReflow(page, width, "mostruário com texto ampliado");
    }
    return contrast;
  });
}

async function main() {
  assert.ok(dist && output, "Informe duas pastas novas: build e capturas.");
  await fs.mkdir(dist);
  await fs.mkdir(output);
  await build();
  const server = serve();
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  const origin = "http://127.0.0.1:" + server.address().port;
  try {
    const browser = await chromium.launch({ channel: "msedge" });
    const files = [];
    let contrast;
    const artContrast = {};
    try {
      for (const width of widths) {
        for (const sample of samples) await inspectApp(browser, origin, width, sample, files, artContrast);
        if (width === 390 || width === 1440) {
          await inspectDemonstrationCatalog(browser, origin, width, files);
        }
        contrast = (await inspectExamples(browser, origin, width, files)) ?? contrast;
      }
      const report = { navegador: "Microsoft Edge " + browser.version(), larguras_px: widths,
        rotas: samples.map(([nome, rota, papeis]) => ({ nome, rota, papeis })),
        interacoes: ["Validação e mensagens", "Abertura por teclado e toque", "Escape e devolução do foco",
          "Atalho para o conteúdo com foco visível em todas as rotas a 390 px",
          "Rolagem da tabela local por teclado a 320 px", "Texto a 200% em 320 e 390 px na SPA",
          "Rótulos inteiros, Tab com foco visível e Escape no menu cliente a 200%",
          "Arte local responsiva e leitura sem arte", "Catálogo com foto cadastrada, ilustração, ausência e falha"],
        contraste: contrast, contraste_minimo_sobre_arte: artContrast, capturas: files };
      await fs.writeFile(path.join(output, "resultado.json"), JSON.stringify(report, null, 2) + "\n");
      console.log(JSON.stringify(report, null, 2));
    } finally {
      await browser.close();
    }
  } finally {
    server.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
