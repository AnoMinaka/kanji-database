from flask import Flask, request, render_template_string, redirect, session
import json
import random
import os

app = Flask(__name__)
app.secret_key = "kanji_database_secret_2026"

FICHIER_BDD = "mots.json"
def charger_users():

    if not os.path.exists("users.json"):
        return []

    with open("users.json", "r", encoding="utf-8") as f:
        return json.load(f)

def charger_mots():

    if not os.path.exists(FICHIER_BDD):
        return []

    with open(
        FICHIER_BDD,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)

def sauvegarder_mots(mots):

    with open(
        FICHIER_BDD,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            mots,
            f,
            ensure_ascii=False,
            indent=4
        )

    with open(FICHIER_BDD, "r", encoding="utf-8") as f:
        return json.load(f)

HTML = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>🇯🇵 Kanji Database</title>

<style>

body{
    margin:0;
    padding:20px;
    font-family:Arial,sans-serif;
    background:#F7F1E8;
}

h1{
    text-align:center;
}

a{
    text-decoration:none;
}

.menu{
    display:flex;
    gap:10px;
    margin-bottom:20px;
    flex-wrap:wrap;
}



.btn{
    padding:10px 15px;
    background:#B39DDB;
    color:white;
    border-radius:16px;
    transition:0.2s;
    font-weight:bold;
}

.btn:hover{
    transform:translateY(-2px);
    opacity:0.95;
}

.card{
    background:#FFFDF8;
    margin:10px 0;
    padding:15px;
    border-radius:16px;
    border:1px solid #E8DCC6;
    box-shadow:0 4px 12px rgba(0,0,0,0.08);
}

.kanji{
    font-size:32px;
    font-weight:bold;
}

input,select{
    width:100%;
    padding:10px;
    margin-bottom:10px;
    border-radius:8px;
    border:1px solid #ccc;
}


button{
    width:100%;
    padding:10px;
    border:none;
    background:#B39DDB;
    color:white;
    border-radius:16px;
    cursor:pointer;
    transition:0.2s;
}


.delete-btn{
    background:#F6C1D1;
    color:#5a3d46;
    font-weight:bold;
}

.delete-btn:hover{
    background:#FFD9E8;
}

.quiz{
    text-align:center;
}

.question{
    font-size:40px;
    margin:20px 0;
}

</style>

</head>

<body>

<h1>🇯🇵 Kanji Database</h1>

<div class="menu">

<a href="/" class="btn">
📚 Dictionnaire
</a>

<a href="/quiz" class="btn">
🧠 Quiz
</a>

<a href="/add" class="btn">
➕ Ajouter
</a>

<a href="/login" class="btn">
🔑 Connexion
</a>

<a href="/logout" class="btn">
🚪 Déconnexion
</a>

</div>

{{ contenu|safe }}

</body>
</html>
"""


BASE_STYLE = """

<style>

body{
    background:#F7F1E8;
    font-family:Arial,sans-serif;
    padding:20px;
}

.page-card{
    max-width:700px;
    margin:auto;
    background:#FFFDF8;
    padding:25px;
    border-radius:25px;
    border:1px solid #E8DCC6;
    box-shadow:0 10px 30px rgba(0,0,0,0.08);
}

h1{
    text-align:center;
}

input,select{
    width:100%;
    padding:12px;
    border-radius:12px;
    border:1px solid #ddd;
    margin-bottom:10px;
}

.main-btn{
    background:#B39DDB;
    color:white;
    border:none;
    border-radius:16px;
    padding:15px;
    width:100%;
    font-weight:bold;
}

.delete-btn{
    background:#F6C1D1;
    color:#5A3D46;
    border:none;
    border-radius:16px;
    padding:15px;
    width:100%;
    font-weight:bold;
}

</style>

"""




@app.route("/")
def accueil():

    user = session.get("user", "Invité")

    mots = charger_mots()

    recherche = request.args.get("recherche", "")
    niveau = request.args.get("niveau", "ALL")

    resultat = []

    for mot in mots:

        if niveau != "ALL" and mot.get("niveau") != niveau:
            continue

        texte = (
            mot.get("kanji", "")
            + " "
            + mot.get("lecture", "")
            + " "
            + " ".join(mot.get("francais", []))
        )

        if recherche.lower() not in texte.lower():
            continue

        resultat.append(mot)

    contenu = f"""

    <div class="card">
        <b>Connecté :</b> {user}
    </div>

    <form>

        <input
            type="text"
            name="recherche"
            placeholder="Recherche..."
            value="{recherche}"
        >

        <select name="niveau">
            <option value="ALL">Tous</option>
            <option value="N5">N5</option>
            <option value="N4">N4</option>
            <option value="N3">N3</option>
            <option value="N2">N2</option>
            <option value="N1">N1</option>
        </select>

        <button type="submit">
            Rechercher
        </button>

    </form>

    <h3>{len(resultat)} résultat(s)</h3>

    """

    for mot in resultat[:100]:

       contenu += f"""
<div class="card">

    <div class="kanji">
        {mot.get('kanji','')}
    </div>

    <p>
        {mot.get('lecture','')}
    </p>

    <p>
        {', '.join(mot.get('francais',[]))}
    </p>

    <b>
        {mot.get('niveau','')}
    </b>

    <br><br>

 <a href="/delete/{mot.get('kanji','')}">

    <button class="delete-btn">
        🗑 Supprimer
    </button>

</a>


</div>
"""

    return render_template_string(
        HTML,
        contenu=contenu
    )


@app.route("/quiz")
def quiz():

    mots = charger_mots()

    if not mots:
        return "Base vide"

    mot = random.choice(mots)

    contenu = f"""
    <div class="card quiz">

        <h2>🧠 Quiz</h2>

        <div class="question">
            {mot['kanji']}
        </div>

        <p>
            Lecture : {mot['lecture']}
        </p>

        <hr>

        <h3>Réponse</h3>

        <p>
            {', '.join(mot['francais'])}
        </p>

        <br>

        <a href="/quiz">
            <button>
                Mot suivant
            </button>
        </a>

    </div>
    """

    return render_template_string(
        HTML,
        contenu=contenu
    )


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        users = charger_users()

        for user in users:

            if (
                user["username"] == username
                and user["password"] == password
            ):

                session["user"] = username
                session["role"] = user["role"]

                return redirect("/")

        return "Nom d'utilisateur ou mot de passe incorrect"

    return f"""

{BASE_STYLE}

<div class="page-card">

<h1>🔑 Connexion</h1>

<form method="post">

    <p>Nom d'utilisateur</p>

    <input
        name="username"
        required
    >

    <p>Mot de passe</p>

    <input
        name="password"
        type="password"
        required
    >

    <button
        class="main-btn"
        type="submit"
    >
        Se connecter
    </button>

</form>

<br>

<a href="/">

    <button class="main-btn">
        ← Retour
    </button>

</a>

</div>

"""

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")
@app.route("/add", methods=["GET", "POST"])
def add_word():

    if request.method == "POST":

        mots = charger_mots()

        mots.append({
            "kanji": request.form.get("kanji"),
            "lecture": request.form.get("lecture"),
            "francais": [
                request.form.get("francais")
            ],
            "niveau": request.form.get("niveau")
        })

        sauvegarder_mots(mots)

        return redirect("/")

    return f"""

{BASE_STYLE}

<div class="page-card">

<h1>➕ Ajouter un mot</h1>

<form method="post">

    <p>Kanji</p>
    <input name="kanji" required>

    <p>Lecture</p>
    <input name="lecture" required>

    <p>Français</p>
    <input name="francais" required>

    <p>Niveau JLPT</p>

    <select name="niveau">
        <option value="N5">N5</option>
        <option value="N4">N4</option>
        <option value="N3">N3</option>
        <option value="N2">N2</option>
        <option value="N1">N1</option>
    </select>

    <button class="main-btn" type="submit">
        ✅ Ajouter le mot
    </button>

</form>

<br>

<a href="/">
    <button class="main-btn" type="button">
        ← Retour
    </button>
</a>

</div>

"""


@app.route("/delete/<kanji>", methods=["GET", "POST"])
def delete_word(kanji):

    mot_a_supprimer = None

    for mot in charger_mots():
        if mot.get("kanji") == kanji:
            mot_a_supprimer = mot
            break

    if mot_a_supprimer is None:
        return "Mot introuvable"

    if request.method == "POST":

        if request.form.get("confirm") == "yes":

            mots = charger_mots()

            mots = [
                mot
                for mot in mots
                if mot.get("kanji") != kanji
            ]

            sauvegarder_mots(mots)

            return redirect("/")

    return f"""

<style>

body{{
    background:#F7F1E8;
    display:flex;
    justify-content:center;
    align-items:center;
    min-height:100vh;
    font-family:Arial,sans-serif;
}}

.confirm-card{{
    background:#FFFDF8;
    width:650px;
    padding:35px;
    border-radius:25px;
    box-shadow:0 10px 30px rgba(0,0,0,0.08);
    border:1px solid #E8DCC6;
}}

.warning{{
    text-align:center;
    font-size:32px;
    margin-bottom:20px;
}}

.kanji{{
    font-size:60px;
    text-align:center;
    font-weight:bold;
}}

.lecture{{
    text-align:center;
    font-size:24px;
    color:#777;
}}

.traduction{{
    text-align:center;
    font-size:24px;
    margin-top:10px;
}}

.delete-btn{{
    background:#F6C1D1;
    color:#5A3D46;
    border:none;
    border-radius:16px;
    padding:15px;
    width:100%;
    font-size:18px;
    font-weight:bold;
}}

.back-btn{{
    background:#B39DDB;
    color:white;
    border:none;
    border-radius:16px;
    padding:15px;
    width:100%;
    font-size:18px;
    margin-top:10px;
}}

</style>

<div class="confirm-card">

    <div class="warning">
        ⚠️ Suppression
    </div>

    <div class="kanji">
        {mot_a_supprimer.get("kanji","")}
    </div>

    <div class="lecture">
        {mot_a_supprimer.get("lecture","")}
    </div>

    <div class="traduction">
        {", ".join(mot_a_supprimer.get("francais",[]))}
    </div>

    <p style="text-align:center;margin-top:30px;">
        Cette action est irréversible.
    </p>

    <form method="post">

        <p>
            <input
                type="checkbox"
                name="confirm"
                value="yes"
            >
            Je comprends que cette suppression est définitive.
        </p>

        <button
            class="delete-btn"
            type="submit"
        >
            🗑 Supprimer définitivement
        </button>

    </form>

    <a href="/">

        <button class="back-btn">
            ← Retour au dictionnaire
        </button>

    </a>

</div>

"""


if __name__ == "__main__":
    print("Flask démarré ✅")
    app.run(host="0.0.0.0", port=5000, debug=True)

