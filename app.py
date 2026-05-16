from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)

DB_PATH = "player.db"

# ===============================================================
# 元のロジックをそのまま関数化（変更最小限）
# ===============================================================

filder_column_names = ["ミート", "パワー", "走力"]
pitcher_column_names = ["球威", "制球", "スタミナ"]


def get_all_fielders():
    """野手一覧をDBから取得"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT player_name, position_suitability, spilits, meat, power, run, year, series ,special FROM filder_player')
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_pitchers():
    """投手一覧をDBから取得"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT player_name, position_suitability, spilits, pitching_power, control, stamina, year, series ,special FROM pitcher_player')
    rows = cursor.fetchall()
    conn.close()
    return rows


def analyze_fielders(fielder_names: list):
    """
    元の野手ループ処理をそのまま関数化。
    filder_player_data_all の構築 + 集計ロジックはオリジナルと同じ。
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    filder_player_data_all = []
    filder_a_count = [0, 0, 0]
    mipasou_count = [0, 0, 0]
    sum_splits = 0
    results = []

    for name in fielder_names:
        cursor.execute(
            'SELECT player_name, spilits, meat, power, run FROM filder_player WHERE player_name = ?',
            (name,)
        )
        filder_player_data_all.append(cursor.fetchone())

    conn.close()

    # ---- 元のループそのまま ----
    for player_data in filder_player_data_all:
        if player_data is not None:
            name = player_data[0]
            splits = player_data[1]
            stats = player_data[2:]
            max_value = max(stats)
            sum_splits += splits

            best_coloumns = []
            for i in range(len(filder_column_names)):
                if stats[i] == max_value:
                    best_coloumns.append(filder_column_names[i])
                    mipasou_count[i] += 1
                if stats[i] >= 80:
                    filder_a_count[i] += 1

            columns_str = ",".join(best_coloumns)
            results.append({
                "name": name,
                "splits": splits,
                "meat": stats[0],
                "power": stats[1],
                "run": stats[2],
                "best": columns_str,
                "max_value": max_value,
            })
        else:
            results.append({"name": "不明", "error": "その選手はいません"})

    # ---- 元の不足チェックそのまま ----
    shortage = []
    for i in range(len(filder_a_count)):
        if filder_a_count[i] < 8:
            shortage.append(f"{filder_column_names[i]}のA:{8 - filder_a_count[i]}人不足")
    for i in range(len(mipasou_count)):
        if mipasou_count[i] < 8:
            shortage.append(f"{filder_column_names[i]}型:{8 - mipasou_count[i]}人不足")

    return {
        "players": results,
        "filder_a_count": filder_a_count,
        "mipasou_count": mipasou_count,   # ミート型/パワー型/走力型の人数
        "sum_splits": sum_splits,
        "shortage": shortage,
    }


def analyze_pitchers(pitcher_names: list):
    """
    元の投手ループ処理をそのまま関数化。
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    pitcher_player_data_all = []
    pitcher_a_count = [0, 0, 0]
    kyuseisuata_count = [0, 0, 0]
    sum_splits = 0
    results = []

    for name in pitcher_names:
        cursor.execute(
            'SELECT player_name, spilits, pitching_power, control, stamina FROM pitcher_player WHERE player_name = ?',
            (name,)
        )
        pitcher_player_data_all.append(cursor.fetchone())

    conn.close()

    # ---- 元のループそのまま ----
    for player_data in pitcher_player_data_all:
        if player_data is not None:
            name = player_data[0]
            splits = player_data[1]
            stats = player_data[2:]
            max_value = max(stats)
            sum_splits += splits

            best_coloumns = []
            for i in range(len(pitcher_column_names)):
                if stats[i] == max_value:
                    best_coloumns.append(pitcher_column_names[i])
                    kyuseisuata_count[i] += 1
                if stats[i] >= 80:
                    pitcher_a_count[i] += 1

            columns_str = ",".join(best_coloumns)
            results.append({
                "name": name,
                "splits": splits,
                "pitching_power": stats[0],
                "control": stats[1],
                "stamina": stats[2],
                "best": columns_str,
                "max_value": max_value,
            })
        else:
            results.append({"name": "不明", "error": "その選手はいません"})

    # ---- 元の不足チェックそのまま ----
    shortage = []
    for i in range(len(pitcher_a_count)):
        if pitcher_a_count[i] < 8:
            shortage.append(f"{pitcher_column_names[i]}のA:{8 - pitcher_a_count[i]}人不足")
    for i in range(len(kyuseisuata_count)):
        if kyuseisuata_count[i] < 8:
            shortage.append(f"{pitcher_column_names[i]}型:{8 - kyuseisuata_count[i]}人不足")

    return {
        "players": results,
        "pitcher_a_count": pitcher_a_count,
        "kyuseisuata_count": kyuseisuata_count,   # 球威型/制球型/スタミナ型の人数
        "sum_splits": sum_splits,
        "shortage": shortage,
    }


# ===============================================================
# Flask ルート
# ===============================================================

@app.route("/")
def index():
    """メインページ（HTMLを返す）"""
    return render_template("index.html")


@app.route("/api/fielders", methods=["GET"])
def api_fielders():
    """野手一覧を返す"""
    try:
        rows = get_all_fielders()
        data = [
            {"name": r[0], "position": r[1], "splits": r[2],
             "meat": r[3], "power": r[4], "run": r[5], "year": r[6], "series": r[7], "special": r[8]}
            for r in rows
        ]

        sorted_data = sorted(data , key = lambda x: (x["year"], x["series"])) 

        return jsonify({"status": "ok", "fielders": sorted_data})
    except sqlite3.Error as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/pitchers", methods=["GET"])
def api_pitchers():
    """投手一覧を返す"""
    try:
        rows = get_all_pitchers()
        data = [
            {"name": r[0], "position": r[1], "splits": r[2],
             "pitching_power": r[3], "control": r[4], "stamina": r[5], "year": r[6], "series": r[7],"special": r[8]}
            for r in rows
        ]

        sorted_data = sorted(data , key = lambda x: (x["year"], x["series"])) 
        return jsonify({"status": "ok", "pitchers": sorted_data})
    except sqlite3.Error as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """
    野手13人・投手11人の名前リストを受け取り、元のロジックで分析して返す。
    Body (JSON):
      {
        "fielders": ["選手A", "選手B", ...],   # 13人
        "pitchers": ["投手A", "投手B", ...]    # 11人
      }
    """
    try:
        body = request.get_json(force=True)
        fielder_names = body.get("fielders", [])
        pitcher_names = body.get("pitchers", [])

        fielder_result = analyze_fielders(fielder_names)
        pitcher_result = analyze_pitchers(pitcher_names)

        total_splits = fielder_result["sum_splits"] + pitcher_result["sum_splits"]

        return jsonify({
            "status": "ok",
            "fielders": fielder_result,
            "pitchers": pitcher_result,
            "total_splits": total_splits,
        })
    except sqlite3.Error as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)