from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE, MSO_VERTICAL_ANCHOR, PP_ALIGN
from pptx.util import Pt

ROOT = Path(r"D:\SFLine")
TEMPLATE = ROOT / "docs" / "thesis-defense-template-v2.pptx"
OUT_ASCII = ROOT / "docs" / "thesis-defense-generated-final.pptx"

ORDER = [1, 2, 3, 4, 5, 6, 8, 9, 19, 10, 11, 12, 16, 17, 18, 21, 22, 23, 25]

TEXT_MAP = {
    1: {
        "6": "Defense Presentation",
        "7": "基于 Hadoop 与 Spark 的\n游食联动推荐系统设计与实现",
        "8": "学院：XXX学院    专业：XXX专业    指导教师：XXX",
        "9.1": "答辩人：陈仕杰",
        "9.2": "日期：2026年04月",
    },
    2: {
        "3.1": "目 录",
        "3.2": "CONTENTS",
        "4.1.2": "01",
        "4.2": "研究背景与需求分析",
        "5.1.2": "02",
        "5.2": "系统设计与数据链路",
        "6.1.2": "03",
        "6.2": "核心功能与实现效果",
        "7.1.2": "04",
        "7.2": "测试结果与总结展望",
        "8": "",
    },
    3: {
        "4": "01",
        "5": "研究背景与需求分析",
        "6": "Research Background and Requirements",
    },
    4: {
        "1.2": "研究背景与需求分析",
        "3.1": "研究背景",
        "3.2": "在线旅游平台积累了大量景点、美食、评论和用户画像数据，为数据驱动型旅游服务系统提供了基础。",
        "4.2": "现有平台通常将景点浏览与餐饮查询分开处理，用户在制定出行计划时需要频繁切换页面，决策路径较长。",
        "5.2": "本课题聚焦“去哪玩、附近吃什么、别人怎么评价”这一联合决策场景，构建集数据采集、推荐分析、地图联动与评论服务于一体的游食联动推荐系统。",
    },
    5: {
        "1.2": "研究背景与需求分析",
        "2.3": "研究意义",
        "2.6": "项目目标",
        "3": "业务意义\n提升旅游场景下景点选择与餐饮决策的一体化服务能力，缩短用户信息检索路径。",
        "4": "技术意义\n验证爬虫、分层存储、Spark 计算与前后端分离的完整工程实现方案。",
        "5": "系统目标\n实现景点、美食、评论、推荐和地图联动的一体化平台，形成完整业务闭环。",
        "6": "研究内容\n完成数据采集、数据处理、推荐建模、页面实现与测试验证，支撑系统落地。",
    },
    6: {
        "1.2": "研究背景与需求分析",
        "2.10": "需求分析",
        "2.11": "系统面向普通用户和管理员两类角色，围绕景点浏览、餐饮选择、评论查看和推荐服务展开设计。",
        "2.12": "功能需求",
        "2.13": "非功能需求",
        "2.14": "普通用户：登录注册、首页浏览、联动地图、个性化推荐、详情页查看、评论与收藏。",
        "2.15": "管理员：查看用户、评论、收藏、推荐结果和景食映射结果，用于系统维护与效果验证。",
        "2.16": "性能需求：离线复杂计算前置，在线查询轻量化，确保页面和接口具备较好的响应速度。",
        "2.17": "可维护性：采集层、计算层、服务层和表现层边界清晰，便于后续功能扩展与系统维护。",
        "2.18": "可扩展性：便于后续接入 Kafka、Flink、路线规划以及 Agent 智能助手等能力。",
    },
    8: {
        "4": "02",
        "5": "系统设计与数据链路",
        "6": "System Design and Data Pipeline",
    },
    9: {
        "1.2": "系统设计与数据链路",
        "3.3.2": "系统分层",
        "3.3.1": "系统整体划分为采集层、存储层、计算层、服务层和表现层，各层职责清晰、边界明确。",
        "4.3.2": "技术选型",
        "4.3.1": "采集使用 Scrapy，计算使用 Spark，服务层采用 Django REST API，前端采用 Vue3。",
        "5.3.2": "设计说明",
        "5.3.1": "系统以数据驱动为核心，实现从原始采集、离线处理到页面展示的完整工程闭环。",
        "6.2.2": "系统总体架构设计\n【此处预留插入：系统总体架构图】",
    },
    10: {
        "1.2": "系统设计与数据链路",
        "3": "ODS / DWD\n原始数据首先进入 ODS 层保存，经过清洗、去重和字段标准化后进入 DWD 明细层。",
        "4": "ADS / BIZ\nSpark 基于 DWD 数据生成热榜、联动映射、推荐结果和评论服务表，用户交互数据进入 BIZ 层。",
        "5": "服务链路\nADS 与 BIZ 数据同步到 MySQL 应用库，再由 Django REST API 提供统一查询服务。",
        "6": "页面消费\nVue 前端通过统一接口完成首页、推荐页、联动页和详情页展示。\n【此处预留插入：数据链路流程图】",
    },
    11: {
        "1.2": "系统设计与数据链路",
        "3.2": "核心数据表设计",
        "3.1": "系统以 ads_item_info 为统一主表，围绕推荐、联动、评论和业务交互构建主题服务表与业务表。",
        "4.1.2": "主题结果表\nads_item_info、ads_popular_sights、ads_popular_foods、ads_sight_food_mapping、ads_user_recommendation",
        "4.2.2": "评论与业务表\nads_item_review_stats、ads_item_review_highlights、ads_item_review_detail、biz_favorite、biz_review",
    },
    12: {
        "1.2": "系统设计与数据链路",
        "5": "Haversine 距离算法\n用于计算景点与美食之间的球面距离，为景点周边美食联动提供空间计算基础。",
        "6": "ALS 协同过滤算法\n对用户评分矩阵进行分解，输出景点与美食个性化推荐结果。",
        "7": "评论聚合思路\n离线生成评论摘要、精选短评与评论明细，在线接口只负责轻量查询与数据组装。",
    },
    16: {
        "4": "03",
        "5": "核心功能与实现效果",
        "6": "Core Functions and Effects",
    },
    17: {
        "1.2": "核心功能与实现效果",
        "4.2.1": "01.",
        "4.2.2": "首页大屏展示热门景点、热门美食、统计指标和地图总览，是系统统一入口。",
        "4.2.3": "首页大屏",
        "5.2.1": "02.",
        "5.2.2": "游食联动模块在统一地图中展示景点与美食点位，支持按城市和类型进行筛选。",
        "5.2.3": "游食联动",
        "6.1": "首页集成热榜、分析卡片和地图总览，突出系统的数据分析与可视化能力。",
        "6.2": "页面特点",
        "7.1": "景点采用绿色标记，美食采用橙色标记，点击点位可跳转至对应详情页。",
        "7.2": "交互特点",
    },
    18: {
        "1.2": "核心功能与实现效果",
        "2.3.1": "根据用户历史评分行为生成景点与美食推荐结果，并将推荐强度与真实评分分开展示。",
        "2.3.2": "个性化推荐",
        "3.3.1": "景点详情展示周边美食联动结果，美食详情展示位置、评分、评论摘要和评论列表。",
        "3.3.2": "详情页设计",
        "4.3.1": "系统支持评论摘要、精选短评、评论列表、收藏与用户评论写入，形成推荐到交互的完整闭环。",
        "4.3.2": "评论与收藏\n【此处预留插入：推荐页或详情页截图】",
    },
    19: {
        "1.2": "系统设计与数据链路",
        "3.1.1": "前端实现\n基于 Vue3、Element Plus 与高德地图完成页面交互、图表展示与地图可视化。",
        "3.1.3": "01",
        "3.2.1": "后端实现\n基于 Django 与 Django REST Framework 提供认证、推荐、地图、评论和收藏接口。",
        "3.2.3": "02",
        "3.3.1": "部署环境\n系统运行于 hadoop01、hadoop02、hadoop03 三节点集群，Spark 与 HDFS 支撑离线处理。\n【此处预留插入：三节点部署结构图】",
        "3.3.3": "03",
    },
    21: {
        "4": "04",
        "5": "测试结果与总结展望",
        "6": "Testing Results and Outlook",
    },
    22: {
        "1.2": "测试结果与总结展望",
        "2.1": "功能测试",
        "3.1": "接口测试",
        "4.1": "数据验证",
        "5.1": "性能优化",
        "6": "完成登录注册、首页大屏、联动地图、推荐模块、详情页、评论和收藏等功能测试。",
        "7": "推荐接口、地图接口、评论接口和收藏接口均能正常返回结果并支撑前端页面。",
        "8": "推荐结果表、景食映射表和评论服务表均已成功生成，并可稳定服务页面查询。",
        "9": "通过离线结果前置、地图点位控制和服务层轻量查询提升系统整体响应效率。\n【此处预留插入：功能测试结果表 / 接口测试结果表】",
    },
    23: {
        "1.2": "测试结果与总结展望",
        "4.2": "本系统完成了从数据采集、分层处理、推荐建模到前后端展示的完整实现链路，能够支撑旅游场景下景点与美食的联合推荐、评论服务与地图联动功能。",
        "5.2.1": "实现了景点与美食统一建模、ALS 推荐、LBS 联动、评论服务和前后端分离展示。",
        "5.2.2": "项目总结",
        "5.3.1": "后续可结合 Kafka、Flink、增量爬虫与 Agent 能力，进一步增强系统实时处理和智能决策能力。",
        "5.3.2": "未来展望",
    },
    25: {
        "6": "THANK YOU",
        "7": "感谢各位老师聆听",
        "8": "请批评指正",
        "9.1": "答辩人：陈仕杰",
        "9.2": "日期：2026年04月",
    },
}


def get_shape_by_path(shapes, path):
    parts = path.split('.')
    cur_shapes = shapes
    current = None
    for idx, token in enumerate(parts):
        current = cur_shapes[int(token) - 1]
        if idx < len(parts) - 1:
            cur_shapes = current.shapes
    return current


def set_shape_text(shape, text):
    if not hasattr(shape, 'text_frame'):
        return
    tf = shape.text_frame
    tf.clear()
    lines = (text or '').split('\n')
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        for run in p.runs:
            run.font.name = 'Microsoft YaHei'
            run.font.size = Pt(18)
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE


def set_placeholder_style(shape):
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(245, 250, 255)
    shape.line.color.rgb = RGBColor(52, 152, 219)
    shape.line.width = Pt(2)
    tf = shape.text_frame
    tf.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
    for p in tf.paragraphs:
        p.alignment = PP_ALIGN.CENTER
        for run in p.runs:
            run.font.name = 'Microsoft YaHei'
            run.font.size = Pt(18)
            run.font.bold = True
            run.font.color.rgb = RGBColor(44, 62, 80)


def remove_shape(shape):
    sp = shape._element
    sp.getparent().remove(sp)


def add_placeholder(slide, left, top, width, height, text):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.text = text
    set_placeholder_style(box)
    return box


def reorder_slides(prs, order):
    sldIdLst = prs.slides._sldIdLst
    original = list(sldIdLst)
    for el in list(sldIdLst):
        sldIdLst.remove(el)
    for idx in [i - 1 for i in order]:
        sldIdLst.append(original[idx])


prs = Presentation(str(TEMPLATE))
for slide_idx, replacements in TEXT_MAP.items():
    slide = prs.slides[slide_idx - 1]
    for path, text in replacements.items():
        shape = get_shape_by_path(slide.shapes, path)
        set_shape_text(shape, text)

# slide 11: remove chart and add table placeholder
slide11 = prs.slides[10]
chart_shape = slide11.shapes[1]
left, top, width, height = chart_shape.left, chart_shape.top, chart_shape.width, chart_shape.height
remove_shape(chart_shape)
add_placeholder(slide11, left, top, width, height, '【此处预留插入：核心数据表结构设计表】')

# slide 17: replace two picture blocks with screenshot placeholders
slide17 = prs.slides[16]
for shape_index, text in [(3, '【此处预留插入：首页大屏截图】'), (2, '【此处预留插入：游食联动地图截图】')]:
    shp = slide17.shapes[shape_index - 1]
    left, top, width, height = shp.left, shp.top, shp.width, shp.height
    remove_shape(shp)
    add_placeholder(slide17, left, top, width, height, text)

reorder_slides(prs, ORDER)
prs.save(str(OUT_ASCII))
print(OUT_ASCII)
