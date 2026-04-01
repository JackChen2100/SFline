# -*- coding: utf-8 -*-
"""
@Author: Senior Big Data Architect
@Desc: Windows MySQL -> Kafka 数据同步工具
@Constraint: 内存优化 (Batch Read), 类型兼容 (Decimal/Date)
"""

import json
import time
import logging
import pymysql
from datetime import datetime, date
from decimal import Decimal
from kafka import KafkaProducer
from pymysql.cursors import SSCursor

# ================= 配置区域 (请根据实际环境修改) =================
MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'rootroot',  # 请修改为您的密码
    'db': 'ods_travel_bigdata',
    'charset': 'utf8mb4'
}

# 虚拟机 Kafka 地址 (已根据您的环境更新)
KAFKA_BOOTSTRAP_SERVERS = ['192.168.56.128:9092'] 

# 批处理大小 (防止内存溢出)
BATCH_SIZE = 1000

# 表与 Topic 映射
TASKS = [
    {'table': 'ods_ctrip_sight_info', 'topic': 'topic_sight', 'id_col': 'sight_id'},
    {'table': 'ods_ctrip_food_info',  'topic': 'topic_food',  'id_col': 'shop_id'},
    {'table': 'ods_ctrip_user_rating', 'topic': 'topic_rating', 'id_col': 'id'},
    {'table': 'ods_ctrip_user_profile', 'topic': 'topic_user', 'id_col': 'user_id'}
]

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ================= 核心工具类 =================

class ComplexEncoder(json.JSONEncoder):
    """解决 JSON 无法序列化 Decimal 和 datetime 的问题"""
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        if isinstance(obj, Decimal):
            return float(obj)
        return json.JSONEncoder.default(self, obj)

def create_producer():
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v, cls=ComplexEncoder).encode('utf-8'),
            # 优化发送性能
            batch_size=16384,
            linger_ms=10,
            compression_type='gzip'
        )
        logger.info(f"Kafka Producer 连接成功: {KAFKA_BOOTSTRAP_SERVERS}")
        return producer
    except Exception as e:
        logger.error(f"Kafka 连接失败: {e}")
        exit(1)

def sync_table(producer, task):
    table = task['table']
    topic = task['topic']
    
    logger.info(f"开始同步表: {table} -> Topic: {topic}")
    
    conn = pymysql.connect(**MYSQL_CONFIG)
    try:
        # 使用 SSCursor (流式游标) 避免一次性加载所有数据到内存
        with conn.cursor(cursor=SSCursor) as cursor:
            sql = f"SELECT * FROM {table}"
            cursor.execute(sql)
            
            total_count = 0
            while True:
                rows = cursor.fetchmany(BATCH_SIZE)
                if not rows:
                    break
                
                # 获取列名
                columns = [col[0] for col in cursor.description]
                
                for row in rows:
                    # 将 tuple 转为 dict
                    data = dict(zip(columns, row))
                    
                    # 发送消息
                    # key 使用 id 保证同一条数据的顺序性 (虽然这里是全量同步，但习惯要好)
                    key_bytes = str(data.get(task['id_col'])).encode('utf-8')
                    producer.send(topic, key=key_bytes, value=data)
                
                total_count += len(rows)
                logger.info(f"[{table}] 已发送 {total_count} 条数据...")
                
                # 强制刷新缓冲区，防止积压
                producer.flush()
                
    except Exception as e:
        logger.error(f"同步表 {table} 失败: {e}")
    finally:
        conn.close()
        logger.info(f"表 {table} 同步完成。")

# ================= 主程序 =================

if __name__ == '__main__':
    logger.info("启动数据同步任务...")
    
    kafka_producer = create_producer()
    
    for task in TASKS:
        sync_table(kafka_producer, task)
        time.sleep(2) # 稍微歇一下，防止瞬间网络拥堵

    kafka_producer.close()
    logger.info("所有任务执行完毕。")
