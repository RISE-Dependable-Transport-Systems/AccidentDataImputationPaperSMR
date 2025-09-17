import pandas as pd
import numpy as np
from glob import glob
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
from sklearn.manifold import TSNE
from sklearn.decomposition import PCA
import seaborn as sns


# Parameters
DATA_PATH = "/dataSSD/iGLAD/2023/Processed_csv_unconverted/"
MAX_PARTICIPANTS = 5


def flatten_cases(data_path=DATA_PATH, max_participants=MAX_PARTICIPANTS):
    all_case_rows = []
    case_ids = pd.read_excel(f"/dataSSD/iGLAD/2023/Case_IDs.xlsx", header=None)
    case_ids = case_ids[0].astype(str).tolist()

    for case_ID in case_ids:
        try:
            accident = pd.read_csv(f"{data_path}{case_ID}_ACCIDENT_OG.csv")
            participant = pd.read_csv(f"{data_path}{case_ID}_PARTICIPANT_OG.csv")

            if accident.empty or participant.empty:
                continue

            accident_row = accident.iloc[0]
            row = {
                "CASENR": case_ID,
                "COUNTRY": accident_row.get("COUNTRY"),
                "Accident description": accident_row.get("ACCDESC"),
                "GPS latitude": accident_row.get("GPSLAT"),
                "GPS longitude": accident_row.get("GPSLONG"),
                "Collision type": accident_row.get("COLLTYPE"),
                "Accident type": accident_row.get("ACCTYPE"),
                "Road type": accident_row.get("ROADTYPE"),
                "Road surface": accident_row.get("ROADSURF"),
                "Road conditions": accident_row.get("ROADCOND"),
                "Light conditions": accident_row.get("LIGHTCON"),
                "WEATHER1": accident_row.get("WEATHER1"),
                "WEATHER2": accident_row.get("WEATHER2"),
            }

            for i, (_, p_row) in enumerate(participant.iterrows()):
                if i >= max_participants:
                    break
                prefix = f"P{i+1}_"
                row.update({
                    f"{prefix}Participant type": p_row.get("PARTTYPE"),
                    f"{prefix}Vehicle mass": p_row.get("VEHMASS"),
                    f"{prefix}Vehicle make": p_row.get("VEHMAKE"),
                    f"{prefix}Vehicle model": p_row.get("MODEL"),
                    f"{prefix}ACCTYPEA": p_row.get("ACCTYPEA"),
                    f"{prefix}ACCTYPEB": p_row.get("ACCTYPEB"),
                    f"{prefix}Primary collision - collision speed": p_row.get("COLSPEED1"),
                    f"{prefix}Primary collision - mean deceleration": p_row.get("DECEL1"),
                    f"{prefix}Primary collision - deceleration distance": p_row.get("DECDIST1"),
                    f"{prefix}Primary collision - driving speed": p_row.get("INISPEED1"),
                    f"{prefix}Primary collision - opponent": p_row.get("OPPON1"),
                    f"{prefix}Participant number": p_row.get("PARTNR"),
                })

            row["num_participants"] = len(participant)
            all_case_rows.append(row)

        except Exception as e:
            print(f"Error processing case {case_ID}: {e}")
    
    return pd.DataFrame(all_case_rows)


def preprocess_wide_case_data(df):
    text_cols = ["Accident description"] + [col for col in df.columns if "Vehicle model" in col]

    categorical_cols = ["COUNTRY", "Collision type", "Accident type", "Road type", "Road surface",
                        "Road conditions", "Light conditions", "WEATHER1", "WEATHER2"] + \
                       [col for col in df.columns if any(x in col for x in [
                           "Participant type", "Vehicle make", "ACCTYPEA", "ACCTYPEB", "Primary collision - opponent"
                       ])]

    numeric_cols = [col for col in df.columns if col not in text_cols + categorical_cols + ["CASENR", "num_participants"]
                    and pd.api.types.is_numeric_dtype(df[col])]

    # Fill and cast
    df[text_cols] = df[text_cols].fillna("not_applicable").astype(str)
    df[categorical_cols] = df[categorical_cols].fillna("not_applicable").astype(str)
    df[numeric_cols] = df[numeric_cols].fillna(0)

    # TF-IDF
    tfidf_vectors = []
    for col in text_cols:
        tfidf = TfidfVectorizer(max_features=50)
        vecs = tfidf.fit_transform(df[col])
        tfidf_vectors.append(vecs.toarray())

    tfidf_array = np.hstack(tfidf_vectors) if tfidf_vectors else np.empty((len(df), 0))

    # One-hot + scale
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_cols),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_cols),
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
    df_proc["Country"] = df_proc["COUNTRY"]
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
    plt.bar(summary_df_sorted["Country"], summary_df_sorted["Mean Similarity"],
            yerr=summary_df_sorted["Std Similarity"], capsize=4)
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Mean Similarity (Cosine)")
    plt.title("Intra-Country Accident Case Similarity")
    plt.tight_layout()
    plt.grid(axis='y', linestyle='--', alpha=0.6)
    plt.show()

def save_case_cluster_plot(X, df_proc, method="tsne", filename="case_clusters.png"):
    # Reduce dimensions
    if method == "tsne":
        reducer = TSNE(n_components=2, perplexity=30, random_state=42, init='random')
    elif method == "pca":
        reducer = PCA(n_components=2, random_state=42)
    else:
        raise ValueError("Unsupported method. Use 'tsne' or 'pca'.")

    print(f"🔍 Reducing to 2D with {method.upper()}...")
    X_2d = reducer.fit_transform(X)

    # Plot
    df_plot = pd.DataFrame(X_2d, columns=["Dim1", "Dim2"])
    df_plot["Country"] = df_proc["COUNTRY"]

    plt.figure(figsize=(10, 8))
    sns.scatterplot(data=df_plot, x="Dim1", y="Dim2", hue="Country", palette="tab10", alpha=0.8)
    plt.title(f"Case Clusters by Country ({method.upper()})")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.close()
    print(f"📸 Saved cluster plot as {filename}")



if __name__ == "__main__":
    print("Flattening and loading data...")
    df_wide = flatten_cases()

    if df_wide.empty:
        print("No valid data was loaded.")
        exit()

    print("Computing similarity matrix...")
    sim_matrix, df_proc = compute_case_similarity_matrix(df_wide)

    print("Summarizing similarity by country...")
    summary_df = country_similarity_summary(sim_matrix, df_proc)

    print("\nSimilarity Summary:")
    print(summary_df.sort_values("Mean Similarity", ascending=False))

    # Uncomment to plot
    save_case_cluster_plot(X=sim_matrix, df_proc=df_proc, method="tsne", filename="case_clusters_tsne.png")
    # plot_country_similarities(summary_df)

    # Optional: save
    # summary_df.to_csv("country_similarity_summary.csv", index=False)
