import numpy as np
import pandas as pd
import pdpipe as pdp

import pydata_google_auth
from google.cloud import bigquery

import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

from Utilities import get_auctions_recos_dataset, Country, pipeline
from Constants import GCP_PROJECT_NAME, DATA_PROJECT_NAME, other_variables_to_scale 

def get_dealer_bids(country_code: str, gcp_project_name: str ):
    auctions_query = get_auctions_recos_dataset(country_code, dataset_project = gcp_project_name)
    auctions_query_filtered = auctions_query.copy()
    
    auctions_query_piped = pipeline(auctions_query_filtered).reset_index(drop=True)
    auctions_query_piped = pd.concat([auctions_query_piped, pd.json_normalize(auctions_query_piped['categories_score'])], axis=1).drop(columns=['categories_score'])
    
    score_columns = [col for col in auctions_query_piped if col.startswith('score_')]

    auctions_pipeline = pdp.RowDrop([np.isnan], columns=score_columns)
    auctions = auctions_pipeline(auctions_query_piped.copy()).drop_duplicates().reset_index(drop=True)

    bids = auctions.sort_values(['dealer_id', 'auction_id', 'auction_start_date']).drop_duplicates(subset=['dealer_id', 'auction_id'])

    return bids

dealer_bids = get_dealer_bids(Country.INDONESIA, GCP_PROJECT_NAME)
print('Data loaded')

def generate_matrix(data: pd.DataFrame):
    # select necessary columns and turn to document structure
    dealer_cars = data[['dealer_id', 'auction_id', 'make_model']]
    dealer_cars = dealer_cars.groupby('dealer_id')['make_model'].apply(lambda x: " ".join(x)).reset_index(name='make_model')

    # generate TF-IDF Vectorizer
    tv = TfidfVectorizer(lowercase=False)
    train_tv = tv.fit_transform(dealer_cars['make_model'])

    # save TF-IDF Vectorizer to pickle file
    with open('tfidf_vectorizer.pkl', 'wb') as f:
        pickle.dump(tv, f)

    # turn np array to dataframe for merging later
    df = pd.DataFrame(train_tv.toarray(), columns=tv.get_feature_names(), index=dealer_cars['dealer_id'])

    # isolate score columns and numeric columns
    score_columns = [i for i in data.columns[data.columns.str.contains('score_')].values]
    other_columns = ['dealer_id']
    other_columns.extend(other_variables_to_scale)
    other_columns.extend(score_columns)

    # get average of other numeric columns
    other_features = data[other_columns].copy()
    other_features_avg = other_features.groupby('dealer_id').mean()

    # generate standard scaler for numeric variables
    scaler = StandardScaler()
    other_features_avg[other_variables_to_scale] = scaler.fit_transform(other_features_avg[other_variables_to_scale])
    dealer_avg_pref = pd.merge(df, other_features_avg, left_index=True, right_index=True)

    # save standard scaler to pickle file
    with open('standard_scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)

    # save other features columns to pickle file
    with open('other_features_cols.pkl', 'wb') as f:
        pickle.dump(list(other_features_avg.columns), f)

    return dealer_avg_pref

dealer_pref_matrix = generate_matrix(dealer_bids)
dealer_pref_matrix.to_pickle("./dealer_avg_pref_matrix.pkl")
print('Dealer Matrix created')

# generate one hot encoder on dataset to transofrom auctions later
def one_hot_encoder(data: pd.DataFrame):
    one_hot = OneHotEncoder(handle_unknown = 'ignore', dtype = np.int, sparse=False)
    one_hot.fit(data[['make_model']])

    # save one hot encoder to pickle file
    with open('one_hot_encoder.pkl', 'wb') as f:
        pickle.dump(one_hot, f)

    return one_hot

one_hot = one_hot_encoder(dealer_bids)
print('All files created successfully')
print("Success!")