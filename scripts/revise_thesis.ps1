param(
    [string]$SourcePath = 'D:\毕业设计\草稿箱\【2025版】本科毕业论文模板1.docx',
    [string]$OutputPath = 'D:\SFLine\thesis_revised.docx'
)

$ErrorActionPreference = 'Stop'

$wdReplaceAll = 2
$wdFindContinue = 1
$wdHeaderFooterPrimary = 1
$wdHeaderFooterEvenPages = 3

$newTitleCn = '基于Hadoop与Spark的游食联动推荐系统设计与实现'
$newTitleEn = 'Design and Implementation of a Travel-Food Linkage Recommendation System Based on Hadoop and Spark'
$newAbstractCn = '摘要：面向旅游场景中景点选择与周边餐饮决策割裂、评论信息分散和推荐效率不足等问题，设计并实现了一套基于Hadoop与Spark的游食联动推荐系统。系统以Scrapy完成景点、美食、评论和用户画像采集，以HDFS构建ODS、DWD、ADS分层数据链路，利用Spark完成清洗、热门榜单统计、LBS空间映射、ALS协同过滤推荐和评论摘要聚合，并通过Django REST API与Vue前端提供首页大屏、游食联动地图、个性化推荐、详情页、评论与收藏等功能。系统部署于三节点集群与MySQL应用库环境中，测试结果表明，该系统能够稳定支撑景点与美食联合展示、离线推荐结果服务和评论信息查询，具备较好的工程可实现性与扩展性。'
$newKeywordsCn = '关键词：旅游推荐；大数据；Spark；LBS联动；ALS算法'
$newAbstractEn = 'Abstract: A travel-food linkage recommendation system based on Hadoop and Spark is designed and implemented for the tourism scenario in which attraction selection, nearby dining decisions, review information, and recommendation services are usually separated across different platforms. The system adopts Scrapy to collect attraction, food, review, and user profile data, stores raw and processed data through a layered ODS-DWD-ADS pipeline on HDFS, and uses Spark to complete data cleansing, popularity statistics, location-based linkage calculation, collaborative filtering recommendation, and review aggregation tasks. Django REST API is used to provide service interfaces, while a Vue front end delivers the dashboard, map-based linkage, recommendation pages, detail pages, comment services, and favorite management functions. The deployed system runs on a three-node Hadoop and Spark cluster with MySQL as the application database. Test results show that the system can stably support attraction-food joint display, offline recommendation result delivery, map interaction, and review information query, and it provides clear data flow, modular architecture, and practical engineering extensibility for subsequent optimization of search, routing, and real-time recommendation capabilities.'
$newKeywordsEn = 'Keywords: Travel Recommendation; Big Data; Spark; LBS Linkage; ALS Algorithm'

function Replace-AllText {
    param(
        $Document,
        [string]$FindText,
        [string]$ReplaceText
    )

    $range = $Document.Content
    $find = $range.Find
    $find.ClearFormatting()
    $find.Replacement.ClearFormatting()
    $find.Text = $FindText
    $find.Replacement.Text = $ReplaceText
    $find.Forward = $true
    $find.Wrap = $wdFindContinue
    $find.Format = $false
    $find.MatchCase = $false
    $find.MatchWholeWord = $false
    $find.MatchWildcards = $false
    $find.MatchSoundsLike = $false
    $find.MatchAllWordForms = $false
    [void]$find.Execute($FindText, $false, $false, $false, $false, $false, $true, $wdFindContinue, $false, $ReplaceText, $wdReplaceAll)
}

function Replace-ParagraphText {
    param(
        $Document,
        [string]$FindText,
        [string]$ReplaceText
    )

    for ($i = 1; $i -le $Document.Paragraphs.Count; $i++) {
        $range = $Document.Paragraphs.Item($i).Range
        $text = $range.Text.Trim()
        if ($text -eq $FindText) {
            $range.Text = $ReplaceText + "`r"
            break
        }
    }
}

Copy-Item -LiteralPath $SourcePath -Destination $OutputPath -Force

$word = $null
$doc = $null

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $doc = $word.Documents.Open($OutputPath)

    $doc.PageSetup.TopMargin = $word.CentimetersToPoints(2)
    $doc.PageSetup.BottomMargin = $word.CentimetersToPoints(2)
    $doc.PageSetup.LeftMargin = $word.CentimetersToPoints(2.5)
    $doc.PageSetup.RightMargin = $word.CentimetersToPoints(2)

    foreach ($section in $doc.Sections) {
        $section.PageSetup.OddAndEvenPagesHeaderFooter = $true
        $section.Headers.Item($wdHeaderFooterPrimary).Range.Text = $newTitleCn
        $section.Headers.Item($wdHeaderFooterEvenPages).Range.Text = '莆田学院本科生毕业设计'
    }

    try {
        $doc.BuiltInDocumentProperties('Title').Value = $newTitleCn
    } catch {}

    $longParagraphReplacements = @(
        @{Find='摘要：随着数字旅游生态的爆发式增长，在线旅游平台积累了海量资源数据 。然而信息过载导致用户面临巨大的认知成本 。为应对旅游与餐饮异构数据割裂问题，应用Scrapy爬虫框架、Spark分布式计算引擎与ALS协同过滤技术设计和实现了游食智联（SF-Link）系统 。系统功能涵盖高并发数据采集、流批混合处理、LBS空间映射与混合推荐服务四大模块 。系统以一主二从模式部署在Hadoop与Spark分布式物理集群平台 。经测试，系统满足设计基本需求，稳定和可靠地运行 。'; Replace=$newAbstractCn},
        @{Find='Abstract: With the explosive growth of the digital tourism ecosystem, online travel platforms have accumulated vast amounts of resource data. However, information overload imposes significant cognitive costs on users. In this study, a tourism data analysis and visualization system (SF-Link) based on Python is designed and implemented. The system utilizes Scrapy distributed crawlers for data collection, Hadoop HDFS for persistent storage, and Spark for ETL processing. The core algorithm employs the Alternating Least Squares (ALS) matrix factorization method to address data sparsity, combined with LBS geographic constraints to achieve integration of travel and dining. Experimental results demonstrate that the system offers high-precision recommendations and millisecond-level response capabilities.'; Replace=$newAbstractEn},
        @{Find='基于系统架构与减负需求，数据库划分核心维表、统计分析层与用户行为业务层。ADS层引入反范式设计理念，大量应用JSON格式存储实体关联关系，彻底剥离查询阶段的实时Join运算开销。'; Replace='围绕应用服务与离线计算的解耦目标，数据库设计分为主题服务表与业务交互表两类。ADS层统一承载景点美食主表、热门榜单、景食空间映射、用户推荐结果以及评论摘要、精选短评和评论明细等主题数据；BIZ层存储收藏与用户评论等交互数据。该设计降低了前台实时联表查询成本，便于Django接口按模块装配页面数据，并为后续扩展搜索、路线规划和实时推荐功能保留接口边界。'}
    )

    foreach ($item in $longParagraphReplacements) {
        Replace-ParagraphText -Document $doc -FindText $item.Find -ReplaceText $item.Replace
    }

    $shortReplacements = @(
        @{Find='本 科 生 毕 业 论 文'; Replace='本 科 生 毕 业 设 计 说 明 书'},
        @{Find='基于Python的旅游数据分析与可视化系统的设计与实现'; Replace=$newTitleCn},
        @{Find='Design and Implementation of a Tourism Data Analysis and Visualization System Based on Python'; Replace=$newTitleEn},
        @{Find='SHIJIE CHEN'; Replace='Shijie Chen'},
        @{Find='College of Computer and Data Science, Advisor: LIANG ZENG'; Replace='College of Computer and Data Science, Advisor: Liang Zeng'},
        @{Find='2025 年 4 月'; Replace='2026 年 4 月'},
        @{Find='关键词：旅游推荐；大数据；Spark；ALS算法；'; Replace=$newKeywordsCn},
        @{Find='Keywords: Tourism Recommendation; Big Data; Spark; ALS Algorithm; Visual Analysis'; Replace=$newKeywordsEn},
        @{Find='1 引言'; Replace='1 绪论'},
        @{Find='2 相关技术介绍'; Replace='2 关键技术与开发环境'},
        @{Find='3游食智联系统架构与需求分析'; Replace='3 需求分析与总体设计'},
        @{Find='3.3 需求分析'; Replace='3.3 功能需求分析'},
        @{Find='4 数据处理与分析实现'; Replace='4 数据链路与数据库设计'},
        @{Find='5 离线计算与混合推荐模块实现'; Replace='5 核心功能设计与实现'},
        @{Find='6 后端业务服务模块实现'; Replace='6 后端服务与前端交互实现'},
        @{Find='7 系统压力测试与瓶颈调优'; Replace='7 系统测试与部署'},
        @{Find='8 结论'; Replace='8 总结与展望'},
        @{Find='[此处预留插入：系统架构设计图] 图1 游食智联系统总体架构设计图（宋体小五号字，居中）'; Replace='图1 游食智联系统总体架构设计图'},
        @{Find='[此处预留插入：系统总体流程图] 图2 游食智联系统总体流程图（宋体小五号字，居中）'; Replace='图2 游食智联系统总体流程图'},
        @{Find='[此处预留插入：数据库E-R图]'; Replace='图3 数据库E-R图'},
        @{Find='[此处预留插入：核心表结构或代码片段截图]'; Replace='图4 核心表结构与代码片段示意图'},
        @{Find='[此处预留插入：前端大屏界面截图]'; Replace='图5 前端大屏界面示意图'},
        @{Find='本项目'; Replace='项目'},
        @{Find='本系统'; Replace='系统'},
        @{Find='本文'; Replace='论文'},
        @{Find=' 。'; Replace='。'},
        @{Find=' ，'; Replace='，'},
        @{Find=' ：'; Replace='：'},
        @{Find=' ；'; Replace='；'},
        @{Find=' ）'; Replace='）'},
        @{Find='（ '; Replace='（'}
    )

    foreach ($item in $shortReplacements) {
        Replace-AllText -Document $doc -FindText $item.Find -ReplaceText $item.Replace
    }

    if ($doc.TablesOfContents.Count -gt 0) {
        foreach ($toc in $doc.TablesOfContents) {
            $toc.Update()
        }
    }

    $doc.Save()
}
finally {
    if ($doc -ne $null) { $doc.Close() }
    if ($word -ne $null) { $word.Quit() }
}

Write-Output "Revised thesis saved to: $OutputPath"
