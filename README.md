# 生物医药研发图谱

连接机制、技术平台、治疗路线、疾病与具体证据的中文研究工作台。

- 节点覆盖治疗路线、技术平台、生物机制和疾病视角；当前数量由构建生成。
- 保留原站 461 条例子的一对多溯源及 655 条类型化主题关联，按节点展开后加载。拆分后的当前条目数见公开审计；条目可能重复，不等于独立研究数。
- 跨站链接到 CGT 项目/适应证记录与 AI × Bio 研究，当前数量由同步后的数据构建生成。
- 路径探索、输入输出比较、研究问题画布、来源检索、手机布局。

## 2026-12-28 资料范围

105 个主题节点覆盖 44 条治疗路线、31 个技术平台、14 个生物机制和 16 个疾病视角。证据索引连接 507 条 CGT 记录和 550 条 AI × Bio 记录。近期进展收录 38 条，深层阅读共 513 条线索。

- `#view=evidence&scope=new` 显示最近一次跨站更新收录的项目。可按关联主题、集合和类型筛选，也可按论文题名、作者、PMID、DOI 或 NCT 编号检索。选择作者名可查看相同署名的研究。导出 JSON 或 CSV 包含全部筛选结果。
- `#view=evidence&scope=outcomes` 展开定量终点。数值须和各自的人群、观察窗口、对照与出处一同解读。
- `#view=atlas&node=tech-clinical-endpoints` 和另外五个主题提供可切换的原文解读。引用位置在构建时由来源网址定位。
- `#view=updates&item=focus-cgt-zenddmya` 打开单条进展，`#view=updates&topic=tech-model-validation` 查看某一主题的全部进展。
- `#view=compare&nodes=tech-digital-pathology,tech-spatial-omics` 通过链接查看对比。链接内的组合与本地保存的组合独立。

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
- `src/data/evidence-readings.json`：解读案例、数值、限定条件和对应原文链接。
- `src/data/late-2026.json`：2026 年 9–12 月已核对进展、限制与来源。
- `data/index.json`：轻量首页索引。
- `data/nodes/`、`data/depth/`：逐节点按需加载的数据。
- `data/evidence-index.json`：跨站证据索引，进入证据视图后才载入。

## 编辑边界

来源年份不是批准日期；研究疾病不是完整产品标签；主题关联不等于因果、临床等效或已验证组合。临床状态需注明具体地区、人群和来源时间。研究画布提供待反驳问题，不生成实验操作。

原站 84 节点的引用保留溯源；本轮核对了 PMID 元数据，补充机制原始摘要，重写夸大文案，修正一处勘误/原研究引用。元数据验证不等于逐句医学论断验证。旧版可在 Git 基线 `ee2c0955` 查阅。模型辅助复核须有真实 API 和来源访问记录才可报告，不能称为医学认证。

跨站资料快照与近期进展更新至 2026-12-28。进展按所列来源的发表、决定或公告日期排列。收录日期与发表日期分别记录。

## 同步另外两个图谱

发布前从已公开版本的只读快照同步事实字段，再构建。不要把未发布工作树当成公开来源。此操作保留既有 `nodeIds` 主题映射与科学正文；精确研究 ID 对应的引用元数据随公开主库更新：

```sh
python scripts/sync-evidence.py --cgt "$PUBLISHED_SNAPSHOT/cgt-atlas/therapies.json" --aibio "$PUBLISHED_SNAPSHOT/ai-bio-atlas/data.json" --source-commit "$PUBLISHED_COMMIT"
python scripts/sync-linked-evidence.py --cgt "$PUBLISHED_SNAPSHOT/cgt-atlas/therapies.json" --source-commit "$PUBLISHED_COMMIT"
python scripts/build.py
```

`src/data/evidence-provenance.json` 和构建后的 `data/evidence-provenance.json` 记录输入文件 SHA-256、同步时间、变更记录和映射校验值。新增主库记录只采用 `src/data/evidence-new-mappings.json` 中明确审核的映射；其余列为等待映射，不会凭空套用分类。深层阅读中的 CGT 标题、阶段、阶段说明也在构建时使用同步后的事实；旧稿中的名称和来源定位保留作溯源。

## 可复查的结构与文献身份

`data/structural-audit.json` 包含计数口径、唯一键、筛选正反例、画布状态规则、14 个机制例证及构建输入哈希。`data/migration-audit.json` 保留全部 84 个旧节点、后续新增节点、原站 461 条例子及拆分后的逐条引用映射。`data/bibliography-audit.json` 公开 2,741 个不同 PMID 的逐条检索状态和原查询地址。

这些是数据与实现的检查记录，不是医疗认证，也不能代替论断与研究结果的核验。例子数量与 655 条关联均按路线页出现次数，允许跨页重复。文献元数据未返回也不等于文献无效。普通构建会重新生成当前结构哈希与筛选例证；迁移与文献身份资料来自存档快照。

节点文案同时维护在 `src/data/*-notes.tsv`。独立核对后新增的一手引用保存在 `src/data/curation-references.json`，迁移脚本会保留这些引用，避免重新整理时丢失；正常 `build.py` 仍直接读取当前 JSON，不重新解释科学内容。

## 生物关系示意图

14 个机制节点各有不同的细胞、分子或组织关系图，保留促进、抑制、关联三类连线和单独的证据边界。结构与连线可点击，也支持 Tab、Enter 和空格。手机采用独立的纵向布局；图示不按比例，不能从机制推断临床有效性。

`src/data/mechanism-diagrams.json` 是可维护的图示数据，构建时仅写入对应机制节点的按需 JSON；`assets/mechanism-ui.js` 是单独加载的 SVG 渲染与交互模块。事实文案变动需要同步轻量审查记录；纯坐标和样式不改变科学论断。图示没有实验步骤、参数或构建设计。

源核对后的深层修订保存在 `src/data/depth-curation.json`，按原例子 ID 覆盖并允许拆分；`originalExampleId` 保留一对多的溯源，来源日期注明其类型。

## 覆盖与待查范围

`data/coverage-audit.json` 区分题录返回、摘要可用、登记可访问、已做的产品/人群纠正及待查候选；方法页只按实际计数显示。它不声称全球穷尽，也不把访问成功当成逐句医学核验。`src/data/coverage-source-snapshot.json` 保存来源身份和返回内容哈希，构建按当前引用计算覆盖。

`refresh-reading-lineage.py` 在构建时从原例子标识刷新一对多映射，防止新拆分后审计计数过期。

`PUBLISHED_SNAPSHOT` 与 `PUBLISHED_COMMIT` 指向已经公开验证的快照目录和提交。深层新关联只使用 `src/data/depth-evidence-mappings.json` 中审核过的精确记录 ID，不凭名称相似自动连接。临床 AI、科研智能体两类技术节点与治疗路线分开展示。

论文日期默认保留核实过的发表年；题录系统可能补齐的月首日期不当作精确出版日。登记公开更新日、标签版本、监管决定或更正函分别标记，不能互换。
