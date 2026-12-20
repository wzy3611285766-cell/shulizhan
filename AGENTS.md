# 数理斩 · CodeBuddy 协作规范

## 触发词：继续工作

用户消息是「继续工作」（可带一句补充）时：先 Read `C:\Users\Lenovo\.codebuddy\workflow\继续工作-工作流.md`，严格按其中阶段 0–5 执行，并遵守本文件的项目适配。与母版冲突时，以本文件的红线为准。

## 项目事实

- 形态：单文件 HTML 学习应用；源码在 `src/`，拼接顺序与产物名见 `tools/build.py`
- 产物：`数理斩2.0.0.html` + `cloud/index.html`（脚本生成，禁止手改；文件名里的 2.0.0 是历史命名）
- 构建：`python tools/build.py`
- 只比对不写盘：`python tools/build.py --check`
- 自检：`python tools/check.py`（复制产物到临时页，用本机 Chrome/Edge `--dump-dom` 跑无头闭环）
- 轮次报告：每轮在 `reports/` 新增 `YYYY-MM-DD-iteration-NN.md`（NN 为现有最大编号 +1，两位；当前最新为 `2026-12-18-iteration-16.md`）
- 版本：产物文件名 / 报告里引用；改版本号需人工确认

## 巡检清单（阶段 0，只读）

1. `git status --short` 与当前分支
2. `python tools/build.py --check` 是否一致
3. `reports/` 最新编号，与上一轮汇报对得上
4. 上一轮汇报里的「还剩什么 / 下一步」

## 红线

- 不 push、不部署、不上传 `cloud/`
- 不手改 `数理斩2.0.0.html` 与 `cloud/index.html`；不调换 `tools/build.py` 的 `PARTS` 顺序
- 不改 `reports/` 里的历史报告，只新增本轮报告
- 不新增依赖（`tools/check.py` 只用本机 Chrome/Edge）
- 只本地 commit，不 push
