import { cp, mkdir, readFile, readdir, rm, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dist = path.join(here, "dist");
const skip = new Set(["site", ".git", "CONTRIBUTING.md"]);

await rm(dist, { recursive: true, force: true });
await mkdir(path.join(dist, "assets"), { recursive: true });
await mkdir(path.join(dist, "skill"), { recursive: true });
await cp(path.join(here, "index.html"), path.join(dist, "index.html"));
await cp(path.join(here, "styles.css"), path.join(dist, "styles.css"));
await cp(path.join(here, "assets", "developer-wechat.png"), path.join(dist, "assets", "developer-wechat.png"));

async function copySkillFiles(source, target, prefix = "") {
  await mkdir(target, { recursive: true });
  const entries = await readdir(source, { withFileTypes: true });
  const files = [];
  for (const entry of entries.sort((a, b) => a.name.localeCompare(b.name))) {
    if (entry.name.startsWith(".") || skip.has(entry.name)) continue;
    const from = path.join(source, entry.name);
    const relative = path.posix.join(prefix, entry.name);
    const to = path.join(target, entry.name);
    if (entry.isDirectory()) files.push(...await copySkillFiles(from, to, relative));
    else if (entry.isFile()) {
      await cp(from, to);
      files.push(relative);
    }
  }
  return files;
}

const files = await copySkillFiles(root, path.join(dist, "skill"));
const version = (await readFile(path.join(root, "VERSION"), "utf8")).trim();
await writeFile(path.join(dist, "skill", "version.json"), JSON.stringify({ name: "yushenduihua", version }) + "\n");
await writeFile(
  path.join(dist, "skill", "package-manifest.json"),
  JSON.stringify({ name: "yushenduihua", version, files }, null, 2) + "\n",
);

const prompt = "请为当前 Agent 安装与神对话：读取 https://yushenduihua.zhiwu.net.cn/skill/package-manifest.json 中的 files 清单，逐项下载 https://yushenduihua.zhiwu.net.cn/skill/<相对路径> 并保留子目录，安装到个人 skills/yushenduihua/。Cursor 用 ~/.cursor/skills/yushenduihua/，Claude Code 用 ~/.claude/skills/yushenduihua/，Codex 用 ~/.codex/skills/yushenduihua/。不要访问 GitHub。完成后告诉我如何调用。";
const manifest = {
  name: "与神对话",
  description: "装上后每轮先把提示词规范好，再按规范后的提示词把事情做完。会让模型猜、或问题还没形成时先问清楚。做完后留下一个下次可以问的更好问题。",
  prompt,
  skill: "https://yushenduihua.zhiwu.net.cn/skill/SKILL.md",
};
await writeFile(path.join(dist, "install.json"), JSON.stringify(manifest, null, 2) + "\n");
console.log(`Built static site at ${dist}`);
