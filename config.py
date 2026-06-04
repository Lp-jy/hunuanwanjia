# -*- coding: utf-8 -*-
"""
问卷元数据配置 — 变量标签、选项值标签、类型、维度定义
所有变量的"单一真相来源"，供 data_model / analysis_engine / 前端共用
"""

# ============================================================
# 问卷基本信息
# ============================================================
SURVEY_TITLE = "社区老年人健康护理服务需求调查问卷"
SURVEY_SHORT = "护暖万家"

# ============================================================
# 模块定义
# ============================================================
MODULES = {
    "A": "一般资料",
    "B": "日常生活自理能力 (Barthel)",
    "C": "护理服务需求评估",
    "D": "服务模式偏好",
    "E": "护理服务利用障碍",
    "F": "现有服务满意度",
}

# ============================================================
# 变量元数据
# 每个变量: {label, type, options, module, [dimension, dim_label]}
# type: radio | checkbox | likert5 | likert4 | number | text | computed
# ============================================================

VARIABLES = {
    # ---- 模块A：一般资料 ----
    "A1": {
        "label": "年龄（周岁）",
        "type": "number",
        "module": "A",
        "range": (60, 120),
    },
    "A2": {
        "label": "性别",
        "type": "radio",
        "module": "A",
        "options": {1: "男", 2: "女"},
    },
    "A3": {
        "label": "民族",
        "type": "radio",
        "module": "A",
        "options": {1: "汉族", 2: "壮族", 3: "其他"},
    },
    "A4": {
        "label": "婚姻状况",
        "type": "radio",
        "module": "A",
        "options": {1: "已婚且配偶健在", 2: "丧偶", 3: "离异/未婚"},
    },
    "A5": {
        "label": "居住方式",
        "type": "radio",
        "module": "A",
        "options": {
            1: "与配偶同住",
            2: "与子女同住",
            3: "独居",
            4: "仅与配偶同住（空巢）",
            5: "入住养老机构",
        },
    },
    "A6": {
        "label": "文化程度",
        "type": "radio",
        "module": "A",
        "options": {
            1: "小学及以下",
            2: "初中",
            3: "高中/中专",
            4: "大专及以上",
        },
    },
    "A7": {
        "label": "退休前职业",
        "type": "radio",
        "module": "A",
        "options": {
            1: "机关/事业单位",
            2: "企业职工",
            3: "农民",
            4: "个体经营",
            5: "无固定职业",
            6: "其他",
        },
    },
    "A8": {
        "label": "月均收入",
        "type": "radio",
        "module": "A",
        "options": {
            1: "<1000元",
            2: "1000-2999元",
            3: "3000-4999元",
            4: "≥5000元",
        },
    },
    "A9": {
        "label": "主要经济来源（多选）",
        "type": "checkbox",
        "module": "A",
        "options": {
            1: "养老金/退休金",
            2: "子女赡养",
            3: "个人储蓄/投资",
            4: "政府补贴/低保",
            5: "仍在工作",
            6: "其他",
        },
    },
    "A10": {
        "label": "医保类型",
        "type": "radio",
        "module": "A",
        "options": {
            1: "城镇职工基本医疗保险",
            2: "城乡居民基本医疗保险",
            3: "商业医疗保险",
            4: "无医保",
            5: "其他",
        },
    },
    "A11": {
        "label": "子女数量",
        "type": "radio",
        "module": "A",
        "options": {1: "无子女", 2: "1个", 3: "2个", 4: "3个及以上"},
    },
    "A12": {
        "label": "子女探望频率",
        "type": "radio",
        "module": "A",
        "options": {
            1: "每天",
            2: "每周1-2次",
            3: "每月1-3次",
            4: "每季度1-2次",
            5: "半年及以上一次",
            6: "几乎不来",
        },
    },
    "A13": {
        "label": "距社区中心距离",
        "type": "radio",
        "module": "A",
        "options": {
            1: "步行<10分钟(<500m)",
            2: "步行10-20分钟(500m-1km)",
            3: "步行20-30分钟(1-2km)",
            4: "步行>30分钟(>2km)",
        },
    },
    "A14": {
        "label": "护理服务知晓度",
        "type": "radio",
        "module": "A",
        "options": {
            1: "知道且使用过",
            2: "知道但未使用过",
            3: "不知道",
        },
    },
    "A15": {
        "label": "主要照料者",
        "type": "radio",
        "module": "A",
        "options": {
            1: "自己照顾自己",
            2: "配偶",
            3: "子女/孙子女",
            4: "保姆/护工",
            5: "社区工作人员",
            6: "其他",
        },
    },
    "A16": {
        "label": "慢性病（多选）",
        "type": "checkbox",
        "module": "A",
        "options": {
            1: "高血压",
            2: "糖尿病",
            3: "冠心病",
            4: "脑卒中（中风）",
            5: "慢性阻塞性肺病",
            6: "关节炎/风湿",
            7: "骨质疏松",
            8: "白内障/青光眼",
            9: "肿瘤",
            10: "其他",
            11: "无慢性病",
        },
    },
    "A17": {
        "label": "慢性病数量",
        "type": "computed",
        "module": "A",
    },
    "A18": {
        "label": "自评健康",
        "type": "radio",
        "module": "A",
        "options": {
            1: "非常好",
            2: "较好",
            3: "一般",
            4: "较差",
            5: "很差",
        },
    },
    # ---- 模块B：Barthel ADL ----
    "B1": {
        "label": "进食",
        "type": "barthel",
        "module": "B",
        "options": {10: "独立", 5: "需部分帮助", 0: "需极大帮助/依赖"},
    },
    "B2": {
        "label": "洗澡",
        "type": "barthel",
        "module": "B",
        "options": {5: "独立", 0: "依赖"},
    },
    "B3": {
        "label": "修饰（洗脸、刷牙、梳头等）",
        "type": "barthel",
        "module": "B",
        "options": {5: "独立", 0: "依赖"},
    },
    "B4": {
        "label": "穿衣（含系鞋带、扣扣子）",
        "type": "barthel",
        "module": "B",
        "options": {10: "独立", 5: "需部分帮助", 0: "依赖"},
    },
    "B5": {
        "label": "大便控制",
        "type": "barthel",
        "module": "B",
        "options": {10: "正常", 5: "偶尔失禁", 0: "频繁失禁"},
    },
    "B6": {
        "label": "小便控制",
        "type": "barthel",
        "module": "B",
        "options": {10: "正常", 5: "偶尔失禁", 0: "频繁失禁"},
    },
    "B7": {
        "label": "如厕（擦净、整理衣裤、冲水）",
        "type": "barthel",
        "module": "B",
        "options": {10: "独立", 5: "需部分帮助", 0: "依赖"},
    },
    "B8": {
        "label": "床椅转移",
        "type": "barthel",
        "module": "B",
        "options": {15: "独立", 10: "需小帮助", 5: "需大帮助", 0: "完全依赖"},
    },
    "B9": {
        "label": "平地行走（45米）",
        "type": "barthel",
        "module": "B",
        "options": {15: "独立", 10: "需小帮助", 5: "需轮椅", 0: "不能"},
    },
    "B10": {
        "label": "上下楼梯",
        "type": "barthel",
        "module": "B",
        "options": {10: "独立", 5: "需帮助", 0: "不能"},
    },
    # ---- 模块C：护理需求（Likert 5点）----
    "C1": {
        "label": "血压测量、血糖检测等常规生命体征监测",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C2": {
        "label": "小伤口消毒换药、简单包扎",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C3": {
        "label": "尿管、胃管、造瘘口等管道的清洁与固定",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C4": {
        "label": "翻身叩背、压疮（褥疮）预防与护理",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C5": {
        "label": "口腔清洁护理（特别是戴假牙者）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C6": {
        "label": "皮肤清洁护理（洗澡辅助、皮肤干燥护理等）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C7": {
        "label": "辅助翻身、体位变化（防止长期卧床不适）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C8": {
        "label": "大小便护理（失禁护理、导尿管管理等）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim1",
        "dim_label": "基础护理需求",
    },
    "C9": {
        "label": "慢性病（高血压/糖尿病等）定期随访与监测",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C10": {
        "label": "用药指导与服药提醒（避免漏服、错服）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C11": {
        "label": "建立个人健康档案并定期更新",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C12": {
        "label": "通过手机/电话/视频向医生或护理专家咨询",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C13": {
        "label": "个性化饮食方案指导（如糖尿病饮食、低盐饮食）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C14": {
        "label": "康复训练指导（关节活动、肌力锻炼、步行训练）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C15": {
        "label": "心理疏导、情绪支持与陪伴交流",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C16": {
        "label": "中医养生指导（穴位按摩、中药泡脚、药膳食疗）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim2",
        "dim_label": "健康管理需求",
    },
    "C17": {
        "label": "慢性病（高血压/糖尿病/冠心病）日常自我管理知识",
        "type": "likert5",
        "module": "C",
        "dimension": "dim3",
        "dim_label": "健康科普需求",
    },
    "C18": {
        "label": "中风、心梗等常见老年急症的早期识别与急救",
        "type": "likert5",
        "module": "C",
        "dimension": "dim3",
        "dim_label": "健康科普需求",
    },
    "C19": {
        "label": "居家防跌倒知识与家庭安全改造指导",
        "type": "likert5",
        "module": "C",
        "dimension": "dim3",
        "dim_label": "健康科普需求",
    },
    "C20": {
        "label": "安全用药知识（避免重复用药、药物副作用识别）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim3",
        "dim_label": "健康科普需求",
    },
    "C21": {
        "label": "季节性健康防护知识（防暑、防寒、流感预防等）",
        "type": "likert5",
        "module": "C",
        "dimension": "dim3",
        "dim_label": "健康科普需求",
    },
    "C22": {
        "label": "智能手机、健康手环等智能设备的使用教学",
        "type": "likert5",
        "module": "C",
        "dimension": "dim3",
        "dim_label": "健康科普需求",
    },
    # ---- 模块D：服务偏好 ----
    "D1": {
        "label": "是否愿意接受护理专业大学生提供社区护理服务",
        "type": "radio",
        "module": "D",
        "options": {
            1: "非常愿意",
            2: "比较愿意",
            3: "一般",
            4: "不太愿意",
            5: "完全不愿意",
        },
    },
    "D2": {
        "label": "不愿意接受学生服务的原因（多选）",
        "type": "checkbox",
        "module": "D",
        "options": {
            1: "担心学生专业能力不足",
            2: "担心服务持续性差",
            3: "担心收费太高",
            4: "担心服务安全",
            5: "对不熟悉的人不信任",
            6: "家里人不放心",
            7: "觉得没必要",
            8: "其他",
        },
    },
    "D3": {
        "label": "更偏好的服务形式",
        "type": "radio",
        "module": "D",
        "options": {
            1: "社区定点服务",
            2: "上门服务",
            3: "两者结合",
        },
    },
    "D4": {
        "label": "社区定点服务好处（多选，限3项）",
        "type": "checkbox",
        "module": "D",
        "options": {
            1: "离家近、方便",
            2: "环境熟悉有安全感",
            3: "可以和同龄人交流",
            4: "费用比上门低",
            5: "有社区工作人员在场更放心",
            6: "服务时间固定可预期",
            7: "其他",
        },
    },
    "D5": {
        "label": "上门服务好处（多选，限3项）",
        "type": "checkbox",
        "module": "D",
        "options": {
            1: "不用出门省体力",
            2: "在家更自在舒服",
            3: "隐私性更好",
            4: "时间更灵活",
            5: "护理人员可看到居家环境给出针对性建议",
            6: "其他",
        },
    },
    "D6": {
        "label": "希望护理服务频率",
        "type": "radio",
        "module": "D",
        "options": {
            1: "每周≥3次",
            2: "每周2次",
            3: "每周1次",
            4: "每两周1次",
            5: "每月1次",
            6: "有需要随时联系",
        },
    },
    "D7": {
        "label": "每月最多愿支付护理费用",
        "type": "radio",
        "module": "D",
        "options": {
            1: "<50元",
            2: "50-99元",
            3: "100-199元",
            4: "200-349元",
            5: "350-500元",
            6: ">500元",
        },
    },
    "D8_1": {
        "label": "小程序功能有用度：在线预约护理服务",
        "type": "likert4",
        "module": "D",
        "dimension": "d8",
        "dim_label": "小程序功能评价",
    },
    "D8_2": {
        "label": "小程序功能有用度：查看健康档案和监测数据",
        "type": "likert4",
        "module": "D",
        "dimension": "d8",
        "dim_label": "小程序功能评价",
    },
    "D8_3": {
        "label": "小程序功能有用度：在线咨询健康问题",
        "type": "likert4",
        "module": "D",
        "dimension": "d8",
        "dim_label": "小程序功能评价",
    },
    "D8_4": {
        "label": "小程序功能有用度：自动推送健康知识",
        "type": "likert4",
        "module": "D",
        "dimension": "d8",
        "dim_label": "小程序功能评价",
    },
    "D8_5": {
        "label": "小程序功能有用度：家人远程查看健康数据",
        "type": "likert4",
        "module": "D",
        "dimension": "d8",
        "dim_label": "小程序功能评价",
    },
    "D9": {
        "label": "使用手机小程序最大困难",
        "type": "radio",
        "module": "D",
        "options": {
            1: "自己不会用智能手机",
            2: "会基本操作但怕点错",
            3: "可由家属代操作，没问题",
            4: "完全没困难",
            5: "其他",
        },
    },
    "D10": {
        "label": "社区+学校模式 vs 纯商业家政的信任比较",
        "type": "radio",
        "module": "D",
        "options": {
            1: "更信任得多",
            2: "更信任一些",
            3: "差不多",
            4: "更不信任",
        },
    },
    # ---- 模块E：障碍因素（Likert 5点）----
    "E1": {
        "label": "经济障碍：护理服务费用太高，负担不起",
        "type": "likert5",
        "module": "E",
    },
    "E2": {
        "label": "信息障碍：不知道哪里有服务，不知怎么申请",
        "type": "likert5",
        "module": "E",
    },
    "E3": {
        "label": "地理障碍：服务点太远，交通不便",
        "type": "likert5",
        "module": "E",
    },
    "E4": {
        "label": "信任障碍：对非医院/非医生的护理人员不够信任",
        "type": "likert5",
        "module": "E",
    },
    "E5": {
        "label": "替代障碍：已有家属/保姆照顾，不需要额外服务",
        "type": "likert5",
        "module": "E",
    },
    "E6": {
        "label": "认知障碍：年纪大了顺其自然，不需要那么多护理",
        "type": "likert5",
        "module": "E",
    },
    "E7": {
        "label": "质量顾虑：担心社区护理服务的质量不过关",
        "type": "likert5",
        "module": "E",
    },
    "E8": {
        "label": "家庭顾虑：家里人不放心让外人来护理",
        "type": "likert5",
        "module": "E",
    },
    # ---- 模块F：满意度 ----
    "F1": {
        "label": "对社区卫生服务中心老年护理服务总体满意度",
        "type": "radio",
        "module": "F",
        "options": {
            1: "非常满意",
            2: "比较满意",
            3: "一般",
            4: "不太满意",
            5: "非常不满意",
            6: "从未用过，不了解",
        },
    },
    "F2_1": {
        "label": "满意度评价：护理人员专业水平",
        "type": "likert5",
        "module": "F",
        "dimension": "f2",
        "dim_label": "服务满意度评价",
    },
    "F2_2": {
        "label": "满意度评价：服务态度亲和耐心",
        "type": "likert5",
        "module": "F",
        "dimension": "f2",
        "dim_label": "服务满意度评价",
    },
    "F2_3": {
        "label": "满意度评价：服务频次是否足够",
        "type": "likert5",
        "module": "F",
        "dimension": "f2",
        "dim_label": "服务满意度评价",
    },
    "F2_4": {
        "label": "满意度评价：服务内容满足需求",
        "type": "likert5",
        "module": "F",
        "dimension": "f2",
        "dim_label": "服务满意度评价",
    },
    "F2_5": {
        "label": "满意度评价：服务响应速度",
        "type": "likert5",
        "module": "F",
        "dimension": "f2",
        "dim_label": "服务满意度评价",
    },
    "F2_6": {
        "label": "满意度评价：服务费用合理",
        "type": "likert5",
        "module": "F",
        "dimension": "f2",
        "dim_label": "服务满意度评价",
    },
    "F3": {
        "label": "家政护理最大问题（多选）",
        "type": "checkbox",
        "module": "F",
        "options": {
            1: "护理操作不专业",
            2: "缺乏医疗知识",
            3: "费用太高",
            4: "人员流动性大不稳定",
            5: "服务态度不好",
            6: "出了问题没保障",
            7: "没遇到过问题",
            8: "未使用过家政护理",
        },
    },
    "F4": {
        "label": "社区最需要增加或改善的三个老年护理服务",
        "type": "text",
        "module": "F",
    },
    "F5": {
        "label": "关于社区老年护理服务的其他建议",
        "type": "text",
        "module": "F",
    },
}

# ---- 计算变量 ----
COMPUTED_VARIABLES = {
    "B_Total": {
        "label": "ADL总分",
        "type": "computed",
        "module": "B",
        "formula": "sum(B1..B10)",
        "range": (0, 100),
    },
    "ADL_Grade": {
        "label": "ADL等级",
        "type": "computed",
        "module": "B",
        "options": {
            1: "完全自理 (100分)",
            2: "轻度依赖 (61-99分)",
            3: "中度依赖 (41-60分)",
            4: "重度依赖 (≤40分)",
        },
    },
    "Dim1_Score": {
        "label": "基础护理需求维度均分",
        "type": "computed",
        "module": "C",
        "dim_label": "基础护理需求",
    },
    "Dim2_Score": {
        "label": "健康管理需求维度均分",
        "type": "computed",
        "module": "C",
        "dim_label": "健康管理需求",
    },
    "Dim3_Score": {
        "label": "健康科普需求维度均分",
        "type": "computed",
        "module": "C",
        "dim_label": "健康科普需求",
    },
    "Total_Score": {
        "label": "护理需求总均分",
        "type": "computed",
        "module": "C",
    },
    "Age_Group": {
        "label": "年龄分组",
        "type": "computed",
        "module": "A",
        "options": {
            1: "60-69岁",
            2: "70-79岁",
            3: "80-89岁",
            4: "90岁及以上",
        },
    },
    "Need_High": {
        "label": "护理需求水平",
        "type": "computed",
        "module": "C",
        "options": {0: "低需求组", 1: "高需求组"},
    },
    "EmptyNest": {
        "label": "是否空巢/独居",
        "type": "computed",
        "module": "A",
        "options": {0: "非空巢", 1: "空巢/独居"},
    },
    "MultiChronic": {
        "label": "是否多种慢性病",
        "type": "computed",
        "module": "A",
        "options": {0: "0-1种", 1: "2种及以上"},
    },
    "ChronicGroup": {
        "label": "慢性病数量分组",
        "type": "computed",
        "module": "A",
        "options": {
            0: "0种",
            1: "1种",
            2: "2种",
            3: "3种及以上",
        },
    },
}

# ---- Likert 通用选项 ----
LIKERT5_OPTIONS = {
    1: "完全不需要",
    2: "不太需要",
    3: "一般",
    4: "比较需要",
    5: "非常需要",
}
LIKERT5_IMPACT = {
    1: "完全不影响",
    2: "影响较小",
    3: "中等影响",
    4: "影响较大",
    5: "影响极大",
}
LIKERT5_SATISFACTION = {
    1: "非常满意",
    2: "比较满意",
    3: "一般",
    4: "不太满意",
    5: "非常不满意",
}
LIKERT4_USEFUL = {
    1: "非常有用",
    2: "比较有用",
    3: "一般",
    4: "没什么用",
}

# ---- 维度和Likert选项映射 ----
DIMENSION_ITEMS = {
    "dim1": {
        "label": "基础护理需求",
        "items": [f"C{i}" for i in range(1, 9)],
        "min_valid": 4,
    },
    "dim2": {
        "label": "健康管理需求",
        "items": [f"C{i}" for i in range(9, 17)],
        "min_valid": 4,
    },
    "dim3": {
        "label": "健康科普需求",
        "items": [f"C{i}" for i in range(17, 23)],
        "min_valid": 3,
    },
}

# ---- 获取变量选项的辅助函数 ----
def get_variable_options(var_name):
    """获取变量的选项字典，处理 Likert 等无自定义选项的类型"""
    if var_name in COMPUTED_VARIABLES:
        return COMPUTED_VARIABLES[var_name].get("options", {})
    if var_name not in VARIABLES:
        return {}
    var = VARIABLES[var_name]
    if "options" in var:
        return var["options"]
    # 按类型返回通用选项
    vt = var.get("type", "")
    if vt == "likert5":
        module = var.get("module", "")
        if module == "E":
            return LIKERT5_IMPACT
        elif module == "F":
            return LIKERT5_SATISFACTION
        return LIKERT5_OPTIONS
    elif vt == "likert4":
        return LIKERT4_USEFUL
    return {}


def get_all_likert_variables():
    """获取所有 Likert 类型变量"""
    return [k for k, v in VARIABLES.items() if v.get("type") in ("likert5", "likert4")]


def get_all_categorical_variables():
    """获取所有可用于交叉分析的分类变量"""
    categorical = []
    for k, v in VARIABLES.items():
        if v.get("type") in ("radio",):
            categorical.append(k)
    for k, v in COMPUTED_VARIABLES.items():
        if "options" in v:
            categorical.append(k)
    return categorical


def get_module_variables(module):
    """获取指定模块的所有变量名"""
    return [k for k, v in VARIABLES.items() if v.get("module") == module]
