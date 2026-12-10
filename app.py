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
    background:#f5f5f5;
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
    background:#0078d7;
    color:white;
    border-radius:8px;
}

.card{
    background:white;
    margin:10px 0;
    padding:15px;
    border-radius:10px;
    box-shadow:0 0 5px rgba(0,0,0,0.1);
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
    background:#0078d7;
    color:white;
    border-radius:8px;
    cursor:pointer;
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

    return """

    <h1>Connexion</h1>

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

        <br><br>

        <button type="submit">
            Se connecter
        </button>

    </form>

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

    return """

    <h1>Ajouter un mot</h1>

    <form method="post">

        Kanji<br>
        <input name="kanji"><br><br>

        Lecture<br>
        <input name="lecture"><br><br>

        Français<br>
        <input name="francais"><br><br>

        Niveau<br>
        <input name="niveau" value="N5"><br><br>

        <button type="submit">
            Ajouter
        </button>

    </form>

    """
if __name__ == "__main__":
    print("Flask démarré ✅")
    app.run(host="0.0.0.0", port=5000, debug=True)
