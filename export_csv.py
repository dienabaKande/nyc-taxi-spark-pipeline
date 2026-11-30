import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, hour, dayofweek, to_date,
    avg, count, countDistinct, round as sround
)

spark = SparkSession.builder.master("local[*]").appName("export_csv").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/clean/yellow_2025-01")

df = (
    df.withColumn("pickup_hour", hour(col("tpep_pickup_datetime")))
      .withColumn("pickup_dow", dayofweek(col("tpep_pickup_datetime")))
      .withColumn("pickup_date", to_date(col("tpep_pickup_datetime")))
      .withColumn("tip_pct", col("tip_amount") / col("fare_amount") * 100)
)

os.makedirs("outputs", exist_ok=True)

def exporter(sdf, nom):
    sdf.toPandas().to_csv("outputs/" + nom + ".csv", index=False)
    print("OK :", nom)

# Q1a : courses par heure
q1_heure = df.groupBy("pickup_hour").agg(count("*").alias("nb_courses")).orderBy("pickup_hour")
exporter(q1_heure, "q1_courses_par_heure")

# Q1b : courses par jour, corrigees du nombre de jours
q1_jour = (
    df.groupBy("pickup_dow")
      .agg(count("*").alias("nb_courses"), countDistinct("pickup_date").alias("nb_jours"))
      .withColumn("courses_par_jour", sround(col("nb_courses") / col("nb_jours"), 0))
      .withColumn("ordre", when(col("pickup_dow") == 1, 7).otherwise(col("pickup_dow") - 1))
      .withColumn(
          "jour",
          when(col("pickup_dow") == 1, "Dimanche")
          .when(col("pickup_dow") == 2, "Lundi")
          .when(col("pickup_dow") == 3, "Mardi")
          .when(col("pickup_dow") == 4, "Mercredi")
          .when(col("pickup_dow") == 5, "Jeudi")
          .when(col("pickup_dow") == 6, "Vendredi")
          .otherwise("Samedi")
      )
      .orderBy("ordre")
)
exporter(q1_jour, "q1_courses_par_jour")

# Q2 : prix et distance moyens par heure
q2 = (
    df.groupBy("pickup_hour")
      .agg(sround(avg("fare_amount"), 2).alias("prix_moyen"),
           sround(avg("trip_distance"), 2).alias("distance_moyenne"))
      .orderBy("pickup_hour")
)
exporter(q2, "q2_prix_par_heure")

# Q3 : prix moyen par tranche de distance
df3 = df.withColumn(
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
    df3.groupBy("tranche")
       .agg(count("*").alias("nb_courses"), sround(avg("fare_amount"), 2).alias("prix_moyen"))
       .orderBy("tranche")
)
exporter(q3, "q3_prix_par_distance")

# Q4a : pourboires par mode de paiement
df4 = df.withColumn(
    "mode_paiement",
    when(col("payment_type") == 1, "Carte")
    .when(col("payment_type") == 2, "Especes")
    .when(col("payment_type") == 3, "Gratuit")
    .when(col("payment_type") == 4, "Litige")
    .otherwise("Autre")
)
q4a = (
    df4.groupBy("payment_type", "mode_paiement")
       .agg(count("*").alias("nb_courses"),
            sround(avg("tip_amount"), 2).alias("pourboire_moyen"),
            sround(avg("tip_pct"), 1).alias("pourboire_pct"))
       .orderBy(col("nb_courses").desc())
)
q4a.show()
exporter(q4a, "q4_pourboire_par_paiement")

# Q4b : pourboire par heure, carte uniquement
q4b = (
    df.filter("payment_type = 1")
      .groupBy("pickup_hour")
      .agg(sround(avg("tip_pct"), 1).alias("pourboire_pct"))
      .orderBy("pickup_hour")
)
exporter(q4b, "q4_pourboire_par_heure")

spark.stop()
