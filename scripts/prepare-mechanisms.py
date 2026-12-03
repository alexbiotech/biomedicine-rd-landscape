import json
from pathlib import Path
P=Path(__file__).resolve().parents[1];base={n['id']:n for n in json.loads((P/'src/data/nodes.json').read_text())};diagrams=[]
def N(id,label,shape,x,y,mx,my,role,text):return dict(id=id,label=label,shape=shape,x=x,y=y,mx=mx,my=my,role=role,explanation=text)
def E(id,a,b,kind,label,text,curve=0,mcurve=0):return dict(id=id,source=a,target=b,kind=kind,label=label,explanation=text,curve=curve,mcurve=mcurve)
def D(id,title,scene,nodes,edges,focus=None,scope=None):
 n=base[id];diagrams.append(dict(id=id,title=title,scene=scene,nodes=nodes,edges=edges,scope=scope or n['evidenceNote'],focus=focus or nodes[0]['id'],sourceUrls=[r['url'] for r in n['references']],sourceTitle=n['references'][0]['title'],sourceYear=n['references'][0]['year'],caption='生物关系示意，不按比例。机制、关联与临床有效性分别判断。'))
D('bio-autoimmune-tolerance','自身免疫：细胞、抗体与组织损伤','immune',[
 N('self','自身成分','tissue',100,180,95,95,'被识别的对象','自身免疫研究关注免疫反应如何指向自身成分；自身抗体与器官损伤仍需分别评价。'),
 N('bcell','B细胞相关反应','cell',330,140,290,110,'适应性免疫','SLE例证观察B细胞、自身抗体和疾病活动。细胞数量变化不等于长期耐受已经建立。'),
 N('antibody','自身抗体','antibody',550,125,285,295,'可测量的免疫指标','研究中的抗双链DNA抗体是观察指标之一，需与炎症、器官状态及随访共同解释。'),
 N('tissue','器官炎症与损伤','organ',670,295,95,305,'组织结果','不能单凭一个细胞或抗体指标推断器官状态的长期变化。'),
 N('tolerance','免疫耐受状态','shield',310,315,190,470,'长期判断','疾病缓解、免疫组成变化和长期耐受是不同问题。')],[
 E('recognition','self','bcell','association','自身反应','表示自身成分与异常免疫识别之间的关系，具体背景因疾病而异。'),
 E('antibodies','bcell','antibody','promotes','抗体相关反应','B细胞相关反应与自身抗体形成有关；不同亚群不能视为同一种状态。'),
 E('injury','antibody','tissue','association','与疾病表现关联','早期单臂研究同时观察抗体与临床变化，不能独立量化此关系的因果贡献。'),
 E('restraint','tolerance','bcell','inhibits','限制自身反应','耐受在概念上限制针对自身成分的反应，不表示患者已获永久耐受。'),
 E('outcome','tissue','tolerance','association','需长期随访','短期炎症改善不能替代长期耐受证据。')],'bcell')
D('bio-bbb-neurovascular','血脑屏障：相邻细胞共同维持边界','barrier',[
 N('blood','血液侧分子','molecules',120,90,100,80,'血液侧','屏障限制血液与脑之间分子和离子的移动；可达性依赖具体分子与屏障状态。'),
 N('endothelium','脑血管内皮','barrier',390,180,205,235,'屏障细胞层','细胞连接和运输行为共同影响通透性。'),
 N('pericyte','周细胞','cell',240,320,85,420,'内皮旁的细胞','小鼠发育期研究显示周细胞参与屏障形成和功能，不能直接外推成人递送效果。'),
 N('brain','脑组织环境','neuron',650,285,305,420,'屏障另一侧','脑组织暴露、局部作用和神经功能属于不同层级。')],[
 E('boundary','endothelium','blood','inhibits','限制通行','屏障限制部分物质移动，而非所有分子均完全不能进入。',-25,-20),
 E('support','pericyte','endothelium','promotes','支持屏障功能','原始研究支持周细胞与内皮相互作用参与发育期屏障功能。'),
 E('exposure','blood','brain','association','通透性与暴露','这条虚线是组织暴露的问题，不表示已有临床递送方案。',-80,90),
 E('neural','endothelium','brain','association','神经环境','改变通透性不能自动推成神经功能获益。')],'endothelium')
D('bio-cancer-immunity-cycle','肿瘤免疫：识别与抑制同时存在','tumour',[
 N('tcell','CD8 T细胞','cell',150,190,95,175,'效应细胞','既存CD8细胞与研究中的治疗反应相关。免疫浸润不等于每个细胞都具有有效杀伤功能。'),
 N('pd1','PD-1 / PD-L1','receptor',395,170,285,180,'局部抑制界面','PD-1与PD-L1相互作用可限制T细胞反应，属于本例中的适应性免疫抵抗。'),
 N('tumour','肿瘤组织','tumour',645,190,280,385,'组织位置','肿瘤内部和边缘的细胞状态影响对免疫反应的解释。'),
 N('blockade','PD-1阻断','antibody',390,45,195,55,'研究干预例证','对抑制关系的干预不保证每位患者都有临床反应。'),
 N('response','组织与影像变化','organ',410,340,90,420,'独立测量的结果','细胞变化和影像变化相关，不表示某个标志物能替代全部临床结局。')],[
 E('brake','pd1','tcell','inhibits','限制T细胞反应','本例的抑制界面不能代表肿瘤微环境中所有抑制机制。'),
 E('kill','tcell','tumour','inhibits','抗肿瘤作用','有效效应细胞可参与抗肿瘤反应，仍受抗原与组织背景限制。',-65,50),
 E('release','blockade','pd1','inhibits','阻断抑制界面','干预抑制关系和临床获益是不同层次。'),
 E('association','tcell','response','association','研究中的关联','研究中肿瘤内CD8变化与影像病灶变化相关。',35,0),
 E('measure','tumour','response','association','组织读出','病灶结果需由相应研究人群和测量支持。')],'pd1')
D('bio-cardiovascular-lipid','脂质与血管：标志物和事件分层观察','vessel',[
 N('metabolism','脂蛋白代谢','liver',110,140,95,100,'代谢层','脂蛋白代谢影响血液中的脂质状态，具体干预的作用不能推广为所有降脂路线都相同。'),
 N('ldl','血液LDL状态','molecules',365,135,285,120,'血液标志物','LDL-C是FOURIER观察的标志物；变化幅度与临床事件属于不同终点。'),
 N('vessel','动脉粥样硬化背景','artery',620,190,285,355,'血管疾病背景','例证研究的人群已有动脉粥样硬化性心血管疾病，并接受背景治疗。'),
 N('pcsk9','PCSK9抑制','antibody',315,325,90,325,'特定机制例证','FOURIER研究特定PCSK9抑制产品。'),
 N('events','心血管临床事件','heart',650,345,195,485,'患者结局','心血管事件需由临床研究直接记录，不能只由一个标志物推定。')],[
 E('lipids','metabolism','ldl','association','代谢与血脂','概念关系用于区分代谢层和测量层，不是每条代谢支路的定量模型。'),
 E('lower','pcsk9','ldl','inhibits','特定产品降低LDL-C','随机试验中该产品降低LDL-C；不表示所有患者或所有脂质干预有相同结果。'),
 E('risk','ldl','vessel','association','血脂与疾病背景','血脂状态与动脉粥样硬化相关，仍需结合既有疾病与其他风险。'),
 E('outcome','vessel','events','association','独立观察临床事件','临床事件是独立结局，不能用血脂变化完全替代。'),
 E('trial','pcsk9','events','association','由随机试验评价','例证通过随机试验评价事件，而不是凭机制箭头宣称获益。',30,40)],'ldl')
D('bio-central-dogma-rna','基因表达：核内信息与蛋白产出','expression',[
 N('dna','基因信息','dna',110,190,100,100,'核内信息层','基因信息经转录及后续过程形成蛋白产出；不同层级不能用同一个测量替代。'),
 N('rna','RNA与加工状态','rna',340,180,290,115,'转录本层','RNA丰度和加工状态是中间层，未必等同最终蛋白功能。'),
 N('protein','蛋白产出','protein',610,160,290,345,'蛋白层','蛋白数量、位置与功能仍需单独观察。'),
 N('interference','RNA干扰','rna',330,340,90,325,'机制例证','1998年线虫研究建立RNA干扰的机制证据。'),
 N('function','细胞功能','cell',665,335,195,490,'功能层','干预信息层之后，还需要验证相关细胞功能是否改变。')],[
 E('transcribe','dna','rna','promotes','转录与加工','总览表示基因信息到转录本的过程；RNA加工会影响后续产出。'),
 E('translate','rna','protein','promotes','翻译相关产出','RNA参与蛋白产出，但两种分子的数量和功能不等价。'),
 E('silence','interference','rna','inhibits','干扰基因表达','表示原始线虫例证中的表达抑制机制，不代表人体产品已具组织可达性。'),
 E('readout','protein','function','association','需验证功能','蛋白变化之后需追踪功能，不能只看上游标志物。')],'rna')
D('bio-dna-damage-repair','DNA修复：并行支路与背景依赖','repair',[
 N('damage','DNA损伤','dna',90,200,100,85,'起始状态','损伤类型与遗传背景共同影响细胞所依赖的修复过程。'),
 N('brca','BRCA相关修复','dna',325,85,290,100,'修复支路','2005年例证关注BRCA缺陷背景中的修复依赖；不是所有细胞共享同一种敏感性。'),
 N('parp','PARP相关修复','protein',325,305,95,300,'另一修复支路','PARP相关修复与其他修复机制共同处理损伤，图示仅保留概念层关系。'),
 N('lesion','未修复的损伤','dna',565,205,290,310,'累积结果','修复受限可使损伤持续，具体变化须由相应细胞或组织证据支持。'),
 N('survival','细胞存活','cell',715,330,190,490,'细胞表型','原研究观察染色体不稳定、细胞周期与存活相关变化，临床效应是另一证据层。')],[
 E('branch1','damage','brca','association','背景影响依赖','损伤与修复背景决定应如何解释这一支路。'),
 E('branch2','damage','parp','association','并行修复过程','不同修复过程可相互配合或补偿，并非简单相加。'),
 E('repair1','brca','lesion','inhibits','限制损伤持续','修复功能受损时，另一支路的变化可能产生不同影响。'),
 E('repair2','parp','lesion','inhibits','限制损伤持续','2005年例证支持在BRCA缺陷背景中研究PARP抑制后的敏感性。'),
 E('viability','lesion','survival','inhibits','影响细胞存活','细胞层损伤和存活关系不能直接当作临床治疗窗口。')],'brca')
D('bio-epigenetic-chromatin','染色质：状态变化与功能验证分开','chromatin',[
 N('chromatin','染色质状态','chromatin',125,110,100,95,'信息可用性背景','染色质调控与细胞身份、表达程序相关；示意图不显示诱导方案或条件。'),
 N('expression','基因表达程序','rna',365,130,295,115,'表达层','细胞状态变化应同时检查表达特征与功能，不能由单一标志物定义。'),
 N('state1','已分化细胞状态','cell',175,320,95,330,'起始状态例子','2006年研究中的起始材料为小鼠细胞，不等同人体治疗产品。'),
 N('state2','改变后的细胞状态','cell',570,315,295,335,'研究中的状态变化','原研究展示细胞状态可以改变，但并未建立安全人体细胞产品。'),
 N('function','组织功能与稳定性','organ',675,105,190,495,'需要另证的结果','身份标志、稳定性、组织功能与安全性需要独立证据。')],[
 E('program','chromatin','expression','association','状态与表达','总览中的状态和表达关系不是每条调控路径的完整因果图。'),
 E('identity','expression','state2','association','与细胞身份相连','表达程序可用于解释细胞状态，但不能替代功能评价。'),
 E('transition','state1','state2','association','原始研究的状态变化','仅表示小鼠研究观察到状态变化，不包含重编程步骤。'),
 E('uncertainty','state2','function','association','仍需功能验证','状态改变不自动等同于安全、稳定的组织功能。',35,35)],'chromatin')
D('bio-fibrosis-senescence','组织修复：基质、衰老细胞与功能','matrix',[
 N('injury','组织损伤','tissue',100,110,95,85,'组织背景','损伤、修复阶段与器官背景影响对细胞状态的解释。'),
 N('repair','修复与基质变化','matrix',350,110,290,110,'组织结构','基质改变和组织功能不是同一指标；纤维化需要按器官与阶段讨论。'),
 N('senescent','衰老细胞状态','cell',260,315,95,320,'细胞状态','细胞衰老包含增殖停止等特征，不能简单等同于所有组织的年龄。'),
 N('division','细胞增殖','cells',520,315,290,325,'细胞行为','增殖停止是衰老状态的重要特征，但单一读出不能独立确定全部细胞状态。'),
 N('function','组织功能','organ',680,160,195,490,'功能结局','2011年特定小鼠模型提供衰老细胞与组织功能的证据，不证明人体抗衰治疗已经成立。')],[
 E('repairing','injury','repair','association','损伤与修复','这里是组织过程总览，不把每种损伤都视为必然发生纤维化。'),
 E('state','injury','senescent','association','细胞状态关联','损伤或功能异常与衰老状态可有关联，具体组织背景需另查。'),
 E('arrest','senescent','division','inhibits','增殖停止','表示细胞衰老概念中的增殖限制，不是治疗效果。'),
 E('matrixout','repair','function','association','结构与功能','结构变化要与实际组织功能分别观察。'),
 E('senout','senescent','function','association','模型中的功能关系','原研究的功能结论限于其小鼠背景；不是人体纤维化或抗衰治疗证明。',25,30)],'senescent')
D('bio-host-microbiome','菌群与宿主：跨组织关联需要因果证据','gut',[
 N('community','肠道菌群','microbes',120,100,100,95,'群落层','群落组成与宿主环境共同变化，相关性不等于治疗因果。'),
 N('mucosa','肠黏膜环境','barrier',330,225,285,180,'组织界面','早期研究同时观察肠黏膜的免疫与表达变化，不代表已明确每种微生物的作用。'),
 N('immune','免疫细胞浸润','cells',540,310,95,340,'宿主反应','浸润数量、细胞状态和临床反应属于不同层级。'),
 N('tumour','肿瘤微环境','tumour',680,120,290,370,'远端组织','研究观察肿瘤微环境变化；图中跨组织虚线不预设单一介导通路。'),
 N('response','临床反应信号','organ',330,350,190,500,'初步人体结果','10名黑色素瘤患者的一期研究只提供早期信号，不能推广到所有癌种。')],[
 E('local','community','mucosa','association','宿主与群落','示意相互关联的局部环境，不代表每类菌群都有相同效应。'),
 E('infiltrate','mucosa','immune','association','研究中的组织变化','原研究报告免疫浸润和表达变化，未由此确证所有因果环节。'),
 E('remote','immune','tumour','association','跨组织关联','虚线强调从肠道到肿瘤的关联仍需独立机制与临床证据。'),
 E('clinical','tumour','response','association','需直接观察结局','不能以群落或组织标志物替代患者结局。',30,30)],'community')
D('bio-innate-sensing','先天感知：胞质信号到干扰素反应','innate',[
 N('dna','胞质DNA信号','dna',90,185,95,100,'细胞内异常位置的信号','DNA处于胞质可成为免疫感知信号；并不意味着所有背景下都应增强该通路。'),
 N('cgas','cGAS','protein',275,105,285,100,'感知角色','原始研究支持cGAS识别胞质DNA并参与下游信号。'),
 N('cgamp','cGAMP','molecules',465,105,285,295,'信号传递分子','cGAMP在此关系中连接cGAS和STING。'),
 N('sting','STING','receptor',610,245,95,310,'信号接续角色','STING参与将细胞内感知信号传向干扰素相关反应。'),
 N('interferon','I型干扰素相关反应','rna',350,345,195,490,'下游免疫反应','干扰素反应与保护或疾病的关系取决于情境，不能仅凭通路图决定干预方向。')],[
 E('sense','dna','cgas','promotes','感知信号','原始基础研究支持此感知关系，不包含任何病原体改造情境。'),
 E('messenger','cgas','cgamp','promotes','信号生成','表示自然信号关系。'),
 E('activate','cgamp','sting','promotes','接续信号','原始研究将cGAMP与STING激活联系起来。'),
 E('response','sting','interferon','promotes','干扰素通路','基础机制不等同具体疾病中的临床获益。')],'cgas')
D('bio-metabolic-incretin','代谢调节：生理信号与体重结局分层','metabolic',[
 N('signal','肠促胰岛素相关信号','gut',110,295,95,315,'生理信号','现有节点把受体信号、食欲与代谢调节作为相连但不同的层级。'),
 N('receptor','受体相关反应','receptor',355,230,285,310,'信号响应','具体产品、组织与人群决定如何解释受体相关作用。'),
 N('appetite','食欲相关行为','brain',370,65,195,85,'行为与生理层','食欲相关变化和实际体重或长期健康结局需要分别观察。'),
 N('metabolism','代谢指标','molecules',655,110,300,475,'可测指标','不同代谢指标不能互相替代，也不能自动代表长期患者获益。'),
 N('weight','体重与健康结局','scale',650,315,95,485,'结果层','STEP 1直接评价特定人群与产品的体重等结局，不验证所有代谢干预。')],[
 E('response','signal','receptor','association','生理联系','总览关系并非STEP 1逐一验证的中介机制。'),
 E('appetite','receptor','appetite','association','与食欲调节相连','图中不把一个受体读出当作全部食欲行为的解释。'),
 E('metabolism','receptor','metabolism','association','代谢相关变化','受体相关变化与临床测量是不同层级。'),
 E('weight','appetite','weight','association','体重需直接测量','体重变化还需结合研究条件，不能只由食欲或机制推定。',-45,60),
 E('health','metabolism','weight','association','结局另行验证','标志物、体重与长期健康结果需要不同证据。')],'receptor',base['bio-metabolic-incretin']['evidenceNote']+' 图中生理联系是总览，不能视为该试验逐条证实的中介机制。')
D('bio-neurodegeneration-proteopathy','神经退行：蛋白病理与功能结局分轨观察','neural',[
 N('protein','异常蛋白 / Aβ例证','protein',135,110,95,105,'病理分子层','原始例证研究Aβ相关病理。不能把该结果推广到所有异常蛋白或神经退行疾病。'),
 N('marker','病理标志物','molecules',385,90,290,110,'检测层','病理标志物的下降与恢复神经功能不是同一终点。'),
 N('neuron','神经网络状态','neuron',180,315,95,330,'细胞与网络层','已经丧失的神经功能不能由某个病理标志物下降自动推定恢复。'),
 N('inflammation','炎症相关背景','cell',520,300,290,325,'组织情境','异常蛋白、损伤与炎症可相互影响；具体方向和阶段需要单独研究。'),
 N('function','认知与生活功能','brain',690,175,195,490,'患者相关结果','Clarity AD观察到较少恶化，不是恢复正常认知；安全性和长期结果另需判断。')],[
 E('measure','protein','marker','association','病理测量','检测值用于观察病理层，不能替代全部神经功能。'),
 E('network','protein','neuron','association','病理与网络','示意相关研究问题，不把一条蛋白变化解释为全部病程。'),
 E('context','inflammation','neuron','association','组织情境','炎症和神经状态的联系需限定疾病与阶段。'),
 E('clinical','neuron','function','association','独立功能测量','神经与生活功能必须独立观察。',35,35),
 E('separate','marker','function','association','指标不能替代结局','随机试验分别记录病理与认知结果；图中不画成恢复功能的必然箭头。')],'neuron')
D('bio-proteostasis-ups','蛋白清除：识别、标记与降解分工','proteasome',[
 N('target','目标蛋白','protein',95,205,95,110,'被观察的蛋白','蛋白的疾病角色、丰度和功能需要一起解释；减少某种蛋白不自动等于治疗获益。'),
 N('ligase','泛素连接相关系统','protein',325,80,285,100,'标记角色','原始概念研究利用细胞已有的泛素相关清除系统。'),
 N('recruit','研究性连接作用','molecules',325,295,95,320,'概念例证','2001年研究展示把目标与清除系统联系起来的概念，不意味着所有靶点均可安全成药。'),
 N('tagged','带清除标记的蛋白','tagged',540,200,290,320,'中间状态','标记、降解和功能变化是不同层级，需要分别验证。'),
 N('clearance','蛋白清除装置','proteasome',715,325,195,490,'降解角色','细胞清除过程参与调节蛋白水平，但临床安全性与有效性需具体产品证据。')],[
 E('recognize','target','tagged','association','被识别的目标','同一目标在不同细胞背景中的意义可能不同。'),
 E('tag','ligase','tagged','promotes','参与清除标记','表示泛素相关系统在本概念中的标记角色。'),
 E('bring','recruit','ligase','association','联系已有系统',''),
 E('position','recruit','target','association','目标与系统联系','原始研究的概念例证不能代表任意蛋白均能成功转化为药物。',20,20),
 E('remove','clearance','tagged','inhibits','降低蛋白水平','清除影响蛋白丰度；是否产生希望的细胞表型仍需验证。')],'tagged')
D('bio-receptor-signaling','信号网络：膜上与胞内作用分别理解','signaling',[
 N('external','外界信号','molecules',100,70,95,75,'细胞外层','受体把环境信息与细胞反应联系起来；不是所有异常信号都起于细胞膜。'),
 N('receptor','膜受体','receptor',285,155,285,155,'膜上角色','此处是受体信号总览。BCR::ABL例证属于胞内激酶，不能把它误画成膜受体。'),
 N('kinase','胞内激酶 / BCR::ABL','protein',330,325,95,350,'胞内例证','1996年研究在BCR::ABL相关细胞中观察选择性抑制，随后产品临床证据是另一层。'),
 N('network','胞内信号网络','molecules',555,220,290,350,'汇合与分支','网络中不同分支可能改变结果；具体旁路需要在相应疾病背景验证。'),
 N('response','细胞生长与反应','cell',710,340,195,505,'细胞表型','细胞生长抑制不是对所有患者临床获益的保证。')],[
 E('sense','external','receptor','association','环境与受体','总览性的信号联系，非原始BCR::ABL研究逐条验证的受体路线。'),
 E('relay','receptor','network','association','信号接续','膜受体与胞内网络是不同作用层。'),
 E('driver','kinase','network','promotes','胞内信号作用','此例说明异常驱动可位于胞内。'),
 E('phenotype','network','response','association','表型需测量','改变一个节点之后，需要直接观察细胞表型。'),
 E('context','kinase','response','association','原始细胞研究','选择性抑制与生长变化来自特定细胞背景，不等同广泛临床效果。',25,25)],'kinase',base['bio-receptor-signaling']['evidenceNote']+' 膜受体部分为总览；BCR::ABL是胞内例证。')
assert len(diagrams)==14
for d in diagrams:
 ids={n['id'] for n in d['nodes']};assert len(ids)==len(d['nodes']);assert all(e['source'] in ids and e['target'] in ids for e in d['edges']);assert d['sourceUrls']
(P/'src/data/mechanism-diagrams.json').write_text(json.dumps(diagrams,ensure_ascii=False,indent=2))
print('Prepared',len(diagrams),'distinct non-operational mechanism diagrams.')
