# -*- coding: utf-8 -*-
"""
@Project: SightFood-Link (游食智联)
@Author: Senior Big Data Architect
@Desc: Popular Sights & Foods Calculation (DWD -> ADS)
@Platform: Spark Standalone Cluster (hadoop01:7077)
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, desc

# ================= 环境与路径配置 =================
HDFS_NAMENODE = "hdfs://192.168.56.128:9000"
MYSQL_URL = "jdbc:mysql://192.168.56.128:3306/ads_travel_bigdata?useSSL=false&useUnicode=true&characterEncoding=utf8&allowPublicKeyRetrieval=true"

# 输入路径
INPUT_SIGHT_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/sight_info"
INPUT_FOOD_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/food_info"


def get_spark_session():
    return SparkSession.builder \
        .appName("SF-Link_Popular_Batch_v2") \
        .config("spark.sql.shuffle.partitions", "4") \
        .getOrCreate()


def calculate_top20(spark, input_path, output_table, id_col, name_col, extra_cols=[]):
    """
    通用 Top 20 计算函数
    """
    log4jLogger = spark._jvm.org.apache.log4j
    logger = log4jLogger.LogManager.getLogger(__name__)

    logger.info(f"Calculating Top 20 for {output_table}...")

    try:
        df = spark.read.parquet(input_path)

        # 动态构建选择列
        select_exprs = [
            col(id_col),
            col(name_col),
            col("score").cast("double"),
            col("comment_count").cast("int"),
            col("main_image")
        ]

        # 添加额外列 (如 avg_price)
        for c in extra_cols:
            if c == "avg_price":
                select_exprs.append(col(c).cast("double"))
            else:
                select_exprs.append(col(c))

        # 计算 Top 20
        popular_df = df.select(*select_exprs) \
            .orderBy(desc("score"), desc("comment_count")) \
            .limit(20)

        # 写入 MySQL
        logger.info(f"Writing results to {output_table}...")

        popular_df.write \
            .format("jdbc") \
            .option("url", MYSQL_URL) \
            .option("dbtable", output_table) \
            .option("user", "root") \
            .option("password", "rootroot") \
            .option("driver", "com.mysql.cj.jdbc.Driver") \
            .mode("overwrite") \
            .save()

        logger.info(f"Finished {output_table}.")

    except Exception as e:
        logger.error(f"Failed for {output_table}: {str(e)}")
        raise e


def run_popular_calculation():
    spark = get_spark_session()

    # 1. 热门景点 (Top 20 Sights)
    calculate_top20(spark, INPUT_SIGHT_PATH, "ads_popular_sights", "sight_id", "sight_name")

    # 2. 热门美食 (Top 20 Foods)
    # 注意：这里传入 shop_id 和 shop_name，以及额外的 avg_price 和 food_type
    calculate_top20(spark, INPUT_FOOD_PATH, "ads_popular_foods", "shop_id", "shop_name", ["avg_price", "food_type"])

    spark.stop()


if __name__ == "__main__":
    run_popular_calculation()