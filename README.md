# Dealer Auction Recommendation Engine

The following readme file contains information on the operation of the dealer auction recommendation engine.

## Requirements
* Python 3.8 or higher
* Packages detailed in `requirements.txt` file. Use [Miniconda](https://www.anaconda.com/download/) and the `requirements.txt` file to quickly create the environment (Note that this environment is for a Linux based 64-bit machine)

## About this project
The overall goal of this project is to increase dealer engagement (more bids in an auction) by notifying the correct dealers of auction that they would be most interested in. Instead of notifying all auctions to all dealers, we want to emphasize certain auctions to certain specific dealers. The app outputs a list of dealers that have particiapted in similar auctions to the provided auction in the past. The list is sorted in descending order by similarity.

## Architecture
The project is divided into three main parts:

* The first part gathers bidding data from the BigQuery database and generates the Average Dealer Preference Matrix
* The second part transforms incoming auction data (in the form of a JSON file) into a pandas dataframe
* The final part calculates the distances between the output from the first part and second part and outputs a list of similarties between the new auction and the dealer preferences. The list is already sorted in descending order using the cosine similarity.

## Making it Work

### 1. Setting Up the Environment and Variables
Use the `requirements.txt` and Anaconda/Miniconda to set up your environment. Additionally user-defined variables can be found in the `Constants.py` file. This file contains variables such as:

* The name of the GCP project and data source used to generate the preference matrix.
* The columns to get from AdminApp and the dictionary mapping their rename.
* The variables to scale.
* The Top N number of dealers to return. This controls the number of dealers to return as an output.

### 2. Generating the Dealer Preference Matrix
Run the `Dealer_Pref_Matrix.py` file to generate the dealer preference matrix. The resulting matrix will be exported as a pickle file called `dealer_avg_pref_matrix.pkl`. The script will also generate additional pickle files for later use:

* The trained TF-IDF vectorizer will be exported as `tfidf_vectorizer.pkl`.
* The trained scaler class will be exported as `standard_scaler.pkl`. This will be used later to scale the new incoming auction vector.
* An additional file called `other_features_cols.pkl` will also be generated. This file contains the names of the columns that are not the make and model of the car, i.e. price, inspection scores, car age, etc. This is used later as a check to ensure that the preference matrix and auction vector have the same columns in the same order.
* The trained one-hot encoder will be exported as `one_hot_encoder.pkl`. This is used later to one-hot encode the make and model of the incoming auction vector.

*Please note that the TF-IDF vectorizer and the one-hot encoder should be trained on the same dataset. Otherwise you may run in to the issue that one dataset has a larger variety of car models than the other. This could result in a mismatched number of columns.*

### 3. Running the App
Once the necessary files have been generated and are available for use you are ready to run the app. This can be done by running the `api.py` file. The app will call a function from the `Incoming_Data_Preprocessor.py` script to turn the incoming JSON format data into a pandas dataframe that can be used to calculate similarities.

### 4. Checking Output
The output should be a nested JSON file, with dealer ids as keys and the cosine similarity and cosine distance values, eg: 

```json
{"6f32435c-27d5-4c5e-919c-4ab4hed2e3ff":{"cosine_distances":0.1393672599,"cosine_similarity":0.8606327401}
```

$`Note: Cosine Distance = 1 - Cosine Similarity`$


## Potential Issues

* The columns of the incoming auction may be in a different order than those in the dealer preference matrix. There are several checks to minimize the occurence of this problem, but it may still occur. In this case any output from the code would be invalid and would have to more closely scrutinized.

* A category score shows up in the preference matrix, but not the auction vector. This is due to the fact that, at one point, this category score existed in the auction report, but now no longer does. In that case, the offending column should be dropped from the preference matrix.

## TO DO

* change GCP credentials to service account credentials








