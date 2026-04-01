# -*- coding: utf-8 -*-
"""
@Project: SightFood-Link (游食智联)
@Author: Senior Big Data Architect
@Desc: Spark Structured Streaming (Kafka -> HDFS ODS)
@Usage: python3 kafka_to_hdfs.py [sight|food|rating|user]
@Constraint: 内存极度受限 (4GB Env), 单任务运行
@Update: 已补全所有 MySQL 原始字段，包含 user_profile
"""

import sys
import logging
from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, to_timestamp
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, IntegerType, BooleanType, LongType

# ================= 配置区域 =================
# HDFS NameNode 地址
HDFS_NAMENODE = "hdfs://192.168.56.128:9000"

KAFKA_BOOTSTRAP_SERVERS = "192.168.56.128:9092"

# 检查点与数据存储路径
CHECKPOINT_ROOT = f"{HDFS_NAMENODE}/warehouse/travel/checkpoints"
OUTPUT_ROOT = f"{HDFS_NAMENODE}/warehouse/travel/ods"

# 日志配置
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_spark_session(app_name):
    """
    获取 SparkSession，针对 4GB 内存环境进行深度优化
    """
    return SparkSession.builder \
        .appName(app_name) \
        .master("local[2]") \
        .config("spark.driver.memory", "512m") \
        .config("spark.sql.shuffle.partitions", "2") \
        .config("spark.default.parallelism", "2") \
        .config("spark.streaming.stopGracefullyOnShutdown", "true") \
        .config("spark.sql.parquet.compression.codec", "snappy") \
        .getOrCreate()

def get_schema(task_type):
    """
    定义全量字段 Schema，与 MySQL 表结构完全一致
    """
    if task_type == 'sight':
        return StructType([
            StructField("sight_id", StringType()),
            StructField("sight_name", StringType()),
            StructField("city_name", StringType()),
            StructField("ticket_price", DoubleType()),
            StructField("is_free", BooleanType()),
            StructField("score", DoubleType()),
            StructField("comment_count", IntegerType()),
            StructField("sight_level", StringType()),
            StructField("address", StringType()),
            StructField("open_time", StringType()),
            StructField("lat", StringType()),
            StructField("lon", StringType()),
            StructField("intro", StringType()),
            StructField("sight_images", StringType()),
            StructField("item_type", StringType()),
            StructField("create_time", StringType())
        ])
    elif task_type == 'food':
        return StructType([
            StructField("shop_id", StringType()),
            StructField("shop_name", StringType()),
            StructField("city_name", StringType()),
            StructField("avg_price", DoubleType()),
            StructField("score", DoubleType()),
            StructField("comment_count", IntegerType()),
            StructField("food_type", StringType()),
            StructField("tags", StringType()),
            StructField("signature_dishes", StringType()),
            StructField("address", StringType()),
            StructField("phone", StringType()),
            StructField("open_time", StringType()),
            StructField("lat", StringType()),
            StructField("lon", StringType()),
            StructField("shop_images", StringType()),
            StructField("item_type", StringType()),
            StructField("create_time", StringType())
        ])
    elif task_type == 'rating':
        return StructType([
            StructField("id", LongType()),
            StructField("user_id", StringType()),
            StructField("item_id", StringType()),
            StructField("item_type", StringType()),
            StructField("rating", DoubleType()),
            StructField("comment_text", StringType()),
            StructField("image_urls", StringType()),
            StructField("publish_time", StringType()),
            StructField("create_time", StringType())
        ])
    elif task_type == 'user':
        return StructType([
            StructField("user_id", StringType()),
            StructField("user_nick", StringType()),
            StructField("user_member", StringType()),
            StructField("user_level", StringType()),
            StructField("gender", StringType()),
            StructField("user_image", StringType()),
            StructField("create_time", StringType())
        ])
    else:
        raise ValueError("Unknown task type")

def run_stream(task_type):
    spark = get_spark_session(f"SF-Link_ODS_{task_type.capitalize()}")
    spark.sparkContext.setLogLevel("WARN")
    
    topic = f"topic_{task_type}"
    # 特殊处理 user 表名
    if task_type == 'rating':
        table_name = "user_rating"
    elif task_type == 'user':
        table_name = "user_profile"
    else:
        table_name = f"{task_type}_info"
        
    schema = get_schema(task_type)
    
    logger.info(f"启动流处理任务: {task_type} | Topic: {topic} -> HDFS: {table_name}")
    
    try:
        # 1. 读取 Kafka
        df = spark.readStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP_SERVERS) \
            .option("subscribe", topic) \
            .option("startingOffsets", "earliest") \
            .option("failOnDataLoss", "false") \
            .load()
        
        # 2. 解析 JSON
        parsed_df = df.select(
            from_json(col("value").cast("string"), schema).alias("data")
        ).select("data.*")
        
        # 3. 类型转换 (处理时间字段)
        if "create_time" in parsed_df.columns:
            parsed_df = parsed_df.withColumn("create_time", to_timestamp(col("create_time"), "yyyy-MM-dd HH:mm:ss"))
        if "publish_time" in parsed_df.columns:
             parsed_df = parsed_df.withColumn("publish_time", to_timestamp(col("publish_time"), "yyyy-MM-dd HH:mm:ss"))

        # 4. 写入 HDFS
        query = parsed_df.writeStream \
            .outputMode("append") \
            .format("parquet") \
            .option("path", f"{OUTPUT_ROOT}/{table_name}") \
            .option("checkpointLocation", f"{CHECKPOINT_ROOT}/{table_name}") \
            .trigger(processingTime='1 minute') \
            .start()
            
        query.awaitTermination()
        
    except Exception as e:
        logger.error(f"任务失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 kafka_to_hdfs.py [sight|food|rating|user]")
        sys.exit(1)
        
    task = sys.argv[1]
    if task not in ['sight', 'food', 'rating', 'user']:
        print("Error: Invalid task type. Choose from [sight, food, rating, user]")
        sys.exit(1)
        
    run_stream(task)
