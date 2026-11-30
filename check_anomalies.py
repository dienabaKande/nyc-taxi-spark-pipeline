from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = SparkSession.builder.master("local[*]").appName("check_anomalies").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/yellow_tripdata_2025-01.parquet")

print("Total des courses :", df.count())
print("distance <= 0     :", df.filter(col("trip_distance") <= 0).count())
print("distance > 100    :", df.filter(col("trip_distance") > 100).count())
print("prix <= 0         :", df.filter(col("fare_amount") <= 0).count())
print("prix > 500        :", df.filter(col("fare_amount") > 500).count())
print("pourboire < 0     :", df.filter(col("tip_amount") < 0).count())
print("total <= 0        :", df.filter(col("total_amount") <= 0).count())

spark.stop()
