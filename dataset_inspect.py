import pandas as pd
from pathlib import Path

base = Path('D:/Shreya Project/Dataset')
files = ['Crop_recommendationV2.csv', 'Fertilizer.csv', 'agriculture_dataset.csv', 'pest_risk_dataset.csv']
for fn in files:
    path = base / fn
    print('\n===', fn, '===')
    df = pd.read_csv(path)
    print('shape', df.shape)
    print('columns', list(df.columns))
    for col in ['label', 'fertilizer_usage', 'Name of the fertilizer used', 'Required fertilizer quantity', 'Crop_Health_Label', 'Crop_Type', 'soil_pH', 'Soil_pH', 'Soil_Moisture', 'Crop']:
        if col in df.columns:
            print('  sample', col, df[col].head(5).tolist())
            if df[col].dtype == object or df[col].nunique() < 30:
                print('  unique count', col, df[col].nunique(), 'values:', df[col].dropna().unique()[:20])
    if 'label' in df.columns:
        print('  label counts', df['label'].value_counts().head(30).to_dict())
    if 'Name of the fertilizer used' in df.columns:
        print('  fertilizer names', df['Name of the fertilizer used'].value_counts().head(30).to_dict())
    if 'Crop_Health_Label' in df.columns:
        print('  Crop_Health_Label counts', df['Crop_Health_Label'].value_counts().to_dict())
    print('---')
