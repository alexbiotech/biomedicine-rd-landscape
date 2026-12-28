#!/usr/bin/env python3
"""Apply the late-2026 editorial pass to versioned source data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODES = ROOT / "src/data/nodes.json"
DEPTH = ROOT / "src/data/depth.json"
MODALITY_NOTES = ROOT / "src/data/modality-notes.tsv"
TECH_NOTES = ROOT / "src/data/technology-notes.tsv"

REVIEWED = "2026-12-28"
SNAPSHOT = "2026-12-28"


def ref(id_, title, url, year, typ, scope, identifier="", doi=""):
    return {
        "id": id_,
        "title": title,
        "url": url,
        "year": year,
        "type": typ,
        "scope": scope,
        "identifier": identifier,
        "doi": doi,
        "verifiedMetadata": True,
    }


def add_refs(node, refs):
    have = {r.get("url") for r in node["references"]}
    have |= {r.get("identifier") for r in node["references"] if r.get("identifier")}
    for item in refs:
        if item["url"] in have or (item.get("identifier") and item["identifier"] in have):
            continue
        node["references"].append(item)
        have.add(item["url"])
        if item.get("identifier"):
            have.add(item["identifier"])


def add_rel(nodes, a, b):
    by = {n["id"]: n for n in nodes}
    if b not in by[a]["relations"]:
        by[a]["relations"].append(b)
    if a not in by[b]["relations"]:
        by[b]["relations"].append(a)


def product(id_, name, target, context, year, source, scope, date="", date_kind="", reviewed=None):
    item = {
        "id": id_,
        "name": name,
        "target": target,
        "researchContext": context,
        "sourceYear": year,
        "source": source,
        "primarySources": [],
        "cgtLinks": [],
        "scope": scope,
        "reviewedSources": reviewed or [],
        "sourceDate": date or str(year),
        "sourceDateKind": date_kind or "论文发表年",
        "curation": {
            "status": "primary-source-scope-reviewed",
            "verifiedAt": REVIEWED,
            "scope": "核对本条来源身份、研究对象与证据边界；不是完整医学审查。",
        },
    }
    return item


nodes = json.loads(NODES.read_text())
depth = json.loads(DEPTH.read_text())
by = {n["id"]: n for n in nodes}
depth_by = {d["id"]: d for d in depth}

# --- node copy ---
by["na-mrna-circrna"]["summary"] = (
    "通过RNA提供暂时的蛋白表达信息。传染病疫苗、个体化肿瘤新抗原治疗、罕见病蛋白替代和自扩增RNA需分别评价。"
)
by["na-mrna-circrna"]["evidenceNote"] = (
    "2026年III期黑色素瘤研究显示intismeran联合pembrolizumab改善无复发生存，但中期总生存未跨过预设边界，且当时仍属审评而非批准。"
    "mRNA-3927的注册研究为开放标签自身对照，54%与52%不能按随机对照解读。动物saRNA结果不能外推为人体心衰治疗。"
)
by["na-gene-editing"]["summary"] = (
    "改变DNA相关信息，探索纠正缺陷或改变疾病相关功能。体外与体内递送、碱基编辑与prime editing的人体证据阶段不同。"
)
by["na-gene-editing"]["evidenceNote"] = (
    "PM359提供体外prime editing人体研究论文。PM577a在2026年进入体内首次给药，登记主要评价安全性，尚无公开疗效。"
    "MP-BE与Arc衣壳仍是细胞或小鼠证据。持久改变不能等同永久治愈。"
)
by["tech-lnp-nanoparticle"]["evidenceNote"] = (
    "2026年研究分别讨论阴离子脂质对免疫原性的调节、耐热固态配方，以及离子化脂质比较。"
    "这些结果来自配方实验或动物模型，组织信号与人体治疗窗口仍需分开评价。"
)
by["tech-ai-structure-design"]["summary"] = (
    "利用序列与结构信息估计分子构象或相互作用，并扩展到RNA与核酸–蛋白复合物设计。结构可设计不等于功能或临床活性。"
)
by["tech-ai-structure-design"]["evidenceNote"] = (
    "RFDpoly、NA-MPNN与RFdiffusion3提供可核对的计算方法与部分实验验证。"
    "结构或酶活读出不能代替亲和力、细胞功能或临床结局。"
)
by["tech-virtual-cell-foundation"]["evidenceNote"] = (
    "2026年虚拟细胞挑战赛最高分0.440，0是细胞背景均值、1是独立重复实验，该分数不是准确率。"
    "CellGemma的CAR-T增敏结果来自细胞共培养，不是人体治疗证据。"
)
by["tech-research-agents"]["evidenceNote"] = (
    "RhoAgent与COMPASS把设计或检索接到实验或可搜索数据库。代理评分、预印本资源和紧凑程序基准都需要独立验证。"
    "life.zip为作者自报，RNA与组织差异不确定，蛋白规则低于更强的冻结模型。"
)
by["tech-lab-automation-closedloop"]["evidenceNote"] = (
    "AGENT与RhoAgent展示特定任务上的实验反馈闭环。公开讨论仍把可靠、可规模化的湿实验通量视为瓶颈；这是流程约束，不是已实现的全自动药物发现。"
)
by["tech-ai-smallmol-rna"]["evidenceNote"] = (
    "RhoAgent与NA-MPNN扩展了功能RNA和核酸序列设计工具。计算或实验室功能读出仍需按具体构建体解释。"
)
by["tech-ai-genomics"]["evidenceNote"] = (
    "COMPASS用基因组语言模型整理原核非编码序列，属于发现资源与预印本，簇功能仍需实验确认。"
)
by["tech-nonviral-bio-carriers"]["evidenceNote"] = (
    "重组Arc衣壳可在小鼠肌肉递送Cas9并报告最高18%外显子跳跃。这是临床前递送证据，不是人体基因编辑结果。"
)
by["dis-oncology-solid"]["evidenceNote"] = (
    "intismeran黑色素瘤III期达到无复发生存与远处转移无病生存终点，中期总生存尚未成熟。"
    "膀胱癌II期目前只有公司口径的扩展信号。不同癌种结果不能互相替代。"
)
by["dis-rare-genetic"]["evidenceNote"] = (
    "mRNA-3927注册研究与PM577a首次给药分别代表蛋白替代和体内编辑的不同证据阶段。"
    "自身对照百分比与首次给药都不能写成已证实的长期临床获益。"
)
by["dis-hepatic"]["evidenceNote"] = (
    "Wilson病体内prime editing已进入首次给药与安全性观察。肝脏是作用部位，也是编辑与递送风险需要同时评价的器官。"
)
by["cell-car-t"]["evidenceNote"] = (
    "已批准CAR-T产品与早期研究仍按具体抗原和人群评价。CellGemma提高GPNMB表达并增敏CAR-T的结果来自细胞实验。"
)
by["cell-treg-tolerogenic"]["evidenceNote"] = (
    "DOPG mRNA-LNP在小鼠多发性硬化模型中减轻疾病，属于抗原特异性耐受的临床前信号，不能证明人体长期停药耐受。"
)
by["dis-cardiovascular"]["evidenceNote"] = (
    "m5C优化saRNA在小鼠和兔心脏模型中提高表达并改善心梗后功能。动物心功能改善不是人体心衰治疗证据。"
)
by["dis-autoimmune"]["evidenceNote"] = (
    "耐受性mRNA-LNP目前主要是小鼠模型证据。免疫指标或动物疾病评分改善不等于人体疾病控制。"
)
by["na-aptamer-ncrna"]["evidenceNote"] = (
    "RFDpoly、RhoAgent与COMPASS分别推进RNA结构设计、功能RNA迭代和非编码序列编目。识别或设计成功不等于临床作用。"
)

for nid in [
    "na-mrna-circrna",
    "na-gene-editing",
    "na-rna-editing",
    "na-aptamer-ncrna",
    "tech-lnp-nanoparticle",
    "tech-ai-structure-design",
    "tech-virtual-cell-foundation",
    "tech-research-agents",
    "tech-lab-automation-closedloop",
    "tech-ai-smallmol-rna",
    "tech-ai-genomics",
    "tech-nonviral-bio-carriers",
    "dis-oncology-solid",
    "dis-rare-genetic",
    "dis-hepatic",
    "dis-cardiovascular",
    "dis-autoimmune",
    "cell-car-t",
    "cell-treg-tolerogenic",
    "bio-cancer-immunity-cycle",
    "bio-central-dogma-rna",
    "bio-innate-sensing",
]:
    by[nid]["reviewedAt"] = REVIEWED
    by[nid]["sourceSnapshot"] = SNAPSHOT

# --- references ---
add_refs(by["na-mrna-circrna"], [
    ref("ref-long-2026-scope", "Intismeran Autogene plus Pembrolizumab for Resected Stage IIB to IV Melanoma.",
        "https://pubmed.ncbi.nlm.nih.gov/43013837/", 2026, "原始论文",
        "已读取题录与摘要：III期、1137人、中位随访24.6个月；24个月RFS 82.2%对70.0%。摘要未给出总生存结论。",
        "43013837", "10.1056/nejmoa2609762"),
    ref("ref-merck-priority-2026", "Merck and Moderna receive U.S. FDA priority review for intismeran autogene plus KEYTRUDA",
        "https://www.merck.com/news/merck-and-moderna-receive-u-s-fda-priority-review-for-intismeran-autogene-plus-keytruda-pembrolizumab-as-adjuvant-therapy-for-completely-resected-stage-iib-iv-melanoma/",
        2026, "公司新闻稿", "2026-12-22：BLA优先审评，PDUFA 2027-06-28。优先审评不是批准。"),
    ref("ref-onclive-intismeran-2026", "FDA Grants Priority Review to Intismeran/Pembrolizumab in Melanoma",
        "https://www.onclive.com/view/fda-grants-priority-review-to-intismeran-pembrolizumab-in-melanoma",
        2026, "专业媒体", "转述中期总生存未跨过预设边界，以及停药比例16.6%对9.5%。"),
    ref("ref-mrna3927-2026-news", "Moderna/Recordati mRNA drug hits the mark in rare disease PA",
        "https://pharmaphorum.com/news/modernarecordati-mrna-drug-hits-mark-rare-disease-pa",
        2026, "专业媒体", "公司口径：代谢失代偿事件减少54%，相关住院减少52%。正文误写编号不采用。"),
    ref("ref-mrna3927-bioweek", "Moderna Reports 54% Fewer Metabolic Crises, Measured Against Patients' Own Past Year",
        "https://bioweek.com/moderna-reports-54-fewer-metabolic-crises-measured-against-patients-own-past-year/",
        2026, "专业媒体", "说明24人开放标签自身对照、完整数据未公布。"),
    ref("ref-sarna-2026", "Base-optimized self-amplifying RNA enables low-dose administration for cardiac expression and post-myocardial infarction recovery.",
        "https://pubmed.ncbi.nlm.nih.gov/43224010/", 2026, "原始论文",
        "已读取摘要：小鼠同剂量表达高31.5倍；心梗后VEGF saRNA改善动物心功能。不是人体证据。",
        "43224010", "10.1038/s41551-026-01835-z"),
])
add_refs(by["na-gene-editing"], [
    ref("ref-pm577a-registry", "A Phase 1/2 Clinical Study to Evaluate Safety, Tolerability, Biological Activity, and Initial Efficacy of Prime Editing (PM577a) for Wilson Disease",
        "https://clinicaltrials.gov/study/NCT07748403", 2026, "临床登记",
        "登记支持干预、人群与分期；主要终点为安全性。登记不提供疗效。", "NCT07748403"),
    ref("ref-pet-pm577a", "First patient receives prime editing therapy for Wilson's disease",
        "https://www.progress.org.uk/first-patient-receives-prime-editing-therapy-for-wilsons-disease/",
        2026, "专业媒体", "转述2026-10-05首次给药；初步临床数据预计2027年。"),
    ref("ref-mpbe-2026", "Mismatch-programmed ADARs enable precision adenine and cytosine DNA base editing.",
        "https://pubmed.ncbi.nlm.nih.gov/43155168/", 2026, "原始论文",
        "已读取摘要：MP-ABE内源位点最高32.9%，胞嘧啶编辑最高约3%。细胞实验。",
        "43155168", "10.1038/s41587-026-03367-y"),
    ref("ref-darc1-2026", "In vitro-reconstituted Drosophila Arc capsids deliver gene editors to dystrophic muscle.",
        "https://pubmed.ncbi.nlm.nih.gov/43155071/", 2026, "原始论文",
        "已读取摘要：mdx小鼠最高18%外显子跳跃。临床前。",
        "43155071", "10.1038/s41467-026-79058-8"),
])
add_refs(by["tech-lnp-nanoparticle"], [
    ref("ref-dopg-2026", "Anionic Lipids Modulate mRNA-Lipid Nanoparticle Immunogenicity and Confer Protection in a Mouse Model of Multiple Sclerosis.",
        "https://pubmed.ncbi.nlm.nih.gov/43139479/", 2026, "原始论文",
        "已读取摘要：40种配方；DOPG配方在小鼠模型减轻疾病。",
        "43139479", "10.1021/acsnano.6c00485"),
    ref("ref-agent-2026", "Accelerated discovery of thermostable mRNA-lipid nanoparticle vaccines using data-efficient AI.",
        "https://pubmed.ncbi.nlm.nih.gov/42806112/", 2026, "原始论文",
        "已读取摘要：37°C存放超过2个月保留100%生物活性；动物免疫反应不劣于新鲜疫苗。",
        "42806112", "10.1038/s41587-026-03331-w"),
    ref("ref-ionizable-2026", "Ionizable lipid impact on mRNA vaccine formulation properties and immunogenicity.",
        "https://pubmed.ncbi.nlm.nih.gov/42906694/", 2026, "论文元数据",
        "题录已核验；比较离子化脂质对LNP结构与免疫原性的影响。",
        "42906694", "10.1016/j.jconrel.2026.115467"),
])
add_refs(by["tech-ai-structure-design"], [
    ref("ref-rfdpoly-2026", "De novo design of RNA and nucleoprotein complexes.",
        "https://pubmed.ncbi.nlm.nih.gov/43149754/", 2026, "原始论文",
        "已读取摘要：RFDpoly设计RNA折叠与蛋白–核酸组装，并用SHAPE-seq、电镜和晶体结构验证。",
        "43149754", "10.1038/s41592-026-03340-2"),
    ref("ref-nampnn-2026", "Nucleic acid sequence design and protein-DNA specificity prediction with NA-MPNN.",
        "https://pubmed.ncbi.nlm.nih.gov/43149755/", 2026, "原始论文",
        "已读取摘要：共享几何图上的核酸序列设计与蛋白–DNA特异性预测。",
        "43149755", "10.1038/s41592-026-03313-5"),
    ref("ref-rfd3-2026", "Atomic functional site scaffolding in biopolymers with RFdiffusion3.",
        "https://pubmed.ncbi.nlm.nih.gov/42879533/", 2026, "原始论文",
        "已读取摘要：原子约束设计；零样本96构建体中得到有活性酶。",
        "42879533", "10.1126/science.aeh2982"),
])
add_refs(by["tech-ai-smallmol-rna"], [
    ref("ref-rhoagent-2026", "Programmable functional RNA design with a virtual scientist.",
        "https://pubmed.ncbi.nlm.nih.gov/43058249/", 2026, "原始论文",
        "已读取摘要：实验反馈迭代；hovlinc切割最高约六倍，适配体荧光提高230%。",
        "43058249", "10.1038/s41587-026-03362-3"),
])
add_refs(by["tech-research-agents"], [
    ref("ref-rhoagent-2026-agents", "Programmable functional RNA design with a virtual scientist.",
        "https://pubmed.ncbi.nlm.nih.gov/43058249/", 2026, "原始论文",
        "闭环设计系统的实验室验证，不是临床结果。",
        "43058249", "10.1038/s41587-026-03362-3"),
    ref("ref-compass-about", "About COMPASS",
        "https://compass.arcinstitute.org/about", 2026, "研究资源",
        "3.76亿条基因间序列、网站簇与MCP说明；对应预印本。"),
    ref("ref-lifezip-blog", "life.zip: Can tiny programs beat biological foundation models?",
        "https://weiminwu2000.github.io/blog/life-zip.html", 2026, "作者研究笔记",
        "作者自报基准与限制；未独立重跑。"),
])
add_refs(by["tech-ai-genomics"], [
    ref("ref-compass-about-genomics", "About COMPASS",
        "https://compass.arcinstitute.org/about", 2026, "研究资源",
        "原核非编码序列图谱；预印本DOI 10.64898/2026.10.21.760802。"),
    ref("ref-compass-doi", "Systematic mapping of the prokaryotic noncoding sequence space with a genomic language model.",
        "https://doi.org/10.64898/2026.10.21.760802", 2026, "预印本",
        "预印本，未经同行评议最终版本核对。", "", "10.64898/2026.10.21.760802"),
])
add_refs(by["tech-virtual-cell-foundation"], [
    ref("ref-vcc-2026", "Virtual Cell Challenge 2026: Winners and Wrap-Up",
        "https://arcinstitute.org/news/virtual-cell-challenge-2026-wrap-up", 2026, "竞赛总结",
        "最高分0.440；0为细胞背景均值，1为独立重复实验；不是准确率。"),
    ref("ref-cellgemma-blog", "CellGemma: Predicting cell responses to help accelerate cancer research",
        "https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/", 2026, "机构说明",
        "CAR-T增敏为细胞共培养验证；训练数据超过5.64亿个细胞状态。"),
])
add_refs(by["tech-nonviral-bio-carriers"], [
    ref("ref-darc1-carriers", "In vitro-reconstituted Drosophila Arc capsids deliver gene editors to dystrophic muscle.",
        "https://pubmed.ncbi.nlm.nih.gov/43155071/", 2026, "原始论文",
        "体外组装衣壳的小鼠递送证据。",
        "43155071", "10.1038/s41467-026-79058-8"),
])
add_refs(by["tech-lab-automation-closedloop"], [
    ref("ref-agent-closedloop", "Accelerated discovery of thermostable mRNA-lipid nanoparticle vaccines using data-efficient AI.",
        "https://pubmed.ncbi.nlm.nih.gov/42806112/", 2026, "原始论文",
        "高通量实验与贝叶斯优化闭环的配方例证。",
        "42806112", "10.1038/s41587-026-03331-w"),
    ref("ref-booth-2026", "The Fruits of AI Drug Abundance: Indigestion In The Near Term",
        "https://lifescivc.com/2026/10/the-fruits-of-ai-drug-abundance-indigestion-in-the-near-term/",
        2026, "观点", "投资人预测，不是生产率统计。"),
    ref("ref-a16z-2026", "Big Pharma Can Rival Big Software",
        "https://a16z.com/big-pharma-can-rival-big-software/",
        2026, "观点", "投资机构文章；生物学仍然很难被单列为约束。"),
])
add_refs(by["dis-oncology-solid"], [
    ref("ref-long-2026-onc", "Intismeran Autogene plus Pembrolizumab for Resected Stage IIB to IV Melanoma.",
        "https://pubmed.ncbi.nlm.nih.gov/43013837/", 2026, "原始论文",
        "黑色素瘤辅助治疗III期摘要。", "43013837", "10.1056/nejmoa2609762"),
    ref("ref-stat-bladder-2026", "mRNA cancer vaccine from Merck and Moderna shows sign of efficacy in bladder cancer",
        "https://www.statnews.com/2026/12/17/mrna-cancer-vaccine-shows-efficacy-in-bladder-cancer-merck-moderna/",
        2026, "专业媒体", "210人研究；公司未公布详细数据。"),
])
add_refs(by["dis-rare-genetic"], [
    ref("ref-mrna3927-rare", "Moderna Reports 54% Fewer Metabolic Crises, Measured Against Patients' Own Past Year",
        "https://bioweek.com/moderna-reports-54-fewer-metabolic-crises-measured-against-patients-own-past-year/",
        2026, "专业媒体", "自身对照与未公布完整数据的限制。"),
])
add_refs(by["dis-hepatic"], [
    ref("ref-pm577a-hepatic", "ClinicalTrials.gov NCT07748403",
        "https://clinicaltrials.gov/study/NCT07748403", 2026, "临床登记",
        "Wilson病体内prime editing登记。", "NCT07748403"),
])
add_refs(by["cell-car-t"], [
    ref("ref-cellgemma-cart", "CellGemma: Predicting cell responses to help accelerate cancer research",
        "https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/", 2026, "机构说明",
        "细胞实验中的CAR-T增敏，不是人体疗效。"),
])
add_refs(by["na-aptamer-ncrna"], [
    ref("ref-rfdpoly-ncrna", "De novo design of RNA and nucleoprotein complexes.",
        "https://pubmed.ncbi.nlm.nih.gov/43149754/", 2026, "原始论文",
        "RNA三级结构从头设计。", "43149754", "10.1038/s41592-026-03340-2"),
])
add_refs(by["bio-cancer-immunity-cycle"], [
    ref("ref-long-2026-cycle", "Intismeran Autogene plus Pembrolizumab for Resected Stage IIB to IV Melanoma.",
        "https://pubmed.ncbi.nlm.nih.gov/43013837/", 2026, "原始论文",
        "个体化新抗原治疗联合PD-1阻断的III期临床例证，适用范围限于该研究。",
        "43013837", "10.1056/nejmoa2609762"),
])

# --- relations ---
add_rel(nodes, "tech-ai-structure-design", "na-mrna-circrna")
add_rel(nodes, "tech-ai-structure-design", "na-aptamer-ncrna")
add_rel(nodes, "tech-ai-genomics", "na-aptamer-ncrna")
add_rel(nodes, "tech-research-agents", "tech-ai-structure-design")
add_rel(nodes, "tech-nonviral-bio-carriers", "dis-rare-genetic")
add_rel(nodes, "na-mrna-circrna", "dis-cardiovascular")
add_rel(nodes, "na-mrna-circrna", "dis-metabolic")

# --- depth products ---
for p in depth_by["na-mrna-circrna"]["products"]:
    if p["id"] == "na-mrna-circrna-example-6":
        p["scope"] = (
            "INTerpath-001：1,137人，中位随访24.6个月，24个月RFS 82.2%对70.0%，DMFS 88.5%对80.2%。"
            "FDA于2026-12-22给予优先审评，PDUFA 2027-06-28。中期总生存未跨过预设边界。优先审评不是批准。"
        )
        p["sourceDate"] = "2026-12-17"
        p["sourceDateKind"] = "论文发表"
        p["reviewedSources"] = [
            {"title": "Merck/Moderna FDA priority review release", "url": "https://www.merck.com/news/merck-and-moderna-receive-u-s-fda-priority-review-for-intismeran-autogene-plus-keytruda-pembrolizumab-as-adjuvant-therapy-for-completely-resected-stage-iib-iv-melanoma/", "type": "公司新闻稿", "scope": "PDUFA 2027-06-28；优先审评不是批准。"},
            {"title": "OncLive summary of interim OS and discontinuation", "url": "https://www.onclive.com/view/fda-grants-priority-review-to-intismeran-pembrolizumab-in-melanoma", "type": "专业媒体", "scope": "中期总生存未达标；停用任一研究药物16.6%对9.5%。"},
        ]
        p["curation"] = {"status": "primary-source-scope-reviewed", "verifiedAt": REVIEWED, "scope": "核对III期摘要、优先审评日期与总生存限制。"}
    if p["id"] == "na-mrna-circrna-example-8":
        p["sourceYear"] = 2026
        p["scope"] = (
            "2026年开放标签注册研究公司口径：约12个月代谢失代偿事件减少54%，相关住院减少52%。"
            "比较对象是同一批患者用药前时期；24人队列；完整数据未公布。2024年论文是更早的剂量探索，不能与这两个百分比直接对比。"
        )
        p["sourceDate"] = "2026-12-24"
        p["sourceDateKind"] = "公司结果公布"
        p["reviewedSources"] = [
            {"title": "pharmaphorum report of mRNA-3927 pivotal result", "url": "https://pharmaphorum.com/news/modernarecordati-mrna-drug-hits-mark-rare-disease-pa", "type": "专业媒体", "scope": "54%与52%来自公司相关报道。"},
            {"title": "BioWeek on historical-baseline comparison", "url": "https://bioweek.com/moderna-reports-54-fewer-metabolic-crises-measured-against-patients-own-past-year/", "type": "专业媒体", "scope": "自身对照、24人、完整数据未公布。"},
        ]
        p["curation"] = {"status": "primary-source-scope-reviewed", "verifiedAt": REVIEWED, "scope": "核对公司口径数字与自身对照限制。"}

for p in depth_by["na-gene-editing"]["products"]:
    if p["id"] == "na-gene-editing-example-7":
        p["name"] = "PM577a"
        p["target"] = "ATP7B p.H1069Q"
        p["scope"] = (
            "登记为Wilson病I/II期、单次静脉LNP递送的体内prime editing，主要终点是安全性。"
            "2026-10-05公司宣布首位患者给药；尚无公开疗效，初步数据预计2027年。首次给药不是疗效证明。"
        )
        p["sourceDate"] = "2026-12"
        p["sourceDateKind"] = "登记与首次给药报道"
        p["reviewedSources"] = [
            {"title": "PET report of first patient dosing", "url": "https://www.progress.org.uk/first-patient-receives-prime-editing-therapy-for-wilsons-disease/", "type": "专业媒体", "scope": "转述首次给药；初步临床数据预计2027年。"},
        ]
        p["curation"] = {"status": "primary-source-scope-reviewed", "verifiedAt": REVIEWED, "scope": "核对登记与首次给药报道；不写入疗效。"}

new_products = {
    "na-mrna-circrna": [
        product(
            "na-mrna-circrna-late-2026-sarna",
            "m5C优化心脏saRNA（临床前）",
            "报告基因及VEGF",
            "小鼠与兔心肌梗死模型中的心脏表达与功能",
            2026,
            {"id": "reviewed-pmid-43224010", "title": "Base-optimized self-amplifying RNA enables low-dose administration for cardiac expression and post-myocardial infarction recovery.", "url": "https://pubmed.ncbi.nlm.nih.gov/43224010/", "year": 2026, "type": "原始论文", "scope": "已读取摘要；动物模型。", "identifier": "43224010", "doi": "10.1038/s41551-026-01835-z", "verifiedMetadata": True},
            "小鼠同剂量荧光素酶表达高31.5倍；VEGF saRNA改善心梗后动物心功能。不是人体治疗证据。",
            "2026-12-21",
            "论文发表",
        ),
        product(
            "na-mrna-circrna-late-2026-bladder",
            "intismeran：膀胱癌II期信号",
            "患者个体化肿瘤新抗原",
            "高危肌层浸润性尿路上皮癌",
            2026,
            {"id": "reviewed-stat-bladder-2026", "title": "mRNA cancer vaccine from Merck and Moderna shows sign of efficacy in bladder cancer", "url": "https://www.statnews.com/2026/12/17/mrna-cancer-vaccine-shows-efficacy-in-bladder-cancer-merck-moderna/", "year": 2026, "type": "专业媒体", "scope": "公司称达到扩展标准，未公布详细数据。", "identifier": "", "doi": "", "verifiedMetadata": True},
            "210人研究的中期信号。详细终点未公布，不能套用黑色素瘤III期数字。",
            "2026-12-17",
            "媒体报道",
        ),
    ],
    "na-gene-editing": [
        product(
            "na-gene-editing-late-2026-mpbe",
            "MP-BE（错配编程ADAR碱基编辑）",
            "DNA目标腺嘌呤或胞嘧啶",
            "HEK293T内源位点及Hurler / TP53剪接位点细胞模型",
            2026,
            {"id": "reviewed-pmid-43155168", "title": "Mismatch-programmed ADARs enable precision adenine and cytosine DNA base editing.", "url": "https://pubmed.ncbi.nlm.nih.gov/43155168/", "year": 2026, "type": "原始论文", "scope": "已读取摘要；细胞实验。", "identifier": "43155168", "doi": "10.1038/s41587-026-03367-y", "verifiedMetadata": True},
            "MP-ABE内源位点最高32.9%，胞嘧啶编辑最高约3%。细胞功能恢复不是人体治疗证据。",
            "2026-12-08",
            "论文在线",
        ),
    ],
}

for node_id, items in new_products.items():
    existing = {p["id"] for p in depth_by[node_id]["products"]}
    for item in items:
        if item["id"] not in existing:
            depth_by[node_id]["products"].append(item)

# keep depth relationships aligned with node relations for edited nodes
for node_id in ["na-mrna-circrna", "na-gene-editing", "na-aptamer-ncrna"]:
    if node_id not in depth_by:
        continue
    rels = depth_by[node_id].setdefault("relationships", [])
    have = {r["id"] for r in rels}
    for rid in by[node_id]["relations"]:
        if rid in have or rid not in by:
            continue
        rels.append({
            "id": rid,
            "relation": "主题关联",
            "role": "晚期2026年补充关联",
            "summary": by[rid]["summary"],
        })

NODES.write_text(json.dumps(nodes, ensure_ascii=False, indent=2) + "\n")
DEPTH.write_text(json.dumps(depth, ensure_ascii=False, indent=2) + "\n")


def patch_tsv(path, updates):
    lines = path.read_text().splitlines()
    out = []
    for line in lines:
        key = line.split("|", 1)[0]
        if key in updates:
            parts = line.split("|")
            for idx, value in updates[key].items():
                parts[idx] = value
            line = "|".join(parts)
        out.append(line)
    path.write_text("\n".join(out) + "\n")


patch_tsv(MODALITY_NOTES, {
    "na-mrna-circrna": {2: by["na-mrna-circrna"]["summary"]},
    "na-gene-editing": {2: by["na-gene-editing"]["summary"]},
})
patch_tsv(TECH_NOTES, {
    "tech-ai-structure-design": {2: by["tech-ai-structure-design"]["summary"]},
})
print("Updated nodes, depth and notes for late-2026 review.")
