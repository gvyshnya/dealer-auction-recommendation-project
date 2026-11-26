from google.cloud import bigquery
import pydata_google_auth
from google.oauth2 import service_account

import pandas as pd
import numpy as  np
import re
import pdpipe as pdp


from dateutil.relativedelta import relativedelta
from datetime import datetime

from enum import Enum
from typing import List, Dict

from Constants import admin_app_col_rename


# define country class
class Country(Enum):
  ARGENTINA = "'AR'"
  CHILE = "'CL'"
  COLOMBIA= "'CO'"
  MEXICO = "'MX'"
  LATAM = "'AR', 'CL', 'CO', 'MX'"
  INDONESIA = "'ID'"
  POLAND = "'PL'"
  NIGERIA = "'NG'"


# credentials for access to BQ
# credentials = service_account.Credentials.from_service_account_file(
#     key_path,
#     scopes=["https://www.googleapis.com/auth/cloud-platform"],
# )

# define function to read data from GCP data warehouse
def get_auctions_recos_dataset(country: Country, dataset_project: str, days_ago: int = 180) -> pd.DataFrame:
  credentials = pydata_google_auth.get_user_credentials(['https://www.googleapis.com/auth/cloud-platform'],)
  sql_query = f"""SELECT auction_id, auction_type, flow, pre_autobid_possible, auction_start_date, 
                   auction_start_price, make, model, trim, transmission, year, auction_number_of_comments, auction_number_of_damages,
                   categories_score, dealer_id, bid_id, winner_dealer_id, auction_status FROM `{dataset_project}.semantics_central.Bids` b
INNER JOIN `{dataset_project}.semantics_central.Auctions` a USING (auction_id, country_id)
WHERE a.deleted_at IS NULL AND b.deleted_at IS NULL
AND DATE_DIFF(CURRENT_DATE(), DATE(auction_created_date), DAY) <= {days_ago}
AND a.country_id IN ({country.value})"""
  return bigquery.Client(project=dataset_project, credentials=credentials).query(sql_query).to_dataframe()


#turn categories score to dict for pipeline
def categories_to_single_dict(list_of_dicts: List[Dict[str, float]]) -> Dict[str, float]:
  return {f"score_{score_dict['id']}": score_dict['score'] for score_dict in list_of_dicts}

# create pipeline to clean data
top = 500 * pow(10, 3)
step = 20 * pow(10, 3)

pipeline = pdp.ApplyByCols(['make', 'model', 'trim', 'transmission', 'auction_type', 'flow'], lambda str_val: str_val.upper())
pipeline += pdp.ApplyByCols(['make', 'model'], lambda col: col.replace(' ', ''))
pipeline += pdp.ApplyByCols(['make', 'model'], lambda col: re.sub('[^A-Z0-9]', '', col))
pipeline += pdp.ValDrop(['deleted', 'cancelled'], columns='auction_status')
pipeline += pdp.ApplyToRows(lambda row: relativedelta(row['auction_start_date'], datetime(row['year'], 1, 1)).years + 1, colname="car_age")
pipeline += pdp.ApplyByCols(['categories_score'], pd.io.json.loads)
pipeline += pdp.ApplyByCols(['categories_score'], categories_to_single_dict)
pipeline += pdp.ApplyToRows(lambda row: row['make'] + '_' + row['model'], colname = "make_model")


# pipeline for incoming auction JSON data 
incoming_pipeline = pdp.ColRename(admin_app_col_rename)
incoming_pipeline += pdp.ApplyByCols(['make', 'model', 'trim'], lambda str_val: str_val.upper())
incoming_pipeline += pdp.ApplyByCols(['make', 'model'], lambda col: col.replace(' ', ''))
incoming_pipeline += pdp.ApplyByCols(['make', 'model'], lambda col: re.sub('[^A-Z0-9]', '', col))
incoming_pipeline += pdp.ValDrop(['deleted', 'cancelled'], columns='auction_status')
incoming_pipeline += pdp.ApplyToRows(lambda row: len(row['inspection_damages']), colname = "auction_number_of_damages")
incoming_pipeline += pdp.ApplyToRows(lambda row: datetime.fromtimestamp(row['start'] / 1000), colname = 'auction_start_date')
incoming_pipeline += pdp.ApplyToRows(lambda row: relativedelta(row['auction_start_date'], datetime(row['year'], 1, 1)).years + 1, colname="car_age")
incoming_pipeline += pdp.ApplyToRows(lambda row: row['make'] + '_' + row['model'], colname = "make_model")
incoming_pipeline += pdp.ApplyByCols(['categories_score'], categories_to_single_dict)


