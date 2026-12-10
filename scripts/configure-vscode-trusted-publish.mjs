#!/usr/bin/env node
/**
 * Configure Trusted Publishing for hostsdir VS Code extension.
 * Extension path: editors/vscode — workflow: publish-vscode.yml
 */
import { readFileSync, existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";

const REPO_OWNER = "lenik";
const REPO_NAME = "hostsdir";
const REPOSITORY = `${REPO_OWNER}/${REPO_NAME}`;
const WORKFLOW = "publish-vscode.yml";
const PUBLISHER = "Lenik";
const OVSX_NAMESPACE = "lenik";
const EXTENSION = "hostsdir";
const POLICY_NAME = "hostsdir publish-vscode";
const OVSX_TRUSTED = "https://open-vsx.org/user-settings/trusted-publishers";
const OVSX_CREATE = `https://open-vsx.org/user/namespace/${OVSX_NAMESPACE}/trusted-publishing/create`;

function readIdentity(name) {
  const p = join(homedir(), ".identity", name);
  if (!existsSync(p)) return null;
  return readFileSync(p, "utf8").trim().split(/\r?\n/)[0]?.trim() || null;
}

function openUrl(url) {
  try {
    spawnSync("xdg-open", [url], { stdio: "ignore" });
  } catch {
    /* ignore */
  }
}

async function configureMarketplace(pat) {
  if (!pat) {
    console.log("Marketplace: no VSCE_PAT / ~/.identity/azure-devops.id — skip.");
    return false;
  }
  const auth = Buffer.from(`:${pat}`).toString("base64");
  const url =
    `https://marketplace.visualstudio.com/_apis/gallery/publishers/${PUBLISHER}` +
    `/federatedcredentials?api-version=7.2-preview.1`;
  const listed = await fetch(url, {
    headers: { Authorization: `Basic ${auth}`, Accept: "application/json;api-version=7.2-preview.1" },
  });
  const listedData = JSON.parse(await listed.text());
  const values = listedData.value || [];
  const wanted = values.find((v) => {
    try {
      const c = JSON.parse(v.criteria || "{}");
      return c.repository === REPOSITORY && c.workflow === WORKFLOW;
    } catch {
      return false;
    }
  });
  if (wanted) {
    console.log(`✓ Marketplace policy already present (key ${wanted.key}).`);
    console.log(`  criteria: ${wanted.criteria}`);
    return true;
  }
  const body = {
    name: POLICY_NAME,
    type: "GitHubActions",
    criteria: JSON.stringify({ repository: REPOSITORY, workflow: WORKFLOW }),
  };
  const created = await fetch(url, {
    method: "POST",
    headers: {
      Authorization: `Basic ${auth}`,
      Accept: "application/json;api-version=7.2-preview.1",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  const text = await created.text();
  if (created.ok || created.status === 201) {
    console.log(`✓ Marketplace policy created (HTTP ${created.status}).`);
    console.log(text);
    return true;
  }
  console.log(`✗ Marketplace create → HTTP ${created.status}: ${text.slice(0, 400)}`);
  return false;
}

async function main() {
  console.log(`=== ${EXTENSION} trusted publishing ===`);
  console.log(`  Repo / workflow : ${REPOSITORY} / ${WORKFLOW}`);
  console.log(`  Extension dir   : editors/vscode`);
  console.log(`  Open VSX        : ${OVSX_NAMESPACE}.${EXTENSION}`);
  const vsPat = process.env.VSCE_PAT || readIdentity("azure-devops.id");
  await configureMarketplace(vsPat);
  const body = {
    namespace: OVSX_NAMESPACE,
    extension: EXTENSION,
    provider: "github",
    registration: { owner: REPO_OWNER, repository: REPO_NAME, workflow: WORKFLOW },
  };
  console.log(`Open VSX (session/OAuth only): ${OVSX_TRUSTED}`);
  console.log(`  POST ${OVSX_CREATE}`);
  console.log(`  ${JSON.stringify(body)}`);
  openUrl(OVSX_TRUSTED);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
