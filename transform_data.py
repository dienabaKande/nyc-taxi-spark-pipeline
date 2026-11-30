from pyspark.sql import SparkSession
from pyspark.sql.functions import col, hour, dayofweek, count

spark = SparkSession.builder.master("local[*]").appName("transform_data").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("data/clean/yellow_2025-01")

# Ajout de colonnes : heure et jour de la semaine du depart
df = (
    df.withColumn("pickup_hour", hour(col("tpep_pickup_datetime")))
      .withColumn("pickup_dow", dayofweek(col("tpep_pickup_datetime")))
)

# Question 1 : nombre de courses par heure
print("Courses par heure :")
q1_hour = (
    df.groupBy("pickup_hour")
      .agg(count("*").alias("nb_courses"))
      .orderBy("pickup_hour")
)
q1_hour.show(24)

# Question 1 : nombre de courses par jour de la semaine
print("Courses par jour (1 = dimanche, 2 = lundi, ... 7 = samedi) :")
q1_day = (
    df.groupBy("pickup_dow")
      .agg(count("*").alias("nb_courses"))
      .orderBy("pickup_dow")
)
q1_day.show()

spark.stop()
