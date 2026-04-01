# -*- coding: utf-8 -*-
"""
@Project: SightFood-Link (游食智联)
@Author: Senior Big Data Architect
@Desc: ALS Hybrid Recommendation (Sights + Foods)
@Platform: Spark Standalone Cluster (hadoop01:7077)
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, collect_list, struct, to_json, lit, explode, broadcast
from pyspark.ml.recommendation import ALS
from pyspark.ml.feature import StringIndexer
from pyspark.ml import Pipeline
from pyspark.sql.types import IntegerType, DoubleType, StringType

# ================= 环境与路径配置 =================
HDFS_NAMENODE = "hdfs://192.168.56.128:9000"
MYSQL_URL = "jdbc:mysql://192.168.56.128:3306/ads_travel_bigdata?useSSL=false&useUnicode=true&characterEncoding=utf8&allowPublicKeyRetrieval=true"

# 输入路径
INPUT_RATING_PATH = f"{HDFS_NAMENODE}/warehouse/travel/ods/user_rating"

# 输出表名
OUTPUT_TABLE = "ads_user_recommendation"


def get_spark_session():
    return SparkSession.builder \
        .appName("SF-Link_ALS_Hybrid") \
        .config("spark.sql.shuffle.partitions", "4") \
        .config("spark.default.parallelism", "4") \
        .config("spark.memory.fraction", "0.5") \
        .config("spark.storage.memoryFraction", "0.2") \
        .config("spark.ui.showConsoleProgress", "false") \
        .config("spark.driver.memory", "512m") \
        .config("spark.executor.memory", "512m") \
        .getOrCreate()


def train_and_recommend(spark, df_rating, item_type_filter, output_col_name, json_id_key):
    """
    通用训练函数：针对特定 item_type (sight/food) 训练 ALS 并返回推荐结果
    :param json_id_key: 最终 JSON 中的 ID 字段名 (如 sight_id 或 food_id)
    """
    log4jLogger = spark._jvm.org.apache.log4j
    logger = log4jLogger.LogManager.getLogger(__name__)

    logger.info(f"Training ALS model for {item_type_filter}...")

    # 1. 过滤数据
    df_filtered = df_rating.filter(col("item_type") == item_type_filter)
    df_filtered.cache()

    # 检查是否有数据
    if df_filtered.count() == 0:
        logger.warn(f"No data found for {item_type_filter}, skipping...")
        df_filtered.unpersist()
        return None

    # 2. StringIndexer (User & Item)
    indexer_user = StringIndexer(inputCol="user_id", outputCol="user_id_int").setHandleInvalid("skip")
    indexer_item = StringIndexer(inputCol="item_id", outputCol="item_id_int").setHandleInvalid("skip")

    pipeline = Pipeline(stages=[indexer_user, indexer_item])
    model_pipeline = pipeline.fit(df_filtered)
    df_indexed = model_pipeline.transform(df_filtered)

    df_indexed = df_indexed.withColumn("rating", col("rating").cast(DoubleType()))

    # 3. 训练 ALS
    # checkpointInterval=2 防止 StackOverflowError
    # rank=10 降低矩阵维度以节省内存 (原为20)
    als = ALS(maxIter=10, regParam=0.05, rank=15,
              userCol="user_id_int", itemCol="item_id_int", ratingCol="rating",
              coldStartStrategy="drop", nonnegative=True, checkpointInterval=2)
    model = als.fit(df_indexed)

    # 4. 生成推荐
    userRecs = model.recommendForAllUsers(5)

    # 5. 还原 ID
    try:
        user_labels = model_pipeline.stages[0].labels
        item_labels = model_pipeline.stages[1].labels
    except AttributeError:
        logger.warn("Could not retrieve labels.")
        df_filtered.unpersist()
        return None

    # 创建映射表
    user_mapping = spark.createDataFrame(
        [(i, str(label)) for i, label in enumerate(user_labels)], ["user_id_int", "user_id_str"]
    )
    item_mapping = spark.createDataFrame(
        [(i, str(label)) for i, label in enumerate(item_labels)], ["item_id_int", "item_id_str"]
    )

    # 展开推荐
    exploded = userRecs.select(col("user_id_int"), explode("recommendations").alias("rec"))

    # Join 还原
    # 注意：这里 user_id_int 是针对当前 item_type 的局部索引，必须用当前 pipeline 的 mapping 还原
    # 内存优化：移除 user_mapping 的 broadcast，防止用户量大时 Driver/Executor OOM
    df_joined = exploded.join(user_mapping, "user_id_int") \
        .join(broadcast(item_mapping), exploded.rec.item_id_int == item_mapping.item_id_int) \
        .select(
        col("user_id_str").alias("user_id"),
        col("item_id_str").alias(json_id_key),
        col("rec.rating").alias("score")
    )

    # 聚合 JSON
    # 结构: {json_id_key} | score
    rec_struct = struct(
        col(json_id_key),
        col("score").cast("decimal(10,2)").alias("score")
    )

    result_df = df_joined.groupBy("user_id").agg(
        to_json(collect_list(rec_struct)).alias(output_col_name)
    )

    df_filtered.unpersist()
    return result_df


def run_als_hybrid():
    spark = get_spark_session()
    log4jLogger = spark._jvm.org.apache.log4j
    logger = log4jLogger.LogManager.getLogger(__name__)

    logger.info("Starting ALS Hybrid Recommendation...")
    
    # 设置 Checkpoint 目录防止 StackOverflow (内存受限环境必须项)
    spark.sparkContext.setCheckpointDir(f"{HDFS_NAMENODE}/tmp/spark_checkpoint")

    try:
        # 读取全量评分
        df_raw = spark.read.parquet(INPUT_RATING_PATH)

        # 1. 训练景点推荐 (JSON key: sight_id)
        df_sights = train_and_recommend(spark, df_raw, "sight", "recommend_sights_json", "sight_id")

        # 2. 训练美食推荐 (JSON key: food_id)
        df_foods = train_and_recommend(spark, df_raw, "food", "recommend_foods_json", "food_id")

        # 3. 合并结果 (Full Outer Join)
        final_df = None

        if df_sights is not None and df_foods is not None:
            final_df = df_sights.join(df_foods, "user_id", "outer")
        elif df_sights is not None:
            final_df = df_sights.withColumn("recommend_foods_json", lit(None).cast(StringType()))
        elif df_foods is not None:
            final_df = df_foods.withColumn("recommend_sights_json", lit(None).cast(StringType()))
        else:
            logger.warn("No recommendations generated for either sights or foods.")
            return

        # 4. 写入 MySQL
        logger.info(f"Writing results to MySQL table: {OUTPUT_TABLE}")

        final_df.write \
            .format("jdbc") \
            .option("url", MYSQL_URL) \
            .option("dbtable", OUTPUT_TABLE) \
            .option("user", "root") \
            .option("password", "rootroot") \
            .option("driver", "com.mysql.cj.jdbc.Driver") \
            .mode("overwrite") \
            .save()

        logger.info("ALS Hybrid Recommendation finished successfully.")

    except Exception as e:
        logger.error(f"ALS Failed: {str(e)}")
        raise e
    finally:
        spark.stop()


if __name__ == "__main__":
    run_als_hybrid()