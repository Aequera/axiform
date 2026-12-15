import { spawn, spawnSync } from "node:child_process";
import { once } from "node:events";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const windows = process.platform === "win32";
const child = spawn(
  windows ? "npm.cmd" : "npm",
  ["run", "tauri", "--", "dev"],
  { cwd: root, detached: !windows, stdio: ["ignore", "pipe", "pipe"], windowsHide: true },
);

let output = "";
let spawnError;
child.stdout.on("data", (chunk) => {
  const text = chunk.toString();
  output = `${output}${text}`.slice(-16000);
  process.stdout.write(text);
});
child.stderr.on("data", (chunk) => {
  const text = chunk.toString();
  output = `${output}${text}`.slice(-16000);
  process.stderr.write(text);
});
child.once("error", (error) => { spawnError = error; });

async function stopTree() {
  if (child.exitCode !== null || child.killed) return;
  if (windows) {
    spawnSync("taskkill", ["/PID", String(child.pid), "/T", "/F"], { stdio: "ignore" });
  } else {
    try { process.kill(-child.pid, "SIGTERM"); } catch { child.kill("SIGTERM"); }
    await new Promise((resolveDelay) => setTimeout(resolveDelay, 3000));
    if (child.exitCode === null) {
      try { process.kill(-child.pid, "SIGKILL"); } catch { child.kill("SIGKILL"); }
    }
  }
  await Promise.race([once(child, "exit").catch(() => {}), new Promise((resolveDelay) => setTimeout(resolveDelay, 2000))]);
}

try {
  const deadline = Date.now() + 240_000;
  const ready = /Finished [`']dev[`'] profile|Finished dev profile/i;
  while (Date.now() < deadline) {
    if (spawnError) throw spawnError;
    if (child.exitCode !== null) throw new Error(`Tauri dev exited with code ${child.exitCode}`);
    if (ready.test(output)) break;
    await new Promise((resolveDelay) => setTimeout(resolveDelay, 1000));
  }
  if (!ready.test(output)) throw new Error("Timed out before the Axiform Studio dev binary finished compiling");
  await new Promise((resolveDelay) => setTimeout(resolveDelay, 7000));
  if (child.exitCode !== null) throw new Error(`Axiform Studio exited during launch smoke with code ${child.exitCode}`);
  console.log("Axiform Studio remained running after the Tauri development build.");
} catch (error) {
  console.error(error);
  process.exitCode = 1;
} finally {
  await stopTree();
}
