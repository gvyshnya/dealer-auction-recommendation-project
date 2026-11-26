# Dependencies
from flask import Flask, request, jsonify
import traceback
import pandas as pd
import numpy as np

import pickle
import json
import gcsfs

from scipy.spatial import distance

from incoming_data_preprocessor import incoming_preprocessor
from constants import (top_n, GCP_PROJECT_NAME, GCP_BUCKET_NAME, FOLDER_NAME, COUNTRY_CODE)

fs = gcsfs.GCSFileSystem(project=GCP_PROJECT_NAME)

# Your API definition
app = Flask(__name__)


@app.route('/predict', methods=['POST'])

def predict(request):

    req_json = request.get_json(force=True)

    auction_vector = incoming_preprocessor(req_json)

    with fs.open(GCP_BUCKET_NAME + '/' + FOLDER_NAME + '/' + COUNTRY_CODE + '_' + 'dealer_avg_pref_matrix.pkl', 'rb') as f:
        dealer_avg_pref = pickle.load(f)

    if len(list(auction_vector.columns)) != len(list(dealer_avg_pref.columns)):
        raise Exception('Number of dimensions are not matching. Make sure both the vector and preference vector have the same number of columns')
    elif list(auction_vector.columns) != list(dealer_avg_pref.columns) :
        raise Exception('Dimensions are not matching. Please check the order of the columns in both the auction vector and the preference matrix')
    else:
        distances = distance.cdist(auction_vector, dealer_avg_pref, 'cosine')

    distances_df = pd.DataFrame({"cosine_distances":[float(x) for x in np.nditer(distances)], "dealer_id": dealer_avg_pref.index})
    distances_df['cosine_similarity'] = 1 - distances_df['cosine_distances']

    distances_df = distances_df.sort_values(['cosine_distances'])[:top_n]
    distances_df = distances_df.set_index('dealer_id')
        
    return distances_df.to_json(orient = 'index')
