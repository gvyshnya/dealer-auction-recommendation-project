import os

# define country codes
country_codes = ['AR', 'CL', 'CO', 'MX', 'ID', 'IN', 'PL', 'NG', 'PK']

# Top number of dealers to return as output
top_n = int(os.environ.get("TOP_N"))

# define GCP projects to get auction data
GCP_PROJECT_NAME = os.environ.get("GCP_PROJECT_NAME")
DATA_PROJECT_NAME = os.environ.get("DATA_PROJECT_NAME")
GCP_BUCKET_NAME = os.environ.get("GCP_BUCKET_NAME")
FOLDER_NAME = os.environ.get("FOLDER_NAME")

if os.environ.get('COUNTRY_CODE') not in country_codes:
    raise Exception('Please ensure COUNTRY_CODE environment variable has valid country code')
else:
    COUNTRY_CODE = os.environ.get('COUNTRY_CODE')

# define columns to get from AdminApp
admin_app_columns = ['car_make', 'car_model', 'car_trim', 'car_transmission', 'price',
                                            'type', 'flow', 'status',
                                            'start', 'inspection_damages', 'car_year', 'inspection_categories']

# rename columns from adminapp to match ones from database
admin_app_col_rename = {'car_make': 'make',
                          'car_model': 'model',
                          'car_trim': 'trim',
                          'car_transmission': 'transmission', # note that the value for this still starts with inspection.field.transmissionType.
                          'car_year': 'year',
                          'price': 'auction_start_price',
                          'type': 'auction_type',
                          'status': 'auction_status',
                          'inspection_categories': 'categories_score'}

# variables to scale
other_variables_to_scale = ['auction_start_price', 'auction_number_of_damages', 'car_age']
