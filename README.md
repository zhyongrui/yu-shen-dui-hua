# 与神对话

装上之后不用点名。每一轮有任务的对话，agent 会先把你的话规范成不用猜的提示词，指出问题、说明改了什么，然后按这份提示词把事情做完，而不是改完就停。做完后会留下一个下次可以问的更好问题。

话里有会让模型猜错的地方（缺事实、要求互相矛盾、指代没有着落、几件事分不清主次），或者这轮还没有形成一个答完就能决定下一步的问题时，先问清楚这几处。问完之前不改写，也不做。

对话里叫「与神对话」。安装用的文件夹名是 `yushenduihua`：Cursor、Claude Code、Codex 的 skill 标识只能用小写英文和连字符。三家用的是同一份 `SKILL.md`。

官网：[yushenduihua.zhiwu.net.cn](https://yushenduihua.zhiwu.net.cn/)。把官网里的安装提示词发给 Agent，它会按 `install.json` 把 skill 装到个人 skills 目录，并在使用时自动检查更新。

## 安装

也可以把这个仓库放到 skills 目录，文件夹名保持 `yushenduihua`。

```bash
mkdir -p ~/.cursor/skills ~/.claude/skills ~/.codex/skills
ln -s "$(pwd)" ~/.cursor/skills/yushenduihua
ln -s "$(pwd)" ~/.claude/skills/yushenduihua
ln -s "$(pwd)" ~/.codex/skills/yushenduihua
```

| 产品 | 路径 |
| --- | --- |
| Cursor（所有项目） | `~/.cursor/skills/yushenduihua` |
| Cursor（只在某个项目） | 该项目下的 `.cursor/skills/yushenduihua` |
| Claude Code | `~/.claude/skills/yushenduihua` |
| Codex | `~/.codex/skills/yushenduihua` |

其他认 [Agent Skills](https://agentskills.io) 的产品，可以放到 `~/.agents/skills/yushenduihua`。

要复制而不是链接时，复制后的文件夹也要叫 `yushenduihua`，里面要有 `SKILL.md`。目标位置已经有同名文件夹时，先挪走再放，避免盖掉本地修改。装好后从下一轮对话开始生效。

## 怎么用

直接说你要做的事。不用说「用与神对话」。

你会看到两种结果：

- 这轮的话会让模型猜，或者问题还没形成：先问那几处，这一轮不改写，也不做
- 意图清楚：原提示词的问题、改了什么、规范后的提示词、一句下次可以自己写上的话、一个下次可以问的更好问题，然后按那份提示词把事情做完
