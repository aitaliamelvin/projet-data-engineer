import pandas as pd 
import sqlite3
import os 

# Chemins 
dossier = os.path.dirname(__file__)
fichier = os.path.join(dossier, "data.csv")
db_path = os.path.join(dossier, "database.db")
output_path = os.path.join(dossier, "top_pays.csv")

def load_data(path):
    print("\n1. Chargement des données")
    try: 
        df = pd.read_csv(path)
        print(df.head())
        return df
    except Exception as e:
        print(f"Erreur de chargement : {e}")
        return None

def clean_data(df):
    print("\n2. Nettoyage")
    try:
        df= df.dropna(subset=["CustomerID"])
        df = df[df["Quantity"] > 0]
        df = df[df["UnitPrice"] > 0]
        df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
        df["CA"] = df["Quantity"] * df["UnitPrice"]
        print(df.head())
        return df
    except Exception as e:
        print(f"Erreur nettoyage : {e}")
        return None

def save_to_db(df, db_path):
    print("\n3. Connexion base")
    try:
        conn = sqlite3.connect(db_path)
        df.to_sql("ventes", conn, if_exists="replace", index=False)
        return conn
    except Exception as e:
        print(f"Erreur base : {e}")
        return None

def run_analysis(conn):
    print("\n4. Analyse SQL")
    query = """
    SELECT Country, SUM(CA) as total_CA
    FROM ventes
    GROUP BY Country
    ORDER BY total_CA DESC
    LIMIT 5;
    """
    result = pd.read_sql_query(query, conn)
    print(result)
    return result

def export_results(result, path):
    print("\n5. Export")
    result.to_csv(output_path, index=False)

def main():
    df = load_data(fichier)
    if df is None:
        return
    
    df = clean_data(df)
    if df is None:
        return
    
    conn = save_to_db(df, db_path)
    if conn is None:
        return
    
    result = run_analysis(conn)
    export_results(result, output_path)
    conn.close()
    print("\nPipeline terminé")

if __name__ == "__main__":
    main()













