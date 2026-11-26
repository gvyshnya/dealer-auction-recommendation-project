dev_project="abc-bi-dev"
dev_service_account="bi-dev-dataflow@abc-bi-dev.iam.gserviceaccount.com"

prod_project="abc-bi-prod"
prod_service_account="bi-prod-dataflow@abc-bi-prod.iam.gserviceaccount.com"

TOP_N = "150"
GCP_BUCKET_NAME = "data-science-experiments"
FOLDER_NAME = "dealer_auction_recommendation"
COUNTRY_CODE = ""

pref_matrix_function_name="auction-reco-create-pref-matrix-${COUNTRY_CODE}"
entry_point_pref_matrix="generate_matrix"

incom_data_function_name="auction-reco-predict-similarities-${COUNTRY_CODE}"
entry_point_incom_data="predict"

runtime="python37"
region="europe-west1"


define generate_matrix
	cd cloud-function-pref-matrix && echo "I'm in pref matrix folder" && \
	gcloud functions deploy ${pref_matrix_function_name} --region ${region} \
	--entry-point ${entry_point_pref_matrix} --runtime ${runtime} --trigger-http \
	--allow-unauthenticated --timeout 540 --memory 2048MB \
	--set-env-vars=TOP_N=${TOP_N},GCP_PROJECT_NAME=${dev_project},DATA_PROJECT_NAME=${dev_project},GCP_BUCKET_NAME=${GCP_BUCKET_NAME},FOLDER_NAME=${FOLDER_NAME},COUNTRY_CODE=${COUNTRY_CODE} \
	--service-account ${dev_service_account} --project ${dev_project}; \
	gcloud functions call ${pref_matrix_function_name} --region ${region}
endef

define predict
	cd cloud-function-predict && echo "I'm in predict folder" && \
	gcloud functions deploy ${incom_data_function_name} --region ${region} \
	--entry-point ${entry_point_incom_data} --runtime ${runtime} --trigger-http \
	--allow-unauthenticated --timeout 540 --memory 256MB \
	--set-env-vars=TOP_N=${TOP_N},GCP_PROJECT_NAME=${dev_project},DATA_PROJECT_NAME=${dev_project},GCP_BUCKET_NAME=${GCP_BUCKET_NAME},FOLDER_NAME=${FOLDER_NAME},COUNTRY_CODE=${COUNTRY_CODE} \
	--service-account ${dev_service_account} --project ${dev_project}
endef

both:
	$(call generate_matrix)
	$(call predict)
	
