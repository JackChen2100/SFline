from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_VERTICAL_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

ROOT = Path(r'D:\SFLine')
OUT_ASCII = ROOT / 'docs' / 'thesis-defense-custom.pptx'

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

NAVY = RGBColor(35, 38, 77)
BLUE = RGBColor(52, 152, 219)
MID_BLUE = RGBColor(104, 164, 225)
LIGHT_BG = RGBColor(247, 250, 254)
PALE = RGBColor(229, 239, 248)
TEXT = RGBColor(40, 58, 90)
MUTED = RGBColor(106, 120, 146)
WHITE = RGBColor(255, 255, 255)
LIGHT_BORDER = RGBColor(205, 223, 239)


def add_full_bg(slide, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)


def add_decoration(slide):
    c1 = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.7), Inches(-0.55), Inches(3.3), Inches(3.3))
    c1.fill.solid(); c1.fill.fore_color.rgb = PALE; c1.fill.transparency = 0.18
    c1.line.fill.background()
    c2 = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-1.0), Inches(5.8), Inches(2.5), Inches(2.5))
    c2.fill.solid(); c2.fill.fore_color.rgb = PALE; c2.fill.transparency = 0.28
    c2.line.fill.background()


def add_title(slide, section, title, subtitle=None):
    tag = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(0.45), Inches(1.15), Inches(0.42))
    tag.fill.solid(); tag.fill.fore_color.rgb = NAVY; tag.line.fill.background()
    tf = tag.text_frame; tf.clear(); tf.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = section; r.font.name = 'Microsoft YaHei'; r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(Inches(0.7), Inches(0.95), Inches(8.5), Inches(0.62))
    tf = tb.text_frame; tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = title; r.font.name = 'Microsoft YaHei'; r.font.size = Pt(24); r.font.bold = True; r.font.color.rgb = NAVY
    if subtitle:
        p2 = tf.add_paragraph(); p2.space_before = Pt(2)
        r2 = p2.add_run(); r2.text = subtitle; r2.font.name = 'Times New Roman'; r2.font.size = Pt(10); r2.font.color.rgb = MUTED

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(1.58), Inches(1.4), Inches(0.05))
    line.fill.solid(); line.fill.fore_color.rgb = BLUE; line.line.fill.background()


def add_footer(slide, page_no):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.68), Inches(7.02), Inches(12.0), Inches(0.015))
    line.fill.solid(); line.fill.fore_color.rgb = LIGHT_BORDER; line.line.fill.background()
    tb = slide.shapes.add_textbox(Inches(12.15), Inches(6.85), Inches(0.45), Inches(0.18))
    tf = tb.text_frame; tf.clear(); p = tf.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
    r = p.add_run(); r.text = str(page_no); r.font.name = 'Times New Roman'; r.font.size = Pt(11); r.font.color.rgb = MUTED


def add_body(slide, bullets, left=0.8, top=1.9, width=5.5, height=4.6, font_size=19):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame; tf.clear(); tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    for i, text in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = text; p.space_after = Pt(8); p.bullet = True; p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.name = 'Microsoft YaHei'; r.font.size = Pt(font_size); r.font.color.rgb = TEXT


def add_placeholder(slide, x, y, w, h, text, fill=WHITE):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid(); box.fill.fore_color.rgb = fill; box.line.color.rgb = BLUE; box.line.width = Pt(2.2)
    tf = box.text_frame; tf.clear(); tf.word_wrap = True; tf.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text; r.font.name = 'Microsoft YaHei'; r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = TEXT


def add_card(slide, x, y, w, h, title, body, accent=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid(); card.fill.fore_color.rgb = WHITE; card.line.color.rgb = LIGHT_BORDER; card.line.width = Pt(1.5)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.08))
    bar.fill.solid(); bar.fill.fore_color.rgb = accent; bar.line.fill.background()
    t1 = slide.shapes.add_textbox(Inches(x+0.18), Inches(y+0.18), Inches(w-0.36), Inches(0.42))
    p1 = t1.text_frame.paragraphs[0]
    r1 = p1.add_run(); r1.text = title; r1.font.name = 'Microsoft YaHei'; r1.font.size = Pt(18); r1.font.bold = True; r1.font.color.rgb = NAVY
    t2 = slide.shapes.add_textbox(Inches(x+0.18), Inches(y+0.68), Inches(w-0.36), Inches(h-0.86))
    tf2 = t2.text_frame; tf2.clear(); tf2.word_wrap = True; tf2.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    lines = body if isinstance(body, list) else [body]
    for i, line in enumerate(lines):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph(); p.text = line; p.space_after = Pt(6)
        for r in p.runs:
            r.font.name = 'Microsoft YaHei'; r.font.size = Pt(14); r.font.color.rgb = TEXT


def add_section_divider(num, title, subtitle):
    slide = prs.slides.add_slide(blank)
    add_full_bg(slide, NAVY)
    wave = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.7), Inches(13.33), Inches(1.8))
    wave.fill.solid(); wave.fill.fore_color.rgb = RGBColor(48, 56, 107); wave.fill.transparency = 0.15; wave.line.fill.background()
    big = slide.shapes.add_textbox(Inches(0.8), Inches(1.25), Inches(1.8), Inches(2.0))
    p = big.text_frame.paragraphs[0]
    r = p.add_run(); r.text = num; r.font.name = 'Times New Roman'; r.font.size = Pt(46); r.font.bold = True; r.font.color.rgb = RGBColor(136, 150, 207)
    tb = slide.shapes.add_textbox(Inches(2.15), Inches(2.1), Inches(8.5), Inches(1.0))
    tf = tb.text_frame; tf.clear(); p = tf.paragraphs[0]
    r = p.add_run(); r.text = title; r.font.name = 'Microsoft YaHei'; r.font.size = Pt(28); r.font.bold = True; r.font.color.rgb = WHITE
    p2 = tf.add_paragraph(); p2.space_before = Pt(8)
    r2 = p2.add_run(); r2.text = subtitle; r2.font.name = 'Times New Roman'; r2.font.size = Pt(14); r2.font.color.rgb = RGBColor(201, 212, 241)

# 1 封面
slide = prs.slides.add_slide(blank)
add_full_bg(slide, WHITE)
left_band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(3.05), Inches(7.5))
left_band.fill.solid(); left_band.fill.fore_color.rgb = NAVY; left_band.line.fill.background()
sep = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.55), Inches(0), Inches(0.18), Inches(7.5))
sep.fill.solid(); sep.fill.fore_color.rgb = BLUE; sep.line.fill.background()
for i, t in enumerate(['Hadoop','Spark','Django','Vue3']):
    y = 1.4 + i*0.95
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(y), Inches(1.75), Inches(0.52))
    pill.fill.solid(); pill.fill.fore_color.rgb = RGBColor(49,57,108); pill.line.color.rgb = RGBColor(120, 147, 215); pill.line.width = Pt(1.2)
    p = pill.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = t; r.font.name = 'Times New Roman'; r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = WHITE
for x,y,w,h,c in [(10.3,0.7,2.2,2.2,PALE),(9.6,4.8,3.1,1.6,PALE),(6.2,5.8,2.0,0.28,RGBColor(229,236,247))]:
    sh=slide.shapes.add_shape(MSO_SHAPE.OVAL if h>1 else MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = c; sh.fill.transparency = 0.2 if c==PALE else 0.0; sh.line.fill.background()
box = slide.shapes.add_textbox(Inches(3.3), Inches(1.45), Inches(8.8), Inches(2.0))
tf = box.text_frame; tf.clear(); tf.word_wrap = True
p = tf.paragraphs[0]; r = p.add_run(); r.text = '基于 Hadoop 与 Spark 的'; r.font.name = 'Microsoft YaHei'; r.font.size = Pt(26); r.font.color.rgb = MUTED
p2 = tf.add_paragraph(); p2.space_before = Pt(8); r2 = p2.add_run(); r2.text = '游食联动推荐系统设计与实现'; r2.font.name = 'Microsoft YaHei'; r2.font.size = Pt(30); r2.font.bold = True; r2.font.color.rgb = NAVY
p3 = tf.add_paragraph(); p3.space_before = Pt(18); r3 = p3.add_run(); r3.text = 'Defense Presentation'; r3.font.name = 'Times New Roman'; r3.font.size = Pt(18); r3.font.bold = True; r3.font.color.rgb = BLUE
info = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.35), Inches(4.45), Inches(6.8), Inches(1.45))
info.fill.solid(); info.fill.fore_color.rgb = RGBColor(248,251,255); info.line.color.rgb = LIGHT_BORDER
it = info.text_frame; it.clear(); it.word_wrap = True
for i, line in enumerate(['学院：XXX学院    专业：XXX专业','答辩人：陈仕杰    学号：202212904105','指导教师：XXX    日期：2026年04月']):
    p = it.paragraphs[0] if i==0 else it.add_paragraph(); p.text = line; p.space_after = Pt(6)
    for r in p.runs: r.font.name = 'Microsoft YaHei'; r.font.size = Pt(16); r.font.color.rgb = TEXT

# 2 目录
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'CONTENTS', '目 录', '答辩内容概览')
contents = [
    ('01', '研究背景与需求分析', '说明课题背景、研究意义、业务痛点与系统需求。'),
    ('02', '系统设计与数据链路', '说明系统架构、部署环境、数据分层与核心数据表设计。'),
    ('03', '核心功能与实现效果', '展示首页大屏、游食联动、推荐模块与详情页实现效果。'),
    ('04', '测试结果与总结展望', '汇报系统测试情况、项目成果、不足与后续优化方向。'),
]
coords = [(0.9,1.95),(6.95,1.95),(0.9,4.05),(6.95,4.05)]
for (num, title, body), (x,y) in zip(contents, coords):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(5.35), Inches(1.55))
    card.fill.solid(); card.fill.fore_color.rgb = WHITE; card.line.color.rgb = LIGHT_BORDER
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x+0.18), Inches(y+0.18), Inches(0.72), Inches(0.42))
    badge.fill.solid(); badge.fill.fore_color.rgb = NAVY; badge.line.fill.background()
    p=badge.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
    r=p.add_run(); r.text=num; r.font.name='Times New Roman'; r.font.size=Pt(14); r.font.bold=True; r.font.color.rgb=WHITE
    t1 = slide.shapes.add_textbox(Inches(x+1.0), Inches(y+0.15), Inches(4.0), Inches(0.35))
    p=t1.text_frame.paragraphs[0]; r=p.add_run(); r.text=title; r.font.name='Microsoft YaHei'; r.font.size=Pt(18); r.font.bold=True; r.font.color.rgb=NAVY
    t2 = slide.shapes.add_textbox(Inches(x+0.2), Inches(y+0.68), Inches(4.95), Inches(0.62))
    p=t2.text_frame.paragraphs[0]; r=p.add_run(); r.text=body; r.font.name='Microsoft YaHei'; r.font.size=Pt(13); r.font.color.rgb=TEXT
add_footer(slide, 2)

# 3 过渡页
add_section_divider('01', '研究背景与需求分析', 'Research Background and Requirements')

# 4 背景
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 01', '研究背景', 'Why this project matters')
add_body(slide, ['在线旅游平台积累了大量景点、美食、评论和用户画像数据，为数据驱动型旅游服务系统提供了基础。','现有平台通常将景点浏览与餐饮查询分开处理，用户在制定出行计划时需要频繁切换页面，决策路径较长。','用户在旅游决策中不仅关注“去哪玩”，还关注“附近吃什么”“别人怎么评价”。','因此，需要构建一套集景点、美食、推荐、评论与地图联动于一体的系统。'], width=6.1, font_size=18)
add_placeholder(slide, 7.25, 1.95, 5.15, 3.95, '【此处预留插入：业务痛点图\n或联合决策示意图】', fill=RGBColor(251,253,255))
add_footer(slide, 4)

# 5 意义与目标
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 01', '研究意义与项目目标', 'Business value and technical goals')
add_card(slide, 0.9, 1.9, 5.65, 1.65, '业务意义', '提升旅游场景下景点选择与餐饮决策的一体化服务能力，缩短用户信息检索路径。', BLUE)
add_card(slide, 6.75, 1.9, 5.65, 1.65, '技术意义', '验证爬虫、分层存储、Spark 计算与前后端分离的完整工程实现方案。', MID_BLUE)
add_card(slide, 0.9, 3.95, 5.65, 1.65, '系统目标', '实现景点、美食、评论、推荐和地图联动的一体化平台，形成完整业务闭环。', NAVY)
add_card(slide, 6.75, 3.95, 5.65, 1.65, '研究内容', '完成数据采集、数据处理、推荐建模、页面实现与测试验证，支撑系统落地。', BLUE)
add_footer(slide, 5)

# 6 需求分析
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 01', '需求分析', 'User roles and system requirements')
add_card(slide, 0.85, 1.9, 5.6, 1.55, '普通用户需求', '登录注册、首页浏览、联动地图、个性化推荐、详情页查看、评论与收藏。', BLUE)
add_card(slide, 0.85, 3.65, 5.6, 1.55, '管理员需求', '查看用户、评论、收藏、推荐结果和景食映射结果，用于系统维护与效果验证。', MID_BLUE)
add_card(slide, 0.85, 5.4, 5.6, 1.05, '非功能需求', '性能稳定、结构清晰、便于扩展、交互友好。', NAVY)
add_placeholder(slide, 6.8, 1.9, 5.55, 4.55, '【此处预留插入：用户角色与功能关系图】', fill=RGBColor(251,253,255))
add_footer(slide, 6)

# 7 过渡页
add_section_divider('02', '系统设计与数据链路', 'System Design and Data Pipeline')

# 8 架构
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 02', '系统总体架构设计', 'Layered architecture')
add_body(slide, ['系统整体划分为采集层、存储层、计算层、服务层和表现层五个部分，各层职责清晰、边界明确。','采集层负责获取景点、美食、评论和用户画像数据。','计算层基于 Spark 完成清洗、统计分析、ALS 推荐和 LBS 联动。','服务层通过 Django REST API 提供统一服务，表现层负责页面交互与可视化展示。'], width=5.8, font_size=18)
add_placeholder(slide, 7.0, 1.9, 5.4, 4.7, '【此处预留插入：系统总体架构图】', fill=RGBColor(251,253,255))
add_footer(slide, 8)

# 9 部署
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 02', '前后端实现与部署环境', 'Technology stack and deployment')
add_body(slide, ['前端基于 Vue3、Element Plus 和高德地图实现页面交互与地图可视化。','后端基于 Django 与 Django REST Framework 提供认证、推荐、地图、评论和收藏接口。','系统运行于 hadoop01、hadoop02、hadoop03 三节点环境中。','Spark 与 HDFS 支撑离线处理，MySQL 承载应用查询数据。'], width=5.9, font_size=18)
add_placeholder(slide, 6.95, 1.95, 5.4, 4.65, '【此处预留插入：三节点部署结构图】', fill=RGBColor(251,253,255))
add_footer(slide, 9)

# 10 数据链路
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 02', '数据链路设计', 'ODS / DWD / ADS / BIZ')
add_body(slide, ['原始数据进入 ODS 层，清洗与标准化后进入 DWD 明细层。','Spark 生成 ADS 主题结果，包括热榜、联动映射、推荐结果和评论服务表。','用户收藏和用户评论进入 BIZ 层，形成在线业务交互数据。','ADS 与 BIZ 同步到 MySQL，再由 Django REST API 提供统一查询服务。'], width=5.7, font_size=18)
add_placeholder(slide, 6.95, 1.95, 5.4, 4.65, '【此处预留插入：数据链路流程图】', fill=RGBColor(251,253,255))
add_footer(slide, 10)

# 11 核心表
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 02', '核心数据表设计', 'Core tables and service roles')
intro = slide.shapes.add_textbox(Inches(0.9), Inches(1.85), Inches(11.5), Inches(0.45))
p=intro.text_frame.paragraphs[0]; r=p.add_run(); r.text='系统以 ads_item_info 为统一主表，围绕推荐、联动、评论和业务交互构建主题服务表与业务表。'; r.font.name='Microsoft YaHei'; r.font.size=Pt(16); r.font.color.rgb=TEXT
rows, cols = 6, 3
table = slide.shapes.add_table(rows, cols, Inches(0.9), Inches(2.35), Inches(11.45), Inches(3.4)).table
table.columns[0].width = Inches(2.8); table.columns[1].width = Inches(3.0); table.columns[2].width = Inches(5.65)
for j,h in enumerate(['表名','数据层','主要作用']):
    cell = table.cell(0,j); cell.text = h; cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
    for p in cell.text_frame.paragraphs:
        p.alignment = PP_ALIGN.CENTER
        for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(14); r.font.bold=True; r.font.color.rgb=WHITE
for i,row in enumerate([('ads_item_info','ADS','景点与美食统一主表，支撑首页、推荐页、详情页和地图展示'),('ads_sight_food_mapping','ADS','景点与周边美食联动映射表，支撑游食联动模块'),('ads_user_recommendation','ADS','用户景点和美食推荐结果表，支撑推荐页'),('ads_item_review_*','ADS','支撑评论摘要、评论亮点和评论列表展示'),('biz_favorite / biz_review','BIZ','承载收藏与用户评论行为，构成交互闭环')], start=1):
    for j,val in enumerate(row):
        cell = table.cell(i,j); cell.text = val; cell.fill.solid(); cell.fill.fore_color.rgb = WHITE; cell.text_frame.word_wrap = True
        for p in cell.text_frame.paragraphs:
            for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(12); r.font.color.rgb=TEXT
note = slide.shapes.add_textbox(Inches(0.9), Inches(5.95), Inches(11.4), Inches(0.55))
p=note.text_frame.paragraphs[0]; r=p.add_run(); r.text='【如需展示完整表结构，可在此处补充：核心数据表结构设计表或核心表关系图】'; r.font.name='Microsoft YaHei'; r.font.size=Pt(13); r.font.color.rgb=MUTED
add_footer(slide, 11)

# 12 算法
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 02', '关键算法与实现思路', 'Haversine / ALS / 评论聚合')
add_card(slide, 0.9, 1.9, 3.7, 2.2, 'Haversine 距离算法', '用于计算景点与美食之间的球面距离，为景点周边美食联动提供空间计算基础。', BLUE)
add_card(slide, 4.82, 1.9, 3.7, 2.2, 'ALS 协同过滤算法', '对用户评分矩阵进行分解，输出景点与美食个性化推荐结果。', MID_BLUE)
add_card(slide, 8.74, 1.9, 3.7, 2.2, '评论聚合思路', '离线生成评论摘要、精选短评与评论明细，在线接口只负责轻量查询与数据组装。', NAVY)
add_placeholder(slide, 1.1, 4.55, 11.1, 1.35, '【此处可补充：关键公式、算法流程图或实现示意图】', fill=RGBColor(251,253,255))
add_footer(slide, 12)

# 13 过渡页
add_section_divider('03', '核心功能与实现效果', 'Core Functions and Effects')

# 14 首页与联动
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 03', '首页大屏与游食联动模块', 'Dashboard and linkage map')
summary = slide.shapes.add_textbox(Inches(0.9), Inches(1.8), Inches(11.5), Inches(0.85))
tf=summary.text_frame; tf.clear(); tf.word_wrap=True
for i,line in enumerate(['首页大屏展示热门景点、热门美食、统计指标和地图总览，是系统统一入口。','游食联动模块在统一地图中展示景点与美食点位，支持按城市和类型筛选。','景点采用绿色标记，美食采用橙色标记，点击点位可跳转至对应详情页。']):
    p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=line; p.bullet=True; p.space_after=Pt(6)
    for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(16); r.font.color.rgb=TEXT
add_placeholder(slide, 0.95, 2.95, 5.6, 3.35, '【此处预留插入：首页大屏截图】', fill=RGBColor(251,253,255))
add_placeholder(slide, 6.8, 2.95, 5.55, 3.35, '【此处预留插入：游食联动地图截图】', fill=RGBColor(251,253,255))
add_footer(slide, 14)

# 15 推荐与详情
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 03', '个性化推荐与详情页设计', 'Recommendation and detail pages')
summary = slide.shapes.add_textbox(Inches(0.9), Inches(1.8), Inches(11.5), Inches(0.95))
tf=summary.text_frame; tf.clear(); tf.word_wrap=True
for i,line in enumerate(['根据用户历史评分行为生成景点与美食推荐结果，并将“推荐强度”和“真实评分”分开展示。','景点详情页重点展示周边美食联动结果，美食详情页重点展示位置、评分和评论信息。','系统支持评论摘要、精选短评、评论列表、收藏与用户评论写入，形成交互闭环。']):
    p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=line; p.bullet=True; p.space_after=Pt(6)
    for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(16); r.font.color.rgb=TEXT
add_placeholder(slide, 0.95, 3.1, 5.6, 3.2, '【此处预留插入：推荐页截图】', fill=RGBColor(251,253,255))
add_placeholder(slide, 6.8, 3.1, 5.55, 3.2, '【此处预留插入：详情页截图】', fill=RGBColor(251,253,255))
add_footer(slide, 15)

# 16 过渡页
add_section_divider('04', '测试结果与总结展望', 'Testing Results and Outlook')

# 17 测试结果
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 04', '系统测试结果', 'Functional and API testing')
add_body(slide, ['功能测试覆盖登录注册、首页大屏、联动地图、推荐模块、详情页、评论和收藏等核心功能。','接口测试覆盖推荐接口、地图接口、评论接口和收藏接口。','数据验证表明推荐结果表、景食映射表和评论服务表均已成功生成并可稳定查询。','通过离线结果前置、地图点位控制和服务层轻量查询提升系统响应效率。'], left=0.9, top=1.75, width=11.2, height=1.6, font_size=16)
lt = slide.shapes.add_table(5, 3, Inches(0.95), Inches(3.55), Inches(5.45), Inches(2.45)).table
for j,h in enumerate(['测试模块','测试内容','结论']):
    c=lt.cell(0,j); c.text=h; c.fill.solid(); c.fill.fore_color.rgb=BLUE
    for p in c.text_frame.paragraphs:
        p.alignment=PP_ALIGN.CENTER
        for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(12); r.font.bold=True; r.font.color.rgb=WHITE
for i,row in enumerate([('登录注册','登录、退出、状态保持','通过'),('首页大屏','榜单、地图、图表加载','通过'),('游食联动','筛选、点位跳转','通过'),('推荐与详情','推荐结果与详情展示','通过')],1):
    for j,val in enumerate(row):
        c=lt.cell(i,j); c.text=val
        for p in c.text_frame.paragraphs:
            for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(11); r.font.color.rgb=TEXT
rt = slide.shapes.add_table(5, 3, Inches(6.8), Inches(3.55), Inches(5.45), Inches(2.45)).table
for j,h in enumerate(['接口路径','测试要点','结论']):
    c=rt.cell(0,j); c.text=h; c.fill.solid(); c.fill.fore_color.rgb=MID_BLUE
    for p in c.text_frame.paragraphs:
        p.alignment=PP_ALIGN.CENTER
        for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(12); r.font.bold=True; r.font.color.rgb=WHITE
for i,row in enumerate([('/api/login/','认证与返回结构','通过'),('/api/recommend/{user_id}/','推荐结果返回','通过'),('/api/map/data/','地图点位数据查询','通过'),('/api/reviews/...','评论摘要与列表','通过')],1):
    for j,val in enumerate(row):
        c=rt.cell(i,j); c.text=val
        for p in c.text_frame.paragraphs:
            for r in p.runs: r.font.name='Microsoft YaHei'; r.font.size=Pt(11); r.font.color.rgb=TEXT
add_footer(slide, 17)

# 18 总结展望
slide = prs.slides.add_slide(blank)
add_full_bg(slide, LIGHT_BG); add_decoration(slide); add_title(slide, 'PART 04', '总结与展望', 'Summary and future work')
add_card(slide, 0.9, 1.95, 5.7, 4.25, '项目总结', ['完成了从数据采集、分层处理、推荐建模到前后端展示的完整实现链路。','实现了景点与美食统一建模、ALS 推荐、LBS 联动、评论服务和前后端分离展示。','系统已经能够支撑首页大屏、联动地图、推荐页、详情页、评论和收藏等核心模块。'], BLUE)
add_card(slide, 6.75, 1.95, 5.7, 4.25, '未来展望', ['当前不足包括冷启动能力有限、路线规划未集成、评论语义挖掘不够深入。','后续可结合 Kafka、Flink、增量爬虫和 Agent 能力，增强实时处理与智能决策能力。'], NAVY)
add_footer(slide, 18)

# 19 结束页
slide = prs.slides.add_slide(blank)
add_full_bg(slide, WHITE)
head = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.25))
head.fill.solid(); head.fill.fore_color.rgb = NAVY; head.line.fill.background()
for x,y,w,h in [(0.7,5.35,2.1,2.1),(10.8,0.95,1.9,1.9),(9.8,5.75,2.7,0.36)]:
    sh=slide.shapes.add_shape(MSO_SHAPE.OVAL if h>1 else MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = PALE; sh.fill.transparency = 0.2 if h>1 else 0.0; sh.line.fill.background()
box = slide.shapes.add_textbox(Inches(2.0), Inches(2.0), Inches(9.3), Inches(1.2))
tf=box.text_frame; tf.clear(); p=tf.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text='感谢各位老师聆听'; r.font.name='Microsoft YaHei'; r.font.size=Pt(30); r.font.bold=True; r.font.color.rgb=NAVY
p2=tf.add_paragraph(); p2.alignment=PP_ALIGN.CENTER; p2.space_before=Pt(10)
r2=p2.add_run(); r2.text='请批评指正'; r2.font.name='Microsoft YaHei'; r2.font.size=Pt(20); r2.font.color.rgb=BLUE
info = slide.shapes.add_textbox(Inches(4.4), Inches(4.3), Inches(4.6), Inches(0.7))
p=info.text_frame.paragraphs[0]; p.alignment=PP_ALIGN.CENTER
r=p.add_run(); r.text='答辩人：陈仕杰    日期：2026年04月'; r.font.name='Microsoft YaHei'; r.font.size=Pt(16); r.font.color.rgb=TEXT

prs.save(str(OUT_ASCII))
print(str(OUT_ASCII))
