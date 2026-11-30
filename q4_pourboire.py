from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, hour, avg, count, round as sround

spark = SparkSession.builder.master("local[*]").appName("q4_pourboire").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/clean/yellow_2025-01")

# Pourboire en pourcentage du prix de la course
df = df.withColumn("tip_pct", col("tip_amount") / col("fare_amount") * 100)

# Noms lisibles pour les modes de paiement
df = df.withColumn(
    "mode_paiement",
    when(col("payment_type") == 1, "Carte")
    .when(col("payment_type") == 2, "Especes")
    .when(col("payment_type") == 3, "Gratuit")
    .when(col("payment_type") == 4, "Litige")
    .otherwise("Autre")
)

print("Pourboires par mode de paiement :")
q4a = (
    df.groupBy("mode_paiement")
      .agg(
          count("*").alias("nb_courses"),
          sround(avg("tip_amount"), 2).alias("pourboire_moyen"),
          sround(avg("tip_pct"), 1).alias("pourboire_pct")
      )
      .orderBy(col("nb_courses").desc())
)
q4a.show()

print("Pourboires par heure (paiements par carte uniquement) :")
q4b = (
    df.filter("payment_type = 1")
      .withColumn("pickup_hour", hour(col("tpep_pickup_datetime")))
      .groupBy("pickup_hour")
      .agg(sround(avg("tip_pct"), 1).alias("pourboire_pct"))
      .orderBy("pickup_hour")
)
q4b.show(24)

spark.stop()
