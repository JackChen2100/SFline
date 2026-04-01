# -*- coding: utf-8 -*-
"""
@Project: SightFood-Link (游食智联)
@Author: Senior Big Data Architect
@Desc: LBS Batch Calculation (DWD -> ADS: ads_sight_food_mapping)
@Platform: Spark Standalone Cluster (hadoop01:7077)
"""

import math
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, udf, lit, collect_list, struct, to_json
from pyspark.sql.types import DoubleType, StringType, DecimalType

# ================= 环境与路径配置 =================
# HDFS NameNode
HDFS_NAMENODE = "hdfs://192.168.56.128:9000"

# MySQL ADS 配置
MYSQL_URL = "jdbc:mysql://192.168.56.128:3306/ads_travel_bigdata?useSSL=false&useUnicode=true&characterEncoding=utf8&allowPublicKeyRetrieval=true"

# 输入路径
INPUT_SIGHT_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/sight_info"
INPUT_FOOD_PATH = f"{HDFS_NAMENODE}/warehouse/travel/dwd/food_info"

# 输出表名
OUTPUT_TABLE = "ads_sight_food_mapping"


def get_spark_session():
    return SparkSession.builder \
        .appName("SF-Link_LBS_Batch") \
        .config("spark.sql.shuffle.partitions", "8") \
        .config("spark.default.parallelism", "8") \
        .config("spark.memory.fraction", "0.6") \
        .config("spark.storage.memoryFraction", "0.5") \
        .getOrCreate()


def haversine(lat1, lon1, lat2, lon2):
    try:
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
    except (ValueError, TypeError):
        return 9999.0
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def run_lbs_calculation():
    spark = get_spark_session()
    log4jLogger = spark._jvm.org.apache.log4j
    logger = log4jLogger.LogManager.getLogger(__name__)

    logger.info("Starting LBS Calculation...")

    try:
        logger.info(f"Reading from {INPUT_SIGHT_PATH} and {INPUT_FOOD_PATH}")

        df_sight = spark.read.parquet(INPUT_SIGHT_PATH) \
            .select("sight_id", "sight_name", "city_name", "lat", "lon") \
            .withColumnRenamed("lat", "sight_lat") \
            .withColumnRenamed("lon", "sight_lon")

        df_food = spark.read.parquet(INPUT_FOOD_PATH) \
            .select("shop_id", "shop_name", "city_name", "lat", "lon", "avg_price", "score", "food_type") \
            .withColumnRenamed("lat", "food_lat") \
            .withColumnRenamed("lon", "food_lon") \
            .withColumnRenamed("city_name", "food_city") \
            .withColumnRenamed("score", "food_score")

        distance_udf = udf(haversine, DoubleType())

        # 关联计算
        joined_df = df_sight.join(df_food, df_sight.city_name == df_food.food_city)

        # 过滤距离 <= 3km
        result_df = joined_df.withColumn("distance", distance_udf(
            col("sight_lat"), col("sight_lon"), col("food_lat"), col("food_lon")
        )).filter(col("distance") <= 3.0)

        # 聚合结果
        food_struct = struct(
            col("shop_id"),
            col("shop_name"),
            col("distance").cast("decimal(10,2)").alias("dist_km"),
            col("avg_price"),
            col("food_score"),
            col("food_type")
        )

        final_df = result_df.groupBy("sight_id", "sight_name").agg(
            to_json(collect_list(food_struct)).alias("nearby_food_json")
        )

        # 写入 MySQL (直接写死参数，防止字典引用错误)
        logger.info(f"Writing results to MySQL table: {OUTPUT_TABLE}")

        final_df.write \
            .format("jdbc") \
            .option("url", MYSQL_URL) \
            .option("dbtable", OUTPUT_TABLE) \
            .option("user", "root") \
            .option("password", "rootroot") \
            .option("driver", "com.mysql.cj.jdbc.Driver") \
            .mode("append") \
            .save()

        logger.info("LBS Calculation finished successfully.")

    except Exception as e:
        logger.error(f"LBS Calculation Failed: {str(e)}")
        raise e
    finally:
        spark.stop()


if __name__ == "__main__":
    run_lbs_calculation()