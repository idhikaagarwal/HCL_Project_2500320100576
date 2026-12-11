import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request
import pandas as pd

import config as C

ROOT = Path(__file__).resolve().parent
CLEAN = ROOT / "data" / "clean"
DOCS = ROOT / "docs"
VERIF = ROOT / "verification"

app = Flask(__name__)


def load_frames():
    restaurants = pd.read_csv(CLEAN / "restaurants.csv", dtype=str)
    orders = pd.read_csv(CLEAN / "orders.csv", dtype={"order_id": str, "restaurant_id": str})
    orders["month"] = orders["order_date"].str.slice(0, 7)
    orders["delay_min"] = (orders["delivery_min"] - orders["promised_min"]).where(orders["is_delayed"] == "Y", 0)
    merged = orders.merge(restaurants, on="restaurant_id", how="left")
    return restaurants, merged


def parse_quality_report():
    path = DOCS / "data_quality_report.md"
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("|") and not line.startswith("| Check") and not line.startswith("|---"):
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) == 2:
                rows.append({"check": parts[0], "count": parts[1]})
    return rows


@app.route("/")
def index():
    restaurants, merged = load_frames()
    cities = sorted(restaurants["city"].dropna().unique().tolist())
    cuisines = sorted(restaurants["cuisine"].dropna().unique().tolist())
    months = sorted(merged["month"].dropna().unique().tolist())
    return render_template("dashboard.html", cities=cities, cuisines=cuisines, months=months)


@app.route("/api/dashboard")
def api_dashboard():
    restaurants, df = load_frames()
    city = request.args.get("city", "ALL")
    cuisine = request.args.get("cuisine", "ALL")
    month = request.args.get("month", "ALL")
    cause_filter = request.args.get("cause", "")

    rest_sub = restaurants.copy()
    if city != "ALL":
        df = df[df["city"] == city]
        rest_sub = rest_sub[rest_sub["city"] == city]
    if cuisine != "ALL":
        df = df[df["cuisine"] == cuisine]
        rest_sub = rest_sub[rest_sub["cuisine"] == cuisine]
    if month != "ALL":
        df = df[df["month"] == month]

    valid = df[df["is_outlier"] == "N"]
    total_orders = int(len(df))
    valid_orders = int(len(valid))
    unrated_orders = int(df["rating"].isna().sum())
    avg_delivery = round(float(valid["delivery_min"].mean()), 2) if valid_orders else None
    avg_rating = round(float(df["rating"].mean()), 2) if df["rating"].notna().any() else None
    delayed_valid = valid[valid["is_delayed"] == "Y"]
    delayed_pct = round(100.0 * len(delayed_valid) / valid_orders, 2) if valid_orders else 0.0

    # Monthly trend
    monthly = []
    for m, grp in df.groupby("month"):
        gv = grp[grp["is_outlier"] == "N"]
        monthly.append({
            "month": m,
            "orders": int(len(grp)),
            "avg_delivery_min": round(float(gv["delivery_min"].mean()), 2) if len(gv) else None,
            "avg_rating": round(float(grp["rating"].mean()), 2) if grp["rating"].notna().any() else None,
            "delayed_pct": round(100.0 * (gv["is_delayed"] == "Y").sum() / len(gv), 2) if len(gv) else 0.0,
        })
    monthly.sort(key=lambda x: x["month"])

    # Restaurant summary (matches v_restaurant_summary)
    rest_rows = []
    for r in rest_sub.itertuples():
        sub = df[df["restaurant_id"] == r.restaurant_id]
        sub_v = sub[sub["is_outlier"] == "N"]
        v_cnt = int(len(sub_v))
        d_cnt = int((sub_v["is_delayed"] == "Y").sum())
        rest_rows.append({
            "restaurant_id": r.restaurant_id,
            "restaurant_name": r.restaurant_name,
            "cuisine": r.cuisine,
            "city": r.city,
            "total_orders": int(len(sub)),
            "valid_orders": v_cnt,
            "avg_delivery_min": round(float(sub_v["delivery_min"].mean()), 2) if v_cnt else None,
            "rated_orders": int(sub["rating"].notna().sum()),
            "avg_rating": round(float(sub["rating"].mean()), 2) if sub["rating"].notna().any() else None,
            "delayed_pct": round(100.0 * d_cnt / v_cnt, 2) if v_cnt else 0.0,
        })

    elig = [x for x in rest_rows if x["valid_orders"] >= C.MIN_VALID_ORDERS and x["avg_rating"] is not None]
    elig.sort(key=lambda x: (-x["avg_rating"], x["avg_delivery_min"]))
    top10 = []
    prev_key = None
    rank = 0
    for idx, item in enumerate(elig, start=1):
        key = (item["avg_rating"], item["avg_delivery_min"])
        if key != prev_key:
            rank = idx
            prev_key = key
        if rank <= C.TOP_N:
            entry = dict(item)
            entry["rank_top"] = rank
            top10.append(entry)

    # Delay causes (matches v_delay_causes)
    causes = []
    total_del = len(delayed_valid)
    for cause_name, grp in delayed_valid.groupby("delay_cause"):
        cnt = int(len(grp))
        causes.append({
            "delay_cause": cause_name,
            "delayed_orders": cnt,
            "avg_delay_min": round(float(grp["delay_min"].mean()), 2),
            "share_pct": round(100.0 * cnt / total_del, 2) if total_del else 0.0,
        })
    causes.sort(key=lambda x: -x["delayed_orders"])

    # Drill-down for selected delay cause -> restaurants
    drilldown = []
    active_cause = cause_filter or (causes[0]["delay_cause"] if causes else "")
    if active_cause and total_del:
        cgrp = delayed_valid[delayed_valid["delay_cause"] == active_cause]
        for (rid, rname, rcity, rcuisine), grp in cgrp.groupby(
            ["restaurant_id", "restaurant_name", "city", "cuisine"]
        ):
            drilldown.append({
                "restaurant_id": rid,
                "restaurant_name": rname,
                "city": rcity,
                "cuisine": rcuisine,
                "delayed_orders": int(len(grp)),
                "avg_delay_min": round(float(grp["delay_min"].mean()), 2),
            })
        drilldown.sort(key=lambda x: (-x["delayed_orders"], -x["avg_delay_min"]))

    # Outliers & handcheck for Data Quality tab
    outliers = (
        df[df["is_outlier"] == "Y"][
            ["order_id", "restaurant_id", "restaurant_name", "order_date", "promised_min", "delivery_min", "rating"]
        ]
        .sort_values("order_id")
        .fillna("NULL")
        .to_dict(orient="records")
    )

    handcheck_path = VERIF / "handcheck_5_restaurants.csv"
    handcheck = (
        pd.read_csv(handcheck_path).fillna("").to_dict(orient="records")
        if handcheck_path.exists()
        else []
    )

    return jsonify({
        "kpis": {
            "total_orders": total_orders,
            "valid_orders": valid_orders,
            "avg_delivery_min": avg_delivery,
            "avg_rating": avg_rating,
            "delayed_pct": delayed_pct,
            "unrated_orders": unrated_orders,
            "min_valid_orders": C.MIN_VALID_ORDERS,
        },
        "monthly": monthly,
        "restaurants": rest_rows,
        "top10": top10,
        "delay_causes": causes,
        "drilldown_cause": active_cause,
        "drilldown": drilldown,
        "quality_checks": parse_quality_report(),
        "outliers": outliers,
        "handcheck": handcheck,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False)
