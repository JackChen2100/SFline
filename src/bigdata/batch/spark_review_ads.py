# -*- coding: utf-8 -*-
"""
@Project: SightFood-Link (游食智联)
@Desc: Review Service Tables Sync (DWD -> ADS)
@Tables:
    - ads_item_review_stats
    - ads_item_review_highlights
    - ads_item_review_detail

默认按当前集群环境运行：
    - Spark Master: spark://192.168.56.128:7077
    - HDFS NameNode: hdfs://192.168.56.128:9000
    - MySQL: 192.168.56.128:3306 / ads_travel_bigdata

支持通过环境变量覆盖：
    SF_SPARK_MASTER
    SF_HDFS_NAMENODE
    SF_MYSQL_HOST
    SF_MYSQL_PORT
    SF_MYSQL_DB
    SF_MYSQL_USER
    SF_MYSQL_PASSWORD
"""

import os

from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import (
    avg,
    col,
    collect_list,
    count,
    current_timestamp,
    date_format,
    lit,
    max as spark_max,
    monotonically_increasing_id,
    row_number,
    substring,
    sum as spark_sum,
    to_json,
    when,
    struct,
)


# ================= 环境与路径配置 =================
SPARK_MASTER = os.getenv("SF_SPARK_MASTER", "spark://192.168.56.128:7077")
HDFS_NAMENODE = os.getenv("SF_HDFS_NAMENODE", "hdfs://192.168.56.128:9000")
MYSQL_HOST = os.getenv("SF_MYSQL_HOST", "192.168.56.128")
MYSQL_PORT = os.getenv("SF_MYSQL_PORT", "3306")
MYSQL_DB = os.getenv("SF_MYSQL_DB", "ads_travel_bigdata")
MYSQL_USER = os.getenv("SF_MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("SF_MYSQL_PASSWORD", "rootroot")

MYSQL_URL = (
    f"jdbc:mysql://{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    "?useSSL=false&useUnicode=true&characterEncoding=utf8&allowPublicKeyRetrieval=true"
)

INPUT_USER_RATING_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/user_rating"
INPUT_USER_PROFILE_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/user_profile"
INPUT_SIGHT_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/sight_info"
INPUT_FOOD_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/food_info"


def get_spark_session():
    return (
        SparkSession.builder.appName("SF-Link_Review_ADS")
        .master(SPARK_MASTER)
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.eventLog.enabled", "false")
        .config("spark.sql.session.timeZone", "Asia/Shanghai")
        .getOrCreate()
    )


def write_mysql(df, table_name):
    writer = (
        df.write.format("jdbc")
        .option("url", MYSQL_URL)
        .option("dbtable", table_name)
        .option("user", MYSQL_USER)
        .option("password", MYSQL_PASSWORD)
        .option("driver", "com.mysql.cj.jdbc.Driver")
    )
    writer.mode("overwrite").save()


def build_item_meta(spark):
    df_sight = (
        spark.read.parquet(INPUT_SIGHT_PATH)
        .select(
            col("sight_id").cast("string").alias("item_id"),
            lit("sight").alias("item_type"),
            col("city_name").cast("string").alias("city_name"),
        )
    )
    df_food = (
        spark.read.parquet(INPUT_FOOD_PATH)
        .select(
            col("shop_id").cast("string").alias("item_id"),
            lit("food").alias("item_type"),
            col("city_name").cast("string").alias("city_name"),
        )
    )
    return df_sight.unionByName(df_food)


def build_review_base(spark):
    df_rating = (
        spark.read.parquet(INPUT_USER_RATING_PATH)
        .select(
            col("id").cast("bigint").alias("source_id"),
            col("user_id").cast("string").alias("user_id"),
            col("item_id").cast("string").alias("item_id"),
            col("item_type").cast("string").alias("item_type"),
            col("rating").cast("double").alias("rating"),
            col("comment_text").cast("string").alias("comment_text"),
            col("image_urls").cast("string").alias("image_urls"),
            col("publish_time"),
            col("create_time"),
        )
    )

    df_profile = (
        spark.read.parquet(INPUT_USER_PROFILE_PATH)
        .select(
            col("user_id").cast("string").alias("user_id"),
            col("user_nick").cast("string").alias("user_nick"),
            col("user_member").cast("string").alias("user_member"),
            col("user_level").cast("string").alias("user_level"),
            col("gender").cast("string").alias("gender"),
            col("user_image").cast("string").alias("user_image"),
        )
    )

    df_item_meta = build_item_meta(spark)

    return (
        df_rating.alias("r")
        .join(df_profile.alias("p"), ["user_id"], "left")
        .join(df_item_meta.alias("m"), ["item_id", "item_type"], "left")
    )


def run_sync():
    spark = get_spark_session()
    logger = spark._jvm.org.apache.log4j.LogManager.getLogger(__name__)

    logger.info("Starting review ADS sync...")
    logger.info(f"Spark master: {SPARK_MASTER}")
    logger.info(f"HDFS namenode: {HDFS_NAMENODE}")
    logger.info(f"MySQL target: {MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}")

    try:
        df_base = build_review_base(spark).cache()

        # 1. 评论明细表
        df_detail = df_base.select(
            monotonically_increasing_id().alias("id"),
            lit("crawler").alias("source"),
            col("user_id"),
            col("user_nick"),
            col("user_image"),
            col("item_id"),
            col("item_type"),
            col("rating"),
            col("comment_text").alias("content"),
            col("image_urls"),
            col("publish_time"),
        )

        write_mysql(df_detail, "ads_item_review_detail")
        logger.info("ads_item_review_detail synced.")

        # 2. 评论摘要表
        df_stats = (
            df_base.groupBy("item_id", "item_type", "city_name")
            .agg(
                count("*").alias("review_count"),
                avg("rating").alias("avg_rating"),
                spark_max("publish_time").alias("latest_review_time"),
                spark_sum(
                    when(col("image_urls").isNotNull() & (col("image_urls") != ""), 1).otherwise(0)
                ).alias("image_review_count"),
                (
                    spark_sum(when(col("rating") >= 4.5, 1).otherwise(0)) / count("*")
                ).alias("high_rating_ratio"),
                (
                    spark_sum(
                        when((col("rating") >= 3.0) & (col("rating") < 4.5), 1).otherwise(0)
                    )
                    / count("*")
                ).alias("mid_rating_ratio"),
                (
                    spark_sum(when(col("rating") < 3.0, 1).otherwise(0)) / count("*")
                ).alias("low_rating_ratio"),
            )
            .withColumn("keyword_json", lit("[]"))
        )

        write_mysql(df_stats, "ads_item_review_stats")
        logger.info("ads_item_review_stats synced.")

        # 3. 评论高亮表
        highlight_window = Window.partitionBy("item_id", "item_type").orderBy(
            col("rating").desc(),
            col("publish_time").desc(),
        )

        df_highlight_source = (
            df_base.withColumn("rn", row_number().over(highlight_window))
            .filter(col("rn") <= 12)
            .select(
                col("item_id"),
                col("item_type"),
                struct(
                    col("user_id"),
                    col("user_nick"),
                    col("user_image"),
                    col("rating").alias("rating"),
                    substring(col("comment_text"), 1, 80).alias("content"),
                    date_format(col("publish_time"), "yyyy-MM-dd HH:mm:ss").alias("publish_time"),
                ).alias("bubble_item"),
            )
        )

        df_highlights = (
            df_highlight_source.groupBy("item_id", "item_type")
            .agg(to_json(collect_list("bubble_item")).alias("bubble_comments_json"))
            .withColumn("hot_keywords_json", lit("[]"))
            .withColumn("update_time", current_timestamp())
        )

        write_mysql(df_highlights, "ads_item_review_highlights")
        logger.info("ads_item_review_highlights synced.")

        logger.info("Review ADS sync finished successfully.")
    except Exception as exc:
        logger.error(f"Review ADS sync failed: {str(exc)}")
        raise
    finally:
        spark.stop()


if __name__ == "__main__":
    run_sync()
