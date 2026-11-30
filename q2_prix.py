from pyspark.sql import SparkSession
from pyspark.sql.functions import col, hour, avg, round as sround

spark = SparkSession.builder.master("local[*]").appName("q2_prix").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/clean/yellow_2025-01")
df = df.withColumn("pickup_hour", hour(col("tpep_pickup_datetime")))

q2 = (
    df.groupBy("pickup_hour")
      .agg(
          sround(avg("fare_amount"), 2).alias("prix_moyen"),
          sround(avg("trip_distance"), 2).alias("distance_moyenne")
      )
      .orderBy("pickup_hour")
)
q2.show(24)

spark.stop()
