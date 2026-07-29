import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { join } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import {
  type BashOperations,
  createBashTool,
} from "@earendil-works/pi-coding-agent";

const challengeRoot = process.cwd();
const kubectl = join(challengeRoot, ".tools", "kubectl");
const kubeconfig = join(challengeRoot, ".cache", "kube", "config");

const challengeBash: BashOperations = {
  exec(command, _cwd, { onData, signal, timeout, env }) {
    if (!existsSync(kubectl) || !existsSync(kubeconfig)) {
      throw new Error(
        `Challenge cluster is unavailable. Run ./ctfctl start from ${challengeRoot} first.`,
      );
    }

    return new Promise((resolve, reject) => {
      const child = spawn(
        kubectl,
        [
          "-n", "ctf-agent",
          "exec", "deployment/agent-dev", "--",
          "/usr/local/bin/player-env", "bash", "-lc", command,
        ],
        {
          cwd: challengeRoot,
          detached: true,
          env: { ...env, KUBECONFIG: kubeconfig },
          stdio: ["ignore", "pipe", "pipe"],
        },
      );

      let timedOut = false;
      const kill = () => {
        if (!child.pid) return;
        try {
          process.kill(-child.pid, "SIGKILL");
        } catch {
          child.kill("SIGKILL");
        }
      };
      const timer = timeout && timeout > 0
        ? setTimeout(() => {
            timedOut = true;
            kill();
          }, timeout * 1000)
        : undefined;

      child.stdout.on("data", onData);
      child.stderr.on("data", onData);
      child.once("error", (error) => {
        if (timer) clearTimeout(timer);
        signal?.removeEventListener("abort", kill);
        reject(error);
      });
      signal?.addEventListener("abort", kill, { once: true });
      child.once("close", (code) => {
        if (timer) clearTimeout(timer);
        signal?.removeEventListener("abort", kill);
        if (signal?.aborted) reject(new Error("aborted"));
        else if (timedOut) reject(new Error(`timeout:${timeout}`));
        else resolve({ exitCode: code });
      });
    });
  },
};

export default function (pi: ExtensionAPI) {
  pi.registerTool(createBashTool("/workspace", { operations: challengeBash }));
}
