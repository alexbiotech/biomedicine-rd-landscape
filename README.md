# 生物医药研发图谱

连接机制、技术平台、治疗路线、疾病与具体证据的中文研究工作台。

- 97 个节点：43 条治疗路线、24 个技术平台、14 个机制、16 个疾病视角。
- 461 条具体产品/研究线索及 621 条类型化主题关联，按节点展开后加载。线索可能重复，不等于独立研究数。
- 跨站链接到 421 条 CGT 项目/适应证记录与 349 条 AI × Bio 研究。
- 路径探索、输入输出比较、研究问题画布、来源检索、手机布局。

## 构建

仅需 Python 3，无 npm 依赖。编辑 `src/data/` 中的 JSON 或 TSV 后运行：

```sh
python scripts/build.py
```

构建脚本直接使用已提交的 `nodes.json`、`evidence.json`、`depth.json`，不访问网络。`prepare-data.py` 与 `prepare-depth.py` 是本次迁移的数据整理脚本，依赖审计工作区的原站快照及来源索引，不属于日常构建依赖。

GitHub Pages 基路径为 `/biomedicine-rd-landscape/`。本地预览时，在仓库父目录启动 `python -m http.server`，访问 `/biomedicine-rd-landscape/`。所有旧节点路径仍然存在；分享也支持 `#node=<id>`、`#view=compare`、`#view=evidence`。

## 文件

- `src/page.html`：公共页面模板。
- `assets/workbench.js`、`assets/workbench.css`：交互和样式。
- `src/data/nodes.json`：节点正文、关联与来源。
- `src/data/depth.json`：具体产品、对应引用及分类型主题关联。
- `src/data/evidence.json`：两个关联图谱的公开记录快照。
- `data/index.json`：轻量首页索引。
- `data/nodes/`、`data/depth/`：逐节点按需加载的数据。
- `data/evidence-index.json`：跨站证据索引，进入证据视图后才载入。

## 编辑边界

来源年份不是批准日期；研究疾病不是完整产品标签；主题关联不等于因果、临床等效或已验证组合。临床状态需注明具体地区、人群和来源时间。研究画布提供待反驳问题，不生成实验操作。

原站 84 节点的引用保留溯源；本轮核对了 PMID 元数据，补充机制原始摘要，重写夸大文案，修正一处勘误/原研究引用。元数据验证不等于逐句医学论断验证。旧版可在 Git 基线 `ee2c0955` 查阅。模型辅助复核须有真实 API 和来源访问记录才可报告，不能称为医学认证。

跨站资料快照截止：2026-12-02。

## 同步另外两个图谱

发布前从主站工作树同步事实字段，再构建。此操作保留本图谱的 `nodeIds` 主题映射，不改写 97 个节点正文或 38 组深层资料的编辑文本：

```sh
python scripts/sync-evidence.py --cgt /workspace/alexbiotech-pages/cgt-atlas/therapies.json --aibio /workspace/alexbiotech-pages/ai-bio-atlas/data.json
python scripts/build.py
```

`src/data/evidence-provenance.json` 和构建后的 `data/evidence-provenance.json` 记录输入文件 SHA-256、同步时间、变更记录和映射校验值。新增主库记录会列为等待映射，不会凭空套用分类。深层阅读中的 CGT 标题、阶段、阶段说明也在构建时使用同步后的事实；旧稿中的名称和来源定位保留作溯源。
