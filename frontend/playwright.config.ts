import { defineConfig } from "@playwright/test";
import { randomUUID } from "node:crypto";
process.env.TEST_PASSPHRASE ??= randomUUID();
export default defineConfig({
  testDir: "tests",
  workers: 1,
  timeout: 90000,
  expect: { timeout: 15000 },
  use: {
    baseURL: "http://127.0.0.1:8767",
    channel: "msedge",
    viewport: { width: 1440, height: 1000 },
    trace: "off",
  },
  webServer: {
    command: "..\\.venv\\Scripts\\python.exe tests/server.py",
    url: "http://127.0.0.1:8767",
    timeout: 90000,
    reuseExistingServer: false,
  },
});
