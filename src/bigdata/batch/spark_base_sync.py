# -*- coding: utf-8 -*-
"""
@Project: SightFood-Link (游食智联)
@Author: Senior Big Data Architect
@Desc: Base Info Sync (DWD -> ADS: ads_item_info) - Wide Table Strategy
@Platform: Spark Standalone Cluster (hadoop01:7077)
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lit, when

# ================= 环境与路径配置 =================
HDFS_NAMENODE = "hdfs://192.168.56.128:9000"
MYSQL_URL = "jdbc:mysql://192.168.56.128:3306/ads_travel_bigdata?useSSL=false&useUnicode=true&characterEncoding=utf8&allowPublicKeyRetrieval=true"

# 输入路径
INPUT_SIGHT_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/sight_info"
INPUT_FOOD_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/food_info"

# 输出表名
OUTPUT_TABLE = "ads_item_info"


def get_spark_session():
    return SparkSession.builder \
        .appName("SF-Link_Base_Sync_Wide") \
        .config("spark.sql.shuffle.partitions", "4") \
        .getOrCreate()


def run_sync():
    spark = get_spark_session()
    log4jLogger = spark._jvm.org.apache.log4j
    logger = log4jLogger.LogManager.getLogger(__name__)

    logger.info("Starting Base Info Sync (Wide Table)...")

    try:
        # 1. 读取景点数据
        df_sight = spark.read.parquet(INPUT_SIGHT_PATH)

        # 字段映射: sight -> item
        # sight_level -> tags (修正: 普通 -> 普通景区)
        df_sight_mapped = df_sight.select(
            col("sight_id").alias("item_id"),
            lit("sight").alias("item_type"),
            col("sight_name").alias("name"),
            col("city_name"),
            col("score").cast("double"),
            col("comment_count").cast("int"),
            col("ticket_price").cast("double").alias("price"),
            col("address"),
            col("main_image"),
            col("sight_images").alias("images"),
            col("lat").cast("double"),
            col("lon").cast("double"),
            col("intro"),
            col("open_time"),
            lit(None).cast("string").alias("signature_dishes"),
            when(col("sight_level") == "普通", "普通景区")
            .otherwise(col("sight_level"))
            .alias("tags")
        )

        # 2. 读取美食数据
        df_food = spark.read.parquet(INPUT_FOOD_PATH)

        # 字段映射: food -> item
        # food_type -> tags
        df_food_mapped = df_food.select(
            col("shop_id").alias("item_id"),
            lit("food").alias("item_type"),
            col("shop_name").alias("name"),
            col("city_name"),
            col("score").cast("double"),
            col("comment_count").cast("int"),
            col("avg_price").cast("double").alias("price"),
            col("address"),
            col("main_image"),
            col("shop_images").alias("images"),
            col("lat").cast("double"),
            col("lon").cast("double"),
            lit(None).cast("string").alias("intro"),
            col("open_time"),
            col("signature_dishes"),
            col("food_type").alias("tags")
        )

        # 3. 合并数据 (Union)
        df_final = df_sight_mapped.unionByName(df_food_mapped)

        # 4. 写入 MySQL
        logger.info(f"Writing {df_final.count()} items to {OUTPUT_TABLE}...")

        df_final.write \
            .format("jdbc") \
            .option("url", MYSQL_URL) \
            .option("dbtable", OUTPUT_TABLE) \
            .option("user", "root") \
            .option("password", "rootroot") \
            .option("driver", "com.mysql.cj.jdbc.Driver") \
            .mode("overwrite") \
            .save()

        logger.info("Base Info Sync finished successfully.")

    except Exception as e:
        logger.error(f"Sync Failed: {str(e)}")
        raise e
    finally:
        spark.stop()


if __name__ == "__main__":
    run_sync()