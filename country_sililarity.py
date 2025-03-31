import pandas as pd
import numpy as np
from glob import glob
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt

# Parameters
DATA_PATH = "/dataSSD/iGLAD/2023/Processed_csv/"
MAX_PARTICIPANTS = 5

def flatten_cases(data_path=DATA_PATH, max_participants=MAX_PARTICIPANTS):
    all_case_rows = []
    accident_paths = glob(f"{data_path}*_ACCIDENT_OG.csv")
    case_ids = pd.read_excel(f"/dataSSD/iGLAD/2023/Case_IDs.xlsx", header=None)

    for case_ID in case_ids:
        try:
            accident = pd.read_csv(f"{data_path}{case_ID}_ACCIDENT_OG.csv")
            participant = pd.read_csv(f"{data_path}{case_ID}_PARTICIPANT_OG.csv")

            if accident.empty or participant.empty:
                continue

            accident_row = accident.iloc[0]
            row = {
                "caseID": case_ID,
                "Country": accident_row.get("Country"),
                "Accident description": accident_row.get("Accident description"),
                "GPS latitude": accident_row.get("GPS latitude"),
                "GPS longitude": accident_row.get("GPS longitude"),
                "Collision type": accident_row.get("Collision type"),
                "Accident type": accident_row.get("Accident type"),
                "Road type": accident_row.get("Road type"),
                "Road surface": accident_row.get("Road surface"),
                "Road condition": accident_row.get("Road condition"),
                "Light condition": accident_row.get("Light condition"),
                "Weather 1&2": accident_row.get("Weather 1&2"),
            }

            for i, (_, p_row) in enumerate(participant.iterrows()):
                if i >= max_participants:
                    break
                prefix = f"P{i+1}_"
                row.update({
                    f"{prefix}Participant type": p_row.get("Participant type"),
                    f"{prefix}Vehicle mass": p_row.get("Vehicle mass"),
                    f"{prefix}Vehicle make": p_row.get("Vehicle make"),
                    f"{prefix}Vehicle model": p_row.get("Vehicle model"),
                    f"{prefix}ACCTYPEA": p_row.get("ACCTYPEA"),
                    f"{prefix}ACCTYPEB": p_row.get("ACCTYPEB"),
                    f"{prefix}collision_speed": p_row.get("Primary collision - collision speed"),
                    f"{prefix}mean_decel": p_row.get("Primary collision - mean deceleration"),
                    f"{prefix}decel_distance": p_row.get("Primary collision - deceleration distance"),
                    f"{prefix}driving_speed": p_row.get("Primary collision - driving speed"),
                    f"{prefix}opponent": p_row.get("Primary collision - opponent"),
                    f"{prefix}participant_number": p_row.get("Participant number"),
                })

            row["num_participants"] = len(participant)
            all_case_rows.append(row)

        except Exception as e:
            print(f"Error processing case {case_ID}: {e}")
    
    return pd.DataFrame(all_case_rows)


def preprocess_wide_case_data(df):
    text_cols = ["Accident description"] + [col for col in df.columns if "Vehicle model" in col]
    categorical_cols = ["Country", "Collision type", "Accident type", "Road type", "Road surface",
                        "Road condition", "Light condition", "Weather 1&2"] + \
                       [col for col in df.columns if any(x in col for x in [
                           "Participant type", "Vehicle make", "ACCTYPEA", "ACCTYPEB", "opponent"
                       ])]
    numeric_cols = [col for col in df.columns if col not in text_cols + categorical_cols + ["caseID", "num_participants"] and df[col].dtype != object]

    # TF-IDF for text fields
    tfidf_vectors = []
    tfidf_feature_names = []
    for col in text_cols:
        tfidf = TfidfVectorizer(max_features=50)
        vecs = tfidf.fit_transform(df[col])
        tfidf_vectors.append(vecs.toarray())
        tfidf_feature_names.extend([f"{col}_tfidf_{i}" for i in range(vecs.shape[1])])
    tfidf_array = np.hstack(tfidf_vectors) if tfidf_vectors else np.empty((len(df), 0))

    # Preprocess structured data
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_cols),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse=False), categorical_cols),
        ],
        remainder='drop'
    )

    X_structured = preprocessor.fit_transform(df)
    X_combined = np.hstack([X_structured, tfidf_array])
    return X_combined, df


def compute_case_similarity_matrix(df):
    X, df_proc = preprocess_wide_case_data(df)
    sim_matrix = cosine_similarity(X)
    return sim_matrix, df_proc


def country_similarity_summary(sim_matrix, df_proc):
    results = []
    for country in df_proc["Country"].unique():
        idxs = df_proc[df_proc["Country"] == country].index
        if len(idxs) < 2:
            continue
        sims = sim_matrix[np.ix_(idxs, idxs)]
        upper_tri = sims[np.triu_indices_from(sims, k=1)]
        results.append({
            "Country": country,
            "Mean Similarity": np.mean(upper_tri),
            "Std Similarity": np.std(upper_tri),
            "Num Cases": len(idxs)
        })
    return pd.DataFrame(results)

def plot_country_similarities(summary_df, sort_by="Mean Similarity"):
    summary_df_sorted = summary_df.sort_values(by=sort_by, ascending=False)

    plt.figure(figsize=(12, 6))
    plt.bar(summary_df_sorted["Country"], summary_df_sorted["Mean Similarity"], yerr=summary_df_sorted["Std Similarity"], capsize=4)
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Mean Similarity (Cosine)")
    plt.title("Intra-Country Accident Case Similarity")
    plt.tight_layout()
    plt.grid(axis='y', linestyle='--', alpha=0.6)
    plt.show()

if __name__ == "__main__":
    print("Flattening and loading data...")
    df_wide = flatten_cases()

    print("Computing similarity matrix...")
    sim_matrix, df_proc = compute_case_similarity_matrix(df_wide)

    print("Summarizing similarity by country...")
    summary_df = country_similarity_summary(sim_matrix, df_proc)

    print("\n📊 Similarity Summary:")
    print(summary_df.sort_values("Mean Similarity", ascending=False))
    #
    #plot_country_similarities(summary_df)

    # Optional: save
    # summary_df.to_csv("country_similarity_summary.csv", index=False)
