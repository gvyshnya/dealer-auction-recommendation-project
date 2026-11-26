import pandas as pd
from pandas import json_normalize 

import pickle

from sklearn.preprocessing import StandardScaler, OneHotEncoder
from Utilities import incoming_pipeline
from Constants import admin_app_columns, other_variables_to_scale

scaler = pickle.load(open( "standard_scaler.pkl", "rb" ))
one_hot = pickle.load(open( "one_hot_encoder.pkl", "rb" ))
other_features_cols = pickle.load(open("other_features_cols.pkl", "rb"))

def incoming_preprocessor(request) -> pd.DataFrame:

    # normalize file from http request
    norm_json = pd.DataFrame(json_normalize(request, sep = '_'))

    # filter our necessary columns, list is in Constant.py
    incoming_data = pd.DataFrame(norm_json[admin_app_columns])

    # apply incoming_pipeline from Utilities.py
    incoming_data = incoming_pipeline(incoming_data)

    # split categories_score column dictionary into seperate columns
    incoming_data = pd.concat([incoming_data, pd.json_normalize(incoming_data['categories_score'])], axis=1).drop(columns=['categories_score'])

    # transform make and model variable to one hot encoded vector
    auction_vector_dummied = pd.DataFrame(one_hot.transform(incoming_data[['make_model']].values.reshape(-1,1)), columns = one_hot.categories_[0].tolist())

    # combine other variables to one-hot-encoded vector to generate full vector
    auction_vector_other_vars = pd.DataFrame(incoming_data[other_features_cols].values.reshape(1,-1).tolist(), 
                                         columns = other_features_cols)
    
    auction_vector = pd.concat([auction_vector_dummied, auction_vector_other_vars], axis = 1)
    
    # scale other variables 
    auction_vector[other_variables_to_scale] = scaler.transform(auction_vector[other_variables_to_scale])

    return auction_vector
