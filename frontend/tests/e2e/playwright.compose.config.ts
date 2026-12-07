import { defineConfig } from "@playwright/test";

const origin = process.env.ACADEMIA_E2E_ORIGIN;
const mailbox = process.env.ACADEMIA_E2E_MAILPIT_ORIGIN;
const loopback = /^http:\/\/127\.0\.0\.1:\d+$/;
if (!origin || !loopback.test(origin) || (mailbox && !loopback.test(mailbox))) {
  throw new Error("A jornada deve apontar para a interface Compose de teste em loopback.");
}
const output = process.env.ACADEMIA_E2E_OUTPUT;
if (!output || !process.env.ACADEMIA_E2E_FIXTURE) {
  throw new Error("Informe a pasta de evidências isolada e a fixture da rodada.");
}
export default defineConfig({
  testDir: ".", testMatch: ["access.spec.ts", "treino-compose.spec.ts"],
  timeout: 180_000, fullyParallel: false, workers: 1, retries: 0,
  expect: { timeout: 18_000 },
  reporter: [["list"], ["json", { outputFile: output + "/playwright.json" }]],
  outputDir: output + "/privado",
  use: {
    baseURL: origin, browserName: "chromium",
    channel: process.env.ACADEMIA_E2E_CHANNEL === "chromium" ? undefined : "msedge",
    locale: "pt-BR", viewport: { width: 1280, height: 800 },
    screenshot: "only-on-failure", trace: "off", video: "off",
  },
});
