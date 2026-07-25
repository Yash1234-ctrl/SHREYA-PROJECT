import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report, balanced_accuracy_score, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
import joblib
import xgboost as xgb

BASE_DIR = Path('D:/Shreya Project/Dataset')
OUTPUT_DIR = Path('D:/Shreya Project/models')
OUTPUT_DIR.mkdir(exist_ok=True)


def load_crop_recommendation_data():
    path = BASE_DIR / 'Crop_recommendationV2.csv'
    df = pd.read_csv(path)
    return df


def load_agriculture_data():
    path = BASE_DIR / 'agriculture_dataset.csv'
    df = pd.read_csv(path)
    return df


def preprocess_features(numeric_cols, categorical_cols=None):
    transformers = []
    if numeric_cols:
        transformers.append(('num', Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())]), numeric_cols))
    if categorical_cols:
        transformers.append(('cat', Pipeline([('imputer', SimpleImputer(strategy='constant', fill_value='missing')), ('onehot', OneHotEncoder(handle_unknown='ignore'))]), categorical_cols))
    preprocess = ColumnTransformer(transformers=transformers, remainder='drop')
    return preprocess


def train_classifier(X, y, model_name='random_forest'):
    if model_name == 'random_forest':
        model = RandomForestClassifier(n_estimators=200, random_state=42)
    elif model_name == 'decision_tree':
        model = DecisionTreeClassifier(random_state=42)
    elif model_name == 'xgboost':
        model = xgb.XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42)
    else:
        raise ValueError('Unsupported model_name: ' + model_name)
    model.fit(X, y)
    return model


def save_model(model, name):
    path = OUTPUT_DIR / f'{name}.joblib'
    joblib.dump(model, path)
    print('Saved', path)
    return path


def train_fertilizer_recommendation(df):
    # The dataset contains crop labels, not fertilizer names.
    # Use fertilizer_usage as a regression target for fertilizer quantity prediction instead.
    features = ['N', 'P', 'K', 'ph', 'soil_moisture', 'temperature', 'humidity', 'rainfall']
    X = df[features]
    y = df['fertilizer_usage']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    preprocess = preprocess_features(features, None)
    X_train_pre = preprocess.fit_transform(X_train)
    X_test_pre = preprocess.transform(X_test)
    model = xgb.XGBRegressor(random_state=42, objective='reg:squarederror')
    model.fit(X_train_pre, y_train)
    preds = model.predict(X_test_pre)
    print('Fertilizer quantity RMSE:', np.sqrt(mean_squared_error(y_test, preds)))
    print('Fertilizer quantity R2:', r2_score(y_test, preds))
    save_model(Pipeline([('preprocess', preprocess), ('model', model)]), 'fertilizer_quantity_prediction')


def train_crop_recommendation(df):
    features = ['N', 'P', 'K', 'ph', 'temperature', 'humidity', 'rainfall']
    X = df[features]
    y = df['label']
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded)
    preprocess = preprocess_features(features, None)
    X_train_pre = preprocess.fit_transform(X_train)
    X_test_pre = preprocess.transform(X_test)
    models = {
        'random_forest': RandomForestClassifier(n_estimators=200, random_state=42),
        'decision_tree': DecisionTreeClassifier(random_state=42),
        'xgboost': xgb.XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42)
    }
    for name, model in models.items():
        model.fit(X_train_pre, y_train)
        preds = model.predict(X_test_pre)
        print(f'Crop recommendation {name} accuracy:', accuracy_score(y_test, preds))
        print(classification_report(y_test, preds, target_names=label_encoder.classes_))
        save_model(Pipeline([('preprocess', preprocess), ('model', model)]), f'crop_recommendation_{name}')
    save_model(label_encoder, 'crop_recommendation_label_encoder')


def train_soil_health_classification(df):
    features = ['High_Resolution_RGB', 'Multispectral_Images', 'Thermal_Images', 'Temporal_Images', 'Spatial_Resolution', 'GPS_Coordinates', 'Field_Boundaries', 'Elevation_Data', 'Canopy_Coverage', 'NDVI', 'SAVI', 'Chlorophyll_Content', 'Leaf_Area_Index', 'Crop_Stress_Indicator', 'Temperature', 'Humidity', 'Rainfall', 'Wind_Speed', 'Soil_Moisture', 'Soil_pH', 'Organic_Matter', 'Pest_Hotspots', 'Weed_Coverage', 'Pest_Damage', 'Crop_Growth_Stage', 'Expected_Yield', 'Water_Flow', 'Drainage_Features', 'Crop_Type']
    poor = df[df['Crop_Health_Label'] == 0]
    healthy = df[df['Crop_Health_Label'] == 1]
    if len(healthy) > len(poor):
        healthy = healthy.sample(n=len(poor), random_state=42)
    df_balanced = pd.concat([poor, healthy]).sample(frac=1, random_state=42)
    X = df_balanced[features]
    y = df_balanced['Crop_Health_Label']
    numeric_cols = [col for col in features if col != 'Crop_Type']
    categorical_cols = ['Crop_Type']
    preprocess = ColumnTransformer([
        ('num', Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())]), numeric_cols),
        ('cat', Pipeline([('imputer', SimpleImputer(strategy='constant', fill_value='missing')), ('onehot', OneHotEncoder(handle_unknown='ignore'))]), categorical_cols)
    ], remainder='drop')
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    X_train_pre = preprocess.fit_transform(X_train)
    X_test_pre = preprocess.transform(X_test)
    model = RandomForestClassifier(n_estimators=150, max_depth=15, class_weight='balanced', n_jobs=-1, random_state=42)
    model.fit(X_train_pre, y_train)
    preds = model.predict(X_test_pre)
    print('Soil health accuracy:', accuracy_score(y_test, preds))
    print('Soil health balanced accuracy:', balanced_accuracy_score(y_test, preds))
    print(classification_report(y_test, preds, target_names=['poor', 'healthy']))
    save_model(Pipeline([('preprocess', preprocess), ('model', model)]), 'soil_health_classification_balanced')


def train_fertilizer_quantity_regression():
    path = BASE_DIR / 'Fertilizer.csv'
    df = pd.read_csv(path)
    target = 'Required fertilizer quantity'
    if target not in df.columns:
        print('Target not found in Fertilizer.csv')
        return
    # Use available population / state data as features for regression.
    numeric_cols = ['TotalPopulation', 'TotalPopulationUrban', 'TotalPopulationRural', 'LandArea', 'NumberOfHouseholds']
    X = df[numeric_cols].fillna(0)
    y = df[target].fillna(0)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    preprocess = preprocess_features(numeric_cols, None)
    X_train_pre = preprocess.fit_transform(X_train)
    X_test_pre = preprocess.transform(X_test)
    model = xgb.XGBRegressor(random_state=42, objective='reg:squarederror')
    model.fit(X_train_pre, y_train)
    preds = model.predict(X_test_pre)
    print('Fertilizer quantity from Fertilizer.csv RMSE:', np.sqrt(mean_squared_error(y_test, preds)))
    save_model(Pipeline([('preprocess', preprocess), ('model', model)]), 'fertilizer_quantity_fertilizer_csv')


if __name__ == '__main__':
    crop_df = load_crop_recommendation_data()
    agriculture_df = load_agriculture_data()
    print('Training crop recommendation models...')
    train_crop_recommendation(crop_df)
    print('Skipping fertilizer quantity regression model because the previous regression was not reliable.')
    print('Training soil health classification model with balanced sampling...')
    train_soil_health_classification(agriculture_df)
    print('Fertilizer quantity regression from Fertilizer.csv remains available in the script but is disabled by default.')
