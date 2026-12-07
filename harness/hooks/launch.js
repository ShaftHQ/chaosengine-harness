#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

const CWD_UNAVAILABLE =
  "repository working directory unavailable; restore the original mount or checkout, then retry";
const GUARD_UNAVAILABLE =
  "ChaosEngine guard unavailable; repair the original installation, then retry";
// #7425: parent-distinguishable retry while bootstrap/install rewrites the harness.
const GUARD_TEMPORARILY_UNAVAILABLE =
  "ChaosEngine guard temporarily unavailable while install rewrites the harness; retry shortly; do not repair from this child";
const GUARD_SYMLINK = "ChaosEngine guard is a symlink; refuse to avoid escape";
const CWD_UNAVAILABLE_CODES = new Set(["ENOENT", "ESTALE", "ENOTCONN"]);
const INSTALL_MARKERS = [
  ".chaos-engine.transaction.json",
  ".chaos-engine.backup.next",
];

function deny(message, code = 2) {
  process.stdout.write(JSON.stringify({ decision: "block", reason: message }) + "\n");
  process.exit(code);
}

function unavailableError(error) {
  return Boolean(error && CWD_UNAVAILABLE_CODES.has(error.code));
}

function sleepMs(ms) {
  try {
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
  } catch (error) {
    const end = Date.now() + ms;
    while (Date.now() < end) {
      /* busy wait fallback */
    }
  }
}

// #7425/#7492/#7434: invalid/NaN → 60s default; finite values clamp to 0..600s
// (same semantics as hosts.py guard_wait_budget_seconds).
function guardWaitMs() {
  const raw = process.env.CHAOS_ENGINE_GUARD_WAIT_MS;
  if (raw === undefined || raw === "") return 60000;
  const value = Number(raw);
  if (!Number.isFinite(value)) return 60000;
  return Math.max(0, Math.min(value, 600000));
}

function installInProgress(start) {
  let root = start;
  while (true) {
    for (const marker of INSTALL_MARKERS) {
      try {
        if (fs.existsSync(path.join(root, marker))) return true;
      } catch (error) {
        if (unavailableError(error)) deny(CWD_UNAVAILABLE);
        throw error;
      }
    }
    try {
      for (const entry of fs.readdirSync(root)) {
        if (entry.startsWith(".chaos-engine-stage-")) return true;
      }
    } catch (error) {
      if (unavailableError(error)) deny(CWD_UNAVAILABLE);
      // ignore unreadable dirs when scanning for stage markers
    }
    const parent = path.dirname(root);
    if (parent === root) return false;
    root = parent;
  }
}

function currentRoot() {
  // #7515: ghost cwd (getcwd returns a deleted path) must deny before parent walk.
  try {
    const cwd = process.cwd();
    try {
      if (!fs.existsSync(cwd)) deny(CWD_UNAVAILABLE);
    } catch (error) {
      if (unavailableError(error)) deny(CWD_UNAVAILABLE);
      throw error;
    }
    return cwd;
  } catch (error) {
    if (unavailableError(error)) deny(CWD_UNAVAILABLE);
    throw error;
  }
}

function guardFrom(start) {
  let root = start;
  while (true) {
    for (const relative of [
      ".chaos-engine/hooks/guard.py",
      "plugins/chaos-engine/hooks/guard.py",
      "chaos-engine/hooks/guard.py",
      "harness/hooks/guard.py",
    ]) {
      const candidate = path.join(root, relative);
      try {
        if (fs.existsSync(candidate)) return candidate;
      } catch (error) {
        if (unavailableError(error)) deny(CWD_UNAVAILABLE);
        throw error;
      }
    }
    const parent = path.dirname(root);
    if (parent === root) return null;
    root = parent;
  }
}

// #6632: a host may run the hook outside the repository (Copilot runs repo
// hooks from `/`); fall back to the project directory and the payload `cwd`.
function guardPath() {
  const found = guardFrom(currentRoot());
  if (found) return found;
  let payloadCwd = "";
  try {
    const event = JSON.parse(decodeInput(input) || "{}");
    payloadCwd = typeof event.cwd === "string" ? event.cwd : "";
  } catch (error) {
    payloadCwd = "";
  }
  for (const hint of [process.env.GEMINI_PROJECT_DIR, process.env.CLAUDE_PROJECT_DIR, payloadCwd]) {
    if (!hint) continue;
    try {
      const candidate = guardFrom(path.resolve(hint));
      if (candidate) return candidate;
    } catch (error) {
      if (!unavailableError(error)) throw error;
    }
  }
  return null;
}

let input;
try {
  input = fs.readFileSync(0);
} catch (error) {
  if (unavailableError(error)) deny(CWD_UNAVAILABLE);
  throw error;
}

// Decode stdin as UTF-8 and strip a leading BOM (U+FEFF), matching launch.py.
function decodeInput(buf) {
  let text = buf.toString("utf8");
  if (text.charCodeAt(0) === 0xFEFF) text = text.slice(1);
  return text;
}

// Copilot registers one command per event and omits the event name from the
// payload. argv[3] is that event (preToolUse, sessionStart, ...).
function applyEventHint(raw) {
  const hinted = process.argv[3] || "";
  if (!hinted) return raw;
  let event = {};
  const text = raw.toString("utf8").trim();
  if (text) {
    try {
      event = JSON.parse(text);
    } catch (error) {
      if (unavailableError(error)) deny(CWD_UNAVAILABLE);
      return raw;
    }
  }
  if (!event || typeof event !== "object" || Array.isArray(event)) return raw;
  if (!event.hook_event_name && !event.hookEventName) {
    event.hook_event_name = hinted;
    return Buffer.from(JSON.stringify(event));
  }
  return raw;
}

input = applyEventHint(input);

// Strip a leading BOM from stdin so the guard receives clean UTF-8 text.
const inputText = decodeInput(input);
if (inputText !== input) {
  input = Buffer.from(inputText, "utf8");
}

// #524 step 4.3: prepend macOS homebrew and ~/.local/bin on darwin.
(function _prependMacOsPath() {
  var platform = process.env.CHAOS_ENGINE_PLATFORM || process.platform;
  if (platform !== "darwin") return;
  var forceDirs = process.env.CHAOS_ENGINE_FORCE_PATH_DIRS === "1";
  var existing = (process.env.PATH || "").split(":").filter(Boolean);
  var toPrepend = [];
  var dirs = ["/opt/homebrew/bin", require("os").homedir() + "/.local/bin"];
  for (var i = 0; i < dirs.length; i++) {
    var dir = dirs[i];
    if (forceDirs) {
      toPrepend.push(dir);
      continue;
    }
    try {
      if (!fs.existsSync(dir)) continue;
    } catch (_) {
      continue;
    }
    if (!existing.includes(dir)) {
      toPrepend.push(dir);
    }
  }
  if (toPrepend.length > 0) {
    process.env.PATH = toPrepend.join(":") + ":" + process.env.PATH;
  }
})();

function matchesHook() {
  try {
    const event = JSON.parse(decodeInput(input));
    const policy = JSON.parse(fs.readFileSync(path.join(__dirname, "matchers.json"), "utf8"));
    const preventive = policy.preventive.join("|");
    const observational = policy.observational.join("|");
    const eventName = event.hook_event_name || event.hookEventName || "";
    const toolName = event.tool_name || event.toolName || "";
    const matcher = ["PreToolUse", "preToolUse", "BeforeTool"].includes(eventName)
      ? preventive
      : ["PostToolUse", "postToolUse", "PostToolUseFailure", "postToolUseFailure", "AfterTool"].includes(eventName)
        ? observational
        : null;
    return matcher === null || new RegExp(`^(?:${matcher})$`, "i").test(toolName);
  } catch (error) {
    if (unavailableError(error)) deny(CWD_UNAVAILABLE);
    return true;
  }
}

const HOST_ALIASES = { agy: "antigravity" };
const HOST_HOOK_FILES = {
  grok: ".grok/hooks/lifecycle.json",
  claude: ".claude/settings.json",
  codex: ".codex/hooks.json",
  cursor: ".cursor/hooks.json",
  copilot: ".github/hooks/chaos-engine.json",
  gemini: ".gemini/settings.json",
  opencode: ".opencode/plugins",
  antigravity: ".agents/hooks.json",
};

const launchOptions = parseLaunchOptions();
process.env.CHAOS_ENGINE_HOST = launchOptions.host;
process.env.CHAOS_ENGINE_HOOK_LAYER = launchOptions.layer;
if (foreignHostGuard(launchOptions.host, process.env, inputText)) {
  earlyExitOk(launchOptions.host, launchOptions.event);
}

if (!matchesHook()) {
  process.stdout.write("{}\n");
  process.exit(0);
}

if (launchOptions.layer === "user") {
  const start = currentRoot();
  const roots = hostHookRoots(start, input);
  if (ownsHostHook(start, launchOptions.host, roots)) {
    deferHostHook(launchOptions.host, launchOptions.event);
  }
}

function parseLaunchOptions() {
  const args = process.argv.slice(2);
  let host = "unknown";
  let event = null;
  let layer = null;
  let index = 0;
  if (args.length > 0 && /^[a-z0-9-]+$/.test(String(args[0] || ""))) {
    host = HOST_ALIASES[String(args[0])] || String(args[0]);
    index = 1;
  }
  while (index < args.length) {
    const item = String(args[index]);
    if (item === "--layer") {
      if (index + 1 < args.length) {
        layer = String(args[index + 1]);
        index += 2;
        continue;
      }
      break;
    }
    if (event === null && /^[A-Za-z]+$/.test(item)) event = item;
    index += 1;
  }
  if (!layer) layer = process.env.CHAOS_ENGINE_HOOK_LAYER || "project";
  return { host, event, layer };
}

function hostHookChain(root) {
  const chain = [];
  let current = path.resolve(root);
  while (true) {
    chain.push(current);
    const parent = path.dirname(current);
    if (parent === current) break;
    current = parent;
  }
  return chain;
}

function ownsHostHook(cwd, host, roots) {
  const relative = HOST_HOOK_FILES[host];
  if (!relative) return false;
  const candidates = (roots || [cwd]).concat([cwd]);
  for (const root of candidates) {
    const chain = hostHookChain(root);
    for (const candidate of chain) {
      if (!fs.existsSync(path.join(candidate, ".chaos-engine", "hooks", "launch.py"))) continue;
      if (fs.existsSync(path.join(candidate, relative))) return true;
    }
  }
  return false;
}

function hostHookRoots(cwd, buf) {
  const roots = [cwd];
  let payloadCwd = "";
  try {
    const event = JSON.parse(decodeInput(buf) || "{}");
    if (event && typeof event === "object" && !Array.isArray(event)) {
      if (typeof event.cwd === "string") payloadCwd = event.cwd;
      const workspaces = event.workspacePaths;
      if (Array.isArray(workspaces)) {
        for (const ws of workspaces) {
          if (typeof ws === "string" && ws.trim()) roots.push(ws);
        }
      }
    }
  } catch (error) {
    payloadCwd = "";
  }
  const hints = [process.env.GEMINI_PROJECT_DIR, process.env.CLAUDE_PROJECT_DIR];
  for (const hint of hints) {
    if (hint) roots.push(hint);
  }
  if (payloadCwd) roots.push(payloadCwd);
  return roots;
}

function detectInvokingHost(env, _rawInput) {
  const source = env || process.env;
  if (source.GROK_HOOK_EVENT) return "grok";
  if (
    source.COPILOT_CLI ||
    Object.keys(source).some((key) => key.startsWith("GITHUB_COPILOT_") && Boolean(source[key]))
  ) {
    return "copilot";
  }
  if (source.CODEX_THREAD_ID || source.CODEX_SANDBOX) return "codex";
  if (source.CURSOR_TRACE_ID) return "cursor";
  if (source.CLAUDE_CODE_ENTRYPOINT) return "claude";
  if (source.OPENCODE_SESSION_ID || source.OPENCODE_CLIENT) return "opencode";
  if (source.GEMINI_PROJECT_DIR) return "gemini";
  if (source.CLAUDE_PROJECT_DIR) return "claude";
  return "";
}

function foreignHostGuard(host, env, rawInput) {
  const inferred = detectInvokingHost(env, rawInput);
  const normalized = HOST_ALIASES[host] || host;
  return Boolean(inferred) && inferred !== normalized;
}

function foreignUserHost(host) {
  return foreignHostGuard(host);
}

function userPayloadGuard() {
  const raw = String(process.env.CHAOS_ENGINE_USER_PAYLOAD || "").trim();
  if (!raw) return null;
  const root = require("path").resolve(raw);
  const guard = require("path").join(root, "hooks", "guard.py");
  if (fs.existsSync(guard)) return guard;
  return null;
}

function earlyExitOk(host, event) {
  if (host === "antigravity") {
    if (event === "PreToolUse") {
      process.stdout.write(JSON.stringify({ decision: "allow" }) + "\n");
    } else {
      process.stdout.write("{}\n");
    }
  }
  process.exit(0);
}

function deferHostHook(host, event) {
  if (host === "antigravity" && event === "PreToolUse") {
    process.stdout.write(JSON.stringify({ decision: "allow" }) + "\n");
  } else {
    process.stdout.write("{}\n");
  }
  process.exit(0);
}

function waitForGuard() {
  let found = guardPath();
  if (found && !fs.lstatSync(found).isSymbolicLink()) return found;
  if (found) deny(GUARD_SYMLINK);
  found = null;
  let start;
  try {
    start = currentRoot();
  } catch (error) {
    return null;
  }
  if (!installInProgress(start)) return null;
  const deadline = Date.now() + guardWaitMs();
  while (!found && Date.now() < deadline) {
    sleepMs(200);
    const candidate = guardPath();
    if (candidate) {
      try {
        if (!fs.lstatSync(candidate).isSymbolicLink()) found = candidate;
      } catch (_) {}
    }
  }
  if (!found) {
    // Re-sample after deadline: TEMP only while install markers remain.
    if (installInProgress(start)) deny(GUARD_TEMPORARILY_UNAVAILABLE);
    return null;
  }
  return found;
}

let guard = waitForGuard();
if (!guard) {
  if (launchOptions.layer === "user") {
    const userGuard = userPayloadGuard();
    if (userGuard) {
      guard = userGuard;
    } else {
      // Outside ChaosEngine with no user payload: loaded in every workspace, so do not deny.
      earlyExitOk(launchOptions.host, launchOptions.event);
    }
  }
}
if (!guard) {
  deny(GUARD_UNAVAILABLE);
}

// #6199: the managed interpreter lives in the untracked hook-python pointer,
// never in tracked host files.
function pointerPython(guardFile) {
  const base = path.resolve(path.dirname(guardFile), "..", "..");
  try {
    const recorded = fs.readFileSync(path.join(base, ".chaos-engine-state/hook-python"), "utf8").trim();
    return recorded && fs.existsSync(recorded) ? [[recorded, []]] : [];
  } catch (error) {
    return [];
  }
}

const candidates = [
  ...pointerPython(guard),
  ...(process.platform === "win32"
    ? [["py", ["-3"]], ["python3", []], ["python", []]]
    : [["python3", []], ["python", []]]),
];
// #6632: skip interpreters that are missing, older than 3.11, or the Windows
// Store `python3`/`python` alias stub (it exits 9009 instead of running).
function usable(command, prefix) {
  const probe = spawnSync(command, [...prefix, "-c", "import sys;sys.exit(sys.version_info<(3,11))"], {
    stdio: "ignore",
    timeout: 10000,
  });
  return !probe.error && probe.status === 0;
}

for (const [command, prefix] of candidates) {
  if (!usable(command, prefix)) continue;
  const result = spawnSync(command, [...prefix, guard], {
    input,
    env: { ...process.env, CHAOS_ENGINE_HOST: launchOptions.host },
    encoding: "buffer",
  });
  if (result.error && result.error.code === "ENOENT") continue;
  if (result.error && unavailableError(result.error)) deny(CWD_UNAVAILABLE);
  if (result.stdout) process.stdout.write(result.stdout);
  if (result.stderr) process.stderr.write(result.stderr);
  process.exit(result.status === null ? 1 : result.status);
}
try {
  if (installInProgress(currentRoot())) deny(GUARD_TEMPORARILY_UNAVAILABLE);
} catch (error) {
  /* fall through to permanent */
}
deny(GUARD_UNAVAILABLE);
