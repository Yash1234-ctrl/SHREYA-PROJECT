import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb
from sklearn.metrics import classification_report, accuracy_score, balanced_accuracy_score

base = Path('D:/Shreya Project/Dataset')
ada = pd.read_csv(base/'agriculture_dataset.csv')
features = ['High_Resolution_RGB', 'Multispectral_Images', 'Thermal_Images', 'Temporal_Images', 'Spatial_Resolution', 'GPS_Coordinates', 'Field_Boundaries', 'Elevation_Data', 'Canopy_Coverage', 'NDVI', 'SAVI', 'Chlorophyll_Content', 'Leaf_Area_Index', 'Crop_Stress_Indicator', 'Temperature', 'Humidity', 'Rainfall', 'Wind_Speed', 'Soil_Moisture', 'Soil_pH', 'Organic_Matter', 'Pest_Hotspots', 'Weed_Coverage', 'Pest_Damage', 'Crop_Growth_Stage', 'Expected_Yield', 'Water_Flow', 'Drainage_Features', 'Crop_Type']
X = ada[features]
y = ada['Crop_Health_Label']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
num_cols = [c for c in features if c != 'Crop_Type']
cat_cols = ['Crop_Type']
preprocess = ColumnTransformer([
    ('num', Pipeline([('scaler', StandardScaler())]), num_cols),
    ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat_cols)
])
X_train_pre = preprocess.fit_transform(X_train)
X_test_pre = preprocess.transform(X_test)
ratio = (y_train == 0).sum() / (y_train == 1).sum()
print('ratio', ratio)
for name, model in [
    ('rf_balanced', RandomForestClassifier(n_estimators=100, max_depth=12, class_weight='balanced', random_state=42, n_jobs=1)),
    ('xgb', xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_estimators=100, max_depth=6, scale_pos_weight=ratio, random_state=42, n_jobs=8))
]:
    print('\nModel', name)
    model.fit(X_train_pre, y_train)
    preds = model.predict(X_test_pre)
    print('acc', accuracy_score(y_test, preds))
    print('bal_acc', balanced_accuracy_score(y_test, preds))
    print(classification_report(y_test, preds, target_names=['poor','healthy']))
