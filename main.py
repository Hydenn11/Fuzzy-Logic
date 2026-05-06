import pandas as pd

# Steps:
# 1. Load excel file
# 2. Fuzzyfication
# 3. Rule Inference
# 4. Defuzzification
# 5. Write the best restaurant to excel


# Membership functions
# Fungsi keanggotaan trapesium untuk menghitung derajat membership (0-1).
def trapmf(x, a, b, c, d):
    if a < x < b:
        return (x - a) / (b - a) if b > a else 1
    elif b <= x <= c:
        return 1
    elif c < x < d:
        return (d - x) / (d - c) if d > c else 1
    return 0


# Fungsi keanggotaan segitiga untuk menghitung derajat membership (0-1).
def trimf(x, a, b, c):
    if a < x < b:
        return (x - a) / (b - a) if b > a else 1
    elif b <= x < c:
        return (c - x) / (c - b) if c > b else 1
    return 0


# Fuzzyfication
# Mengubah nilai skor pelayanan menjadi derajat membership: buruk, sedang, bagus.
def fuzzy_service(x):
    return {
        "buruk": trapmf(x, 1, 1, 25, 45),
        "sedang": trimf(x, 35, 55, 75),
        "bagus": trapmf(x, 65, 80, 100, 100)
    }


# Mengubah nilai harga menjadi derajat membership: murah, sedang, mahal.
def fuzzy_price(x):
    return {
        "murah": trapmf(x, 25000, 25000, 32000, 40000),
        "sedang": trimf(x, 34000, 41000, 48000),
        "mahal": trapmf(x, 43000, 50000, 55000, 55000)
    }


# Service, Price - Rule Base (Sugeno)
RULES = {
    ("bagus", "murah"): 95,
    ("bagus", "sedang"): 75,
    ("bagus", "mahal"): 70,

    ("sedang", "murah"): 65,
    ("sedang", "sedang"): 55,
    ("sedang", "mahal"): 40,

    ("buruk", "murah"): 45,
    ("buruk", "sedang"): 30,
    ("buruk", "mahal"): 15,
}


# ID_PELANGGAN | SKOR_PELAYANAN | HARGA
# Membaca data restoran, menghitung skor Sugeno, lalu menyimpan top-N terbaik.
def process_restaurants(input_file="restoran.xlsx", output_file="peringkat.xlsx", top_n=10):
    if input_file.lower().endswith(".csv"):
        df = pd.read_csv(input_file)
    else:
        df = pd.read_excel(input_file)

    required_columns = {"SKOR_PELAYANAN", "HARGA"}
    missing_columns = required_columns.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Kolom wajib tidak ditemukan: {sorted(missing_columns)}")

    scores = []

    for _, row in df.iterrows():
        service_mf = fuzzy_service(row["SKOR_PELAYANAN"])
        price_mf = fuzzy_price(row["HARGA"])

        weighted_sum = 0
        total_weight = 0
        for (s, p), rule_value in RULES.items():
            firing_strength = min(service_mf.get(s, 0), price_mf.get(p, 0))
            weighted_sum += firing_strength * rule_value
            total_weight += firing_strength

        score = weighted_sum / total_weight if total_weight else 0
        scores.append(score)

    df["SKOR_KELAYAKAN"] = scores

    df_sorted = df.sort_values(by="SKOR_KELAYAKAN", ascending=False)
    df_top = df_sorted.head(top_n).reset_index(drop=True)

    if output_file.lower().endswith(".csv"):
        df_top.to_csv(output_file, index=False)
    else:
        df_top.to_excel(output_file, index=False)

    print(">> Output saved to", output_file)
    print(df_top)


if __name__ == "__main__":
    process_restaurants("restoran.xlsx", "peringkat.xlsx", top_n=10)

