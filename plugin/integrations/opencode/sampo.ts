// Sampo for opencode, written by `fm agents install opencode` (`fm agents uninstall opencode` removes it).
// Every tool call goes past Sampo's guard first, and Sampo's state goes into the system prompt, through the hook
// Claude Code runs: `hook --agent opencode EVENT` with the event as JSON on stdin.
// One file for both plugin APIs (T-10610): opencode 1 calls server() from 1.4.0 on (an older one fails on the object below),
// opencode 2 calls setup(). A plugin of the old shape alone is skipped by opencode 2, and the guard with it.
const HOOK: string = __HOOK__;

type Answer = { code: number; err: string; deny?: string; context?: string; args?: { command: string } };

async function hook(event: string, payload: Record<string, unknown>): Promise<Answer> {
  const p = Bun.spawn([HOOK, "--agent", "opencode", event], {
    stdin: new Blob([JSON.stringify(payload)]),
    stdout: "pipe",
    stderr: "pipe",
  });
  const [out, err, code] = await Promise.all([new Response(p.stdout).text(), new Response(p.stderr).text(), p.exited]);
  let answer = {};
  try {
    answer = JSON.parse(out || "{}");
  } catch {}
  return { code, err, ...answer };
}

// what both APIs do, on their own names for it
function sampo(directory: string) {
  const notes = new Map<string, { start?: string; prompt?: string }>(); // per session: Sampo's context to add
  const tell = async (event: string, id: string, more = {}) => {
    try {
      return await hook(event, { session_id: id, cwd: directory, ...more });
    } catch {}
  };
  return {
    // a refusal, or a hook that can't run at all, stops the tool call (the guard fails closed)
    async before(tool: string, id: string, args: unknown) {
      // applies_args: this copy runs the repaired command it is answered (the hook refuses the call of one that doesn't)
      const r = await hook("PreToolUse", { session_id: id, cwd: directory, tool, args, applies_args: true });
      if (r.code !== 0) throw new Error(r.deny || r.err.trim() || "Sampo's guard refused this tool call");
      // the guard repaired the command (a variable it could read written out): that one runs, not the one it refused
      if (r.args && args && typeof args === "object") Object.assign(args, r.args);
    },
    // a criterion's verify command run by hand is recorded as its evidence; a tool that failed is a failure
    after: (tool: string, id: string, args: unknown, output: string, error?: string) =>
      tell("PostToolUse", id, { tool, args, output, ...(error === undefined ? {} : { error }) }),
    async prompt(id: string, prompt: string) {
      const n = notes.get(id) ?? { start: (await tell("SessionStart", id))?.context };
      n.prompt = (await tell("UserPromptSubmit", id, { prompt }))?.context;
      notes.set(id, n);
    },
    system(id: string) {
      const n = notes.get(id);
      return [n?.start, n?.prompt].filter((t): t is string => !!t);
    },
    compact: (id: string) => tell("PreCompact", id),
    async end(id: string) {
      if (notes.delete(id)) await tell("SessionEnd", id); // only a session this plugin saw begin
    },
    async endAll() {
      await Promise.all([...notes.keys()].map((id) => this.end(id)));
    },
  };
}

export const Sampo = async ({ directory }: { directory: string }) => {
  const s = sampo(directory);
  return {
    "tool.execute.before": (input: { tool: string; sessionID: string }, output: { args: unknown }) =>
      s.before(input.tool, input.sessionID, output.args),
    "tool.execute.after": async (input: { tool: string; sessionID: string; args?: unknown }, output: { output?: string }) => {
      await s.after(input.tool, input.sessionID, input.args, output.output ?? "");
    },
    "chat.message": (input: { sessionID: string }, output: { parts: { type: string; text?: string }[] }) =>
      s.prompt(input.sessionID, output.parts.filter((p) => p.type === "text").map((p) => p.text ?? "").join("\n")),
    "experimental.chat.system.transform": async (input: { sessionID?: string }, output: { system: string[] }) => {
      output.system.push(...s.system(input.sessionID ?? ""));
    },
    "experimental.session.compacting": async (input: { sessionID: string }) => {
      await s.compact(input.sessionID);
    },
    event: async ({ event }: { event: { type: string; properties?: { info?: { id?: string } } } }) => {
      const id = event.type === "session.deleted" && event.properties?.info?.id;
      if (id) await s.end(id);
    },
    dispose: () => s.endAll(),
  };
};

type Result = { content?: string | readonly { type: string; text?: string }[] };
const said = (r?: Result) =>
  typeof r?.content === "string" ? r.content : (r?.content ?? []).map((c) => c.text ?? "").join("\n");

export default {
  id: "sampo",
  server: Sampo,
  // ctx: opencode 2's plugin context (its types come with a package this file doesn't need)
  async setup(ctx: any) {
    const s = sampo(ctx.location.directory);
    // the guard first: nothing below may keep it from being registered
    await ctx.tool.hook("execute.before", (e: any) => s.before(e.tool, e.sessionID, e.input));
    const stop = new AbortController();
    for (const add of [
      () => ctx.tool.hook("execute.after", async (e: any) => {
        const error = e.status === "error" ? String(e.error?.message ?? "failed") : undefined;
        await s.after(e.tool, e.sessionID, e.input, error ?? said(e.result), error);
      }),
      () => ctx.session.hook("prompt", (e: any) => s.prompt(e.sessionID, e.prompt.text ?? "")),
      () => ctx.session.hook("context", (e: any) => {
        for (const text of s.system(e.sessionID)) e.system.push({ type: "text", text });
      }),
      () => ctx.session.hook("compaction", async (e: any) => {
        await s.compact(e.sessionID);
      }),
      () => {
        void (async () => {
          try {
            for await (const e of ctx.event.subscribe({ types: ["session.deleted"], signal: stop.signal }))
              await s.end(e.data.sessionID);
          } catch {}
        })();
      },
    ]) {
      try {
        await add();
      } catch (e) {
        console.error(`Sampo: ${e}`); // an API this release lacks costs its own part, never the guard
      }
    }
    return async () => {
      stop.abort();
      await s.endAll();
    };
  },
};
