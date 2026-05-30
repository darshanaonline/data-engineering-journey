import duckdb
import os

con = duckdb.connect()

files = os.listdir('olist/data')
for f in sorted(files):
    if f.endswith('.csv'):
        rel = f.replace('.csv','').replace('olist_','').replace('_dataset','')
        result = con.execute(f"SELECT * FROM read_csv_auto('olist/data/{f}') LIMIT 0").description
        cols = [row[0] for row in result]
        print(f'--- {rel} ---')
        print(cols)
        print()