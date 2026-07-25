import pandas as pd
from pathlib import Path
base = Path('D:/Shreya Project/Dataset')

def inspect_soil():
    ada = pd.read_csv(base / 'agriculture_dataset.csv')
    print('agriculture_dataset.csv shape', ada.shape)
    print('Crop_Health_Label counts')
    print(ada['Crop_Health_Label'].value_counts())
    print('Null counts')
    print(ada[['Soil_pH','Soil_Moisture','Temperature','Humidity','Rainfall']].isna().sum())
    print('Describe')
    print(ada[['Soil_pH','Soil_Moisture','Temperature','Humidity','Rainfall']].describe())
    print('Correlation with label:')
    print(ada[['Crop_Health_Label','Soil_pH','Soil_Moisture','Temperature','Humidity','Rainfall']].corr()['Crop_Health_Label'].sort_values())


def inspect_fert():
    ff = pd.read_csv(base / 'Fertilizer.csv')
    print('\nFertilizer.csv shape', ff.shape)
    print('Required fertilizer quantity nulls', ff['Required fertilizer quantity'].isna().sum())
    print('Required fertilizer quantity unique', ff['Required fertilizer quantity'].nunique())
    print('Required fertilizer quantity describe')
    print(ff['Required fertilizer quantity'].describe())
    print('Fertilizer counts')
    print(ff['Name of the fertilizer used'].value_counts())
    print('Sample head')
    print(ff[['Name of the fertilizer used','Required fertilizer quantity','Available fertilizer quantity']].head(10).to_string(index=False))

if __name__ == '__main__':
    inspect_soil()
    inspect_fert()
