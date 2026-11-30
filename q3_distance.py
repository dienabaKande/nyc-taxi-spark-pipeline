from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, avg, count, round as sround

spark = SparkSession.builder.master("local[*]").appName("q3_distance").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/clean/yellow_2025-01")

# Correlation entre distance et prix
corr = df.stat.corr("trip_distance", "fare_amount")
print("Correlation distance / prix :", round(corr, 3))

# Tranches de distance
df = df.withColumn(
    "tranche",
    when(col("trip_distance") < 1, "1) 0-1 mile")
    .when(col("trip_distance") < 2, "2) 1-2 miles")
    .when(col("trip_distance") < 3, "3) 2-3 miles")
    .when(col("trip_distance") < 5, "4) 3-5 miles")
    .when(col("trip_distance") < 10, "5) 5-10 miles")
    .when(col("trip_distance") < 20, "6) 10-20 miles")
    .otherwise("7) 20+ miles")
)

q3 = (
    df.groupBy("tranche")
      .agg(
          count("*").alias("nb_courses"),
          sround(avg("fare_amount"), 2).alias("prix_moyen")
      )
      .orderBy("tranche")
)
q3.show()

spark.stop()
