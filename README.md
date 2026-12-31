# Big Data Sales Analytics System (ADBMS Project)

Analytics on the Olist Brazilian E-Commerce dataset using Apache Spark (PySpark), SQLite and Streamlit.

**Team:** Menka Hotwani, Khushi Batheja, Zunaira Khokar

## Pipeline
CSV files -> PySpark (clean, join, Spark SQL, RFM) -> Parquet -> SQLite -> Streamlit dashboard

## Features
- Cleaning and joining 9 related tables
- Yearly and monthly revenue, top categories, repeat buyers, cohort analysis
- RFM customer segmentation (4 segments)
- Scalability test at 1x, 10x and 25x data size
- 6-page Streamlit dashboard with a read-only SQL Explorer

## Requirements
Python, Java 17, and the libraries in requirements.txt.
On Windows, Spark also needs winutils.exe and hadoop.dll in your Hadoop bin folder.

## How to run
1. Download the dataset from Kaggle: "Brazilian E-Commerce Public Dataset by Olist" and put the 9 CSV files in a `data/` folder.
2. `pip install -r requirements.txt`
3. Run `project.ipynb` from top to bottom. It creates the `parquet/` folder and `olist_analytics.db`.
4. Start the dashboard: `streamlit run app.py`

## Results
Raw CSV 135.06 MB -> Parquet 60.33 MB (55.3% smaller). SQLite database: 34.03 MB.
See the `charts/` folder for the 9 charts.

## Note
Spark runs in local mode on one machine. A multi-node HDFS/YARN cluster was not deployed.
The 10x and 25x data sizes are synthetic copies used only for the speed test.