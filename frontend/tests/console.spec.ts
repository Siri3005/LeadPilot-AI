import { test, expect, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
async function login(page: Page) {
  await page.goto("/");
  await page.getByLabel("Passphrase").fill(process.env.TEST_PASSPHRASE!);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
}
const snap = async (page: Page, name: string) => {
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({
    path: "../docs/screenshots/" + name + ".png",
    animations: "disabled",
  });
};
test("navigation, inbox, chart data, lab inspection and responsive shell", async ({
  page,
}) => {
  await login(page);
  await expect(page.getByText("Priya Shah").first()).toBeVisible();
  await snap(page, "overview");
  await page.getByRole("link", { name: "Lead Inbox" }).click();
  await page.getByLabel("Search inbox").fill("Priya");
  await page.getByLabel("All grades").selectOption("HOT");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await page.getByText("Priya Shah").click();
  await expect(page.getByText("Budget readiness")).toBeVisible();
  await expect(
    page.locator(".part").filter({ hasText: "Budget readiness" }),
  ).toContainText("15 / 25");
  await snap(page, "lead");
  await page.getByRole("link", { name: "Evaluation Lab" }).click();
  await expect(page.getByText(/60 conversations/)).toBeVisible();
  const metrics = JSON.parse(
    readFileSync("../evaluation/results/paired-01/metrics.json", "utf8"),
  ).metrics;
  await expect(
    page
      .getByText(metrics.v2.commercial.rate * 100 + "%", { exact: true })
      .first(),
  ).toBeVisible();
  await snap(page, "evaluation");
  await page.getByRole("button", { name: "Failures" }).click();
  await page.getByText("Show terminal failures").click();
  await expect(page.locator(".caseList button")).toHaveCount(4);
  await page.getByLabel("Prompt", { exact: true }).selectOption("v2");
  await expect(page.getByText("Observed facts")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  for (const title of [
    "Overview",
    "Lead Inbox",
    "AI Playground",
    "Consultations",
    "Follow-ups",
    "Human Review",
    "Evaluation Lab",
    "Activity Logs",
    "Settings",
  ]) {
    await page.getByLabel("Open navigation").click();
    await page.locator("nav").getByTitle(title).click();
    await expect(page.locator("h1")).toHaveText(title);
    await expect
      .poll(() => page.evaluate(() => document.documentElement.scrollWidth))
      .toBeLessThanOrEqual(390);
    if (title === "Overview") await snap(page, "mobile");
  }
});
test("synthetic ingestion, duplicate detection, qualification and review", async ({
  page,
}) => {
  await login(page);
  page.on("dialog", (dialog) => dialog.accept());
  await page.locator("nav").getByTitle("AI Playground").click();
  await page
    .getByLabel("Customer message")
    .fill(
      "I own the decision. Ready to buy a CRM with reminders for USD 4000 next month.",
    );
  await page.getByText("Submit enquiry").click();
  await page.getByText("Replay webhook").click();
  await expect(page.getByText("Duplicate prevented")).toBeVisible();
  await page.getByText("Qualify with Gemini").click();
  await expect(page.getByText("Requirement clarity")).toBeVisible();
  await expect(page.getByText("Hot", { exact: true }).last()).toBeVisible();
  await page.getByText("Cross-channel", { exact: true }).click();
  await page.getByText("Submit enquiry").click();
  await page.getByText("Continue conversation").click();
  await expect(page.getByText("Linked · Website")).toBeVisible();
  await page.locator("nav").getByTitle("Human Review").click();
  await page.getByLabel("Operator note").fill("Reviewed synthetic case");
  await page.getByText("Save decision").click();
  await page.locator("nav").getByTitle("Activity Logs").click();
  await expect(page.getByText(/Reviewed synthetic case/)).toBeVisible();
});
test("explicit selection, simulated booking and cancellation", async ({
  page,
}) => {
  await login(page);
  await page.locator("nav").getByTitle("Consultations").click();
  const slot = page.locator("article .tools button").first();
  await expect(slot).toBeVisible();
  page.once("dialog", (d) => d.dismiss());
  await slot.click();
  await expect(page.getByText("No meetings booked")).toBeVisible();
  page.on("dialog", (d) => d.accept());
  await slot.click();
  await expect(page.getByText("Booked", { exact: true })).toBeVisible();
  const meeting = page
    .locator("article")
    .filter({ has: page.getByRole("button", { name: "Reschedule" }) });
  await page.getByRole("button", { name: "Month", exact: true }).click();
  await expect(page.locator(".month .booked")).toHaveCount(1);
  await page.getByRole("button", { name: "List", exact: true }).click();
  const before = await meeting.innerText();
  await page.getByRole("button", { name: "Reschedule" }).click();
  await page.getByLabel("Refresh workspace").click();
  const owner = await meeting.locator("a.person span:last-child").innerText();
  const offers = page
    .locator("article")
    .filter({ hasText: owner })
    .filter({ hasText: "Awaiting confirmation" });
  await offers.locator(".tools button").last().click();
  await expect.poll(() => meeting.innerText()).not.toBe(before);
  await page.getByRole("button", { name: "Cancel", exact: true }).click();
  await expect(
    page.getByText("Cancelled", { exact: true }).first(),
  ).toBeVisible();
  await expect(page.getByText("Join Meet")).toHaveCount(0);
});
test("authentication and error recovery", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Passphrase").fill("incorrect");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("alert")).toBeVisible();
  await login(page);
  await page.route("**/console/workspace", (r) => r.abort());
  await page.getByLabel("Refresh workspace").click();
  await expect(page.getByRole("alert")).toBeVisible();
  await page.unroute("**/console/workspace");
  await page.getByLabel("Refresh workspace").click();
  await expect(page.getByRole("alert")).toHaveCount(0);
  await page.getByTitle("Sign out").click();
  await expect(page.getByLabel("Passphrase")).toBeVisible();
});

test("loading state, sidebar, global search and consent controls", async ({
  page,
}) => {
  let release!: () => void;
  const barrier = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/console/workspace", async (route) => {
    await barrier;
    await route.continue();
  });
  await page.goto("/");
  await expect(
    page.getByText("Loading workspace", { exact: false }),
  ).toBeVisible();
  release();
  await expect(page.getByLabel("Passphrase")).toBeVisible();
  await page.unroute("**/console/workspace");
  await login(page);
  await page.getByLabel("Collapse sidebar").click();
  await page.getByLabel("Global search").fill("Ethan Cole");
  await page.locator(".results").getByText("Ethan Cole").click();
  await expect(page.getByText("Explicit permission recorded")).toBeVisible();
  page.on("dialog", (d) => d.accept());
  await page.getByText("Withdraw permission").click();
  await expect(page.getByText("No active marketing permission")).toBeVisible();
  await page.getByRole("button", { name: "Opt out", exact: true }).click();
  await expect(page.getByText(/outreach blocked/)).toBeVisible();
  await expect(page.getByText("Record consent")).toHaveCount(0);
});
