import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.decomposition import PCA
from sklearn.feature_selection import RFE
from sklearn.ensemble import RandomForestClassifier

def handle_missing_values(df, strategy='median'):
    '''
    Imputes missing values in the dataframe using the specified strategy.
    
    Parameters:
    -----------
    df : pandas DataFrame
        The input dataset.
    strategy : str
        Strategy for SimpleImputer ('mean', 'median', 'most_frequent', 'constant').
        
    Returns:
    --------
    df_imputed : pandas DataFrame
        Dataframe with missing values imputed.
    '''
    imputer = SimpleImputer(strategy=strategy)
    df_imputed = pd.DataFrame(imputer.fit_transform(df), columns=df.columns)
    return df_imputed

def scale_features(X_train, X_test):
    '''
    Scales features using StandardScaler, fitting only on the training set to prevent data leakage.
    
    Parameters:
    -----------
    X_train : pandas DataFrame or numpy array
        Training features.
    X_test : pandas DataFrame or numpy array
        Testing features.
        
    Returns:
    --------
    X_train_scaled : numpy array
    X_test_scaled : numpy array
    scaler : fitted StandardScaler object
    '''
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    # Important: transform only on test to avoid data leakage
    X_test_scaled = scaler.transform(X_test)
    
    return X_train_scaled, X_test_scaled, scaler


def perform_feature_selection(X_train, y_train, X_test, method='pca', n_components=10):
    '''
    Performs feature selection/dimensionality reduction.
    
    Parameters:
    -----------
    X_train, y_train: Training data
    X_test: Testing data
    method : str
        'pca' for Principal Component Analysis or 'rfe' for Recursive Feature Elimination.
    n_components : int
        Number of features/components to keep.
        
    Returns:
    --------
    X_train_reduced, X_test_reduced, selector_model
    '''
    if method.lower() == 'pca':
        selector = PCA(n_components=n_components)
        X_train_reduced = selector.fit_transform(X_train)
        X_test_reduced = selector.transform(X_test)
    elif method.lower() == 'rfe':
        base_model = RandomForestClassifier(n_estimators=50, random_state=42)
        selector = RFE(estimator=base_model, n_features_to_select=n_components)
        X_train_reduced = selector.fit_transform(X_train, y_train)
        X_test_reduced = selector.transform(X_test)
    else:
        raise ValueError('Method must be pca or rfe')
        
    return X_train_reduced, X_test_reduced, selector
