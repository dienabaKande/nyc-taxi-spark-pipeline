from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, hour, to_date, count, sum as ssum, round as sround
)

spark = SparkSession.builder.master("local[*]").appName("build_cube").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/clean/yellow_2025-01")

df = (
    df.withColumn("date", to_date(col("tpep_pickup_datetime")))
      .withColumn("heure", hour(col("tpep_pickup_datetime")))
      .withColumn("tip_pct", col("tip_amount") / col("fare_amount") * 100)
      .withColumn(
          "mode_paiement",
          when(col("payment_type") == 1, "Carte")
          .when(col("payment_type") == 2, "Especes")
          .when(col("payment_type") == 3, "Gratuit")
          .when(col("payment_type") == 4, "Litige")
          .otherwise("Autre (Flex Fare)")
      )
      .withColumn(
          "tranche",
          when(col("trip_distance") < 1, "1) 0-1 mile")
          .when(col("trip_distance") < 2, "2) 1-2 miles")
          .when(col("trip_distance") < 3, "3) 2-3 miles")
          .when(col("trip_distance") < 5, "4) 3-5 miles")
          .when(col("trip_distance") < 10, "5) 5-10 miles")
          .when(col("trip_distance") < 20, "6) 10-20 miles")
          .otherwise("7) 20+ miles")
      )
)

cube = (
    df.groupBy("date", "heure", "mode_paiement", "tranche")
      .agg(
          count("*").alias("nb_courses"),
          sround(ssum("fare_amount"), 2).alias("sum_fare"),
          sround(ssum("trip_distance"), 2).alias("sum_dist"),
          sround(ssum("tip_amount"), 2).alias("sum_tip"),
          sround(ssum("tip_pct"), 2).alias("sum_tip_pct"),
      )
)

print("Lignes du cube :", cube.count())
cube.toPandas().to_csv("outputs/cube.csv", index=False)
print("OK : outputs/cube.csv")

spark.stop()
