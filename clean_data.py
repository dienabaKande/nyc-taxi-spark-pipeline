from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = SparkSession.builder.master("local[*]").appName("clean_data").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/yellow_tripdata_2025-01.parquet")
avant = df.count()

df_clean = (
    df.filter((col("trip_distance") >= 0.1) & (col("trip_distance") <= 100))
      .filter((col("fare_amount") >= 3) & (col("fare_amount") <= 500))
      .filter((col("tip_amount") >= 0) & (col("tip_amount") <= 100))
      .filter(col("total_amount") > 0)
      .filter(col("tpep_pickup_datetime") >= "2025-01-01")
      .filter(col("tpep_pickup_datetime") < "2025-02-01")
      .filter(col("tpep_dropoff_datetime") > col("tpep_pickup_datetime"))
)

apres = df_clean.count()
retirees = avant - apres
print("Avant nettoyage :", avant)
print("Apres nettoyage :", apres)
print("Lignes retirees :", retirees, "soit", round(retirees / avant * 100, 2), "%")

df_clean.write.mode("overwrite").parquet("data/clean/yellow_2025-01")

spark.stop()
