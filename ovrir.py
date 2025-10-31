import pandas as pd
df = pd.read_csv("news_dataset.csv")
print(df.head())
print("Nombre total d’articles collectés :", len(df))
