# ML Methodology

## Where ML is used in the running application

After real Sentinel-2 analysis, each significant water-loss polygon is rasterized back to the scene grid. Mean T1/T2 band values and derived indices form the feature vector, which is passed to the loaded Random Forest artifact through `app.services.ml.predict`. The predicted land-use class and confidence produce a transparent candidate score; the class, confidence, features and model version are stored in `land_use_predictions` and `encroachment_candidates`. When no trained/experimental artifact exists the pipeline still records a candidate but labels it `untrained-heuristic` with zero confidence. Candidates always remain `pending` until an officer reviews them.

## Purpose

Classify areas that were historically lake water but are no longer water, to identify possible land-use conversion. Outputs are **candidate** land-use changes, never confirmed illegal encroachment.

## Features

Available Sentinel-2 bands (Blue, Green, Red, NIR, SWIR1, SWIR2) and derived indices (MNDWI, NDVI, NDBI, bare-soil index), plus temporal versions of the key indices at T1 and T2 where available. Missing values are handled via zero-filling at inference and explicit validation during training.

## Classes

water, builtup, vegetation, baresoil, other/uncertain.

## Model

Random Forest classifier with balanced class weights. Training uses a stratified train/test split.

## Training data and honesty

- Training samples are loaded from a labeled CSV with feature columns and a `label` column (`ML_TRAINING_DATA` env var or `data_path` on `/ml/train`).
- With no valid labeled Karnataka dataset, `/ml/train` returns `no_labeled_data` and the model remains **untrained**.
- `ml/data/example_training_samples.csv` is **synthetic example data for software testing only**. Training on it marks the model **experimental**, never operational.
- No claim is made that the model is trained on verified Karnataka encroachment cases.

## Evaluation

Reports precision, recall and F1 per class and a confusion matrix. Accuracy is reported alongside, never alone. See `ml/evaluation/evaluate.py`.

## Candidate scoring

Changed pixels inside the historical water extent are prioritized when T2 water is absent, the predicted class is built-up, confidence is sufficient, and observation quality is acceptable. The candidate score is a transparent weighted rule combining model confidence and class priority. NDBI is a screening feature only.

## Officer feedback

Officer decisions are stored in `officer_reviews`, separate from `land_use_predictions` and `encroachment_candidates`. Reviewed labels can be exported later to build future training data.

## Mermaid data flow

```mermaid
flowchart LR
  B[bands + indices T1/T2] --> F[feature vector]
  F --> RF[Random Forest]
  RF --> C[class + confidence]
  C --> S[transparent candidate score]
  S --> R[officer review]
  R --> T[future training data]
```
