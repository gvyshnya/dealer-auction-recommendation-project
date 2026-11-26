# Top number of dealers to return as output
top_n = 150

# define GCP projects to get auction data
GCP_PROJECT_NAME = 'abc-bi-prod'
DATA_PROJECT_NAME = 'abc-bi-prod'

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
