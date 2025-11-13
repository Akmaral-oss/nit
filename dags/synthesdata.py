import pandas as pd
import numpy as np
from sdv.metadata import SingleTableMetadata
from sdv.single_table import GaussianCopulaSynthesizer
from sklearn.preprocessing import LabelEncoder


df = pd.read_csv("data\CKS.csv", sep=";")

print(df.columns)
dependent_columns = [
    'FULL_KATO_NAME', 'KATO_2_NAME', 'KATO_2',
    'KATO_4_NAME', 'KATO_4', 'KATO_42', 'count_iin'
]
df_model = df.drop(columns=dependent_columns, errors='ignore')

categorical_columns = df_model.select_dtypes(include='object').columns.tolist()
encoders = {}
for col in categorical_columns:
    encoder = LabelEncoder()
    df_model[col] = encoder.fit_transform(df_model[col].astype(str))
    encoders[col] = encoder

metadata = SingleTableMetadata()
metadata.detect_from_dataframe(df_model)

model = GaussianCopulaSynthesizer(metadata)
model.fit(df_model)

synthetic = model.sample(10000)

for col, encoder in encoders.items():
    synthetic[col] = encoder.inverse_transform(synthetic[col].astype(int))

synthetic['KATO_4'] = np.random.choice(df['KATO_4'].unique(), size=len(synthetic))
synthetic['KATO_42'] = synthetic['KATO_4']
synthetic['KATO_2'] = synthetic['KATO_4'].astype(str).str[:4]
synthetic['count_iin'] = np.clip(
    np.random.normal(loc=3, scale=1.5, size=len(synthetic)).astype(int), 1, 15
)

kato_df = df[['KATO_2', 'KATO_2_NAME', 'KATO_4', 'KATO_4_NAME', 'FULL_KATO_NAME']].drop_duplicates()

synthetic = synthetic.merge(kato_df, on='KATO_4', how='left')

synthetic.to_csv("data\cks_synthetic.csv", index=False, sep=";")

print("DONE")
