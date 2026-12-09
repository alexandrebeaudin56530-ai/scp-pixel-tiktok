"""Dans ce monde... #1 : « Transparent ».
Règle : quand plus personne ne pense à toi, tu deviens transparent.
Twist : Léo ne disparaît pas grâce à sa grand-mère, mais en voyant enfin le garçon que lui-même ignorait.
"""
from stick import Perso
from decors import Interieur, Rue, Exterieur, Projecteur
from film import Plan, A

LEO_COL = (60, 120, 220)
CAST = {
    "leo": Perso("Léo", cheveux="pic", couleur_cheveux=(60, 44, 40), accessoire="echarpe", couleur_acc=(240, 170, 60)),
    "mamie": Perso("Mamie Rose", cheveux="chignon", couleur_cheveux=(225, 225, 232), lunettes=True,
                   accessoire="collier", couleur_acc=(200, 70, 110), taille=0.9),
    "pere": Perso("Père", cheveux="court", couleur_cheveux=(80, 60, 50), accessoire="cravate", couleur_acc=(70, 90, 150)),
    "mere": Perso("Mère", cheveux="long", couleur_cheveux=(150, 70, 50)),
    "eleve1": Perso("Élève", cheveux="queue", couleur_cheveux=(230, 180, 70), accessoire="sac", couleur_acc=(220, 80, 90)),
    "eleve2": Perso("Élève 2", cheveux="boucles", couleur_cheveux=(40, 30, 30), chapeau="casquette",
                    couleur_chapeau=(200, 60, 60)),
    "sam": Perso("Sam", cheveux="meche", couleur_cheveux=(120, 80, 160), accessoire="sac", couleur_acc=(90, 160, 120)),
}

DECORS = {
    "rue": Rue(heure="jour", couleurs=((240, 190, 150), (250, 220, 160), (190, 160, 210), (150, 200, 200)), seed=11),
    "chambre": Interieur(mur=(170, 190, 230), sol=(150, 110, 90), objets=[
        ("fenetre", 0.25), ("etagere", 0.75), ("lit", 0.78, 0.75, (240, 170, 60)), ("lampe", 0.08, 0.55)],
        heure="jour", lampe_plafond=False),
    "couloir": Interieur(mur=(240, 220, 170), sol=(200, 200, 205), motif_sol="carrelage", objets=[
        ("porte", 0.1, (90, 130, 170)), ("porte", 0.9, (90, 130, 170)), ("banniere", 0.5, (40, 90, 160), "LYCÉE"),
        ("horloge", 0.3)], heure="jour"),
    "cuisine": Interieur(mur=(250, 215, 170), sol=(210, 120, 90), motif_sol="carrelage", objets=[
        ("fenetre", 0.7), ("horloge", 0.25), ("table", 0.5, 0.55, (170, 110, 70)), ("plante", 0.92, 0.6)], heure="soir"),
    "mamie": Interieur(mur=(230, 160, 150), sol=(140, 90, 60), objets=[
        ("tableau", 0.2, (120, 170, 120)), ("horloge", 0.55), ("fenetre", 0.85), ("canape", 0.5, 0.85, (150, 80, 120)),
        ("lampe", 0.1, 0.6), ("plante", 0.93, 0.55), ("tapis", 0.5, 0.35, (200, 120, 60))], heure="soir"),
    "rue_nuit": Rue(heure="nuit", couleurs=((120, 110, 160), (90, 120, 150), (150, 110, 130)), sol=(70, 70, 90),
                    seed=12, pluie_sol=True),
    "parc_nuit": Exterieur("parc", heure="nuit", objets=[("banc", 0.62, 0.35), ("lampadaire", 0.88, 0.42)], seed=8),
    "lumiere": Projecteur(couleur=(255, 215, 160), fond=(60, 40, 70)),
}

PLANS = [
    Plan("Dans ce monde, quand plus personne ne pense à toi...", "rue", cam="zoom", trans="noir", sfx="whoosh",
         acteurs=[A("leo", 0.5, 0.25, face="neutre", look=-1, opacite=0.85),
                  A("eleve1", 0.1, 0.8, marche=True, vers=(0.6, 0.8), face="content"),
                  A("eleve2", 0.95, 0.75, marche=True, vers=(0.7, 0.75), look=-1, face="rire")], cible="leo"),
    Plan("tu deviens *transparent*.", "rue", cam="gros", trans="flash", sfx="boum", fx=["poussiere"],
         acteurs=[A("leo", 0.5, 0.25, face="choc", look=-1, opacite="0.85>0.45")]),
    Plan("Léo, seize ans, le sait mieux que personne.", "chambre", cam="moyen", trans="whip", sfx="whoosh",
         acteurs=[A("leo", 0.45, 0.3, pose="donne", face="inquiet", regard=(0, 1), opacite=0.75)]),
    Plan("Chaque matin, ses mains sont un peu plus *pâles*.", "chambre", cam="tres_gros",
         acteurs=[A("leo", 0.45, 0.3, pose="donne", face="peur", regard=(0, 1), opacite="0.75>0.6", tremble=0.4)]),
    Plan("Au lycée, personne ne lui dit bonjour.", "couloir", cam="travelling", trans="whip", sfx="whoosh",
         acteurs=[A("eleve1", 0.25, 0.4, face="rire", look=1, parle=True), A("eleve2", 0.4, 0.45, face="rire", look=-1),
                  A("leo", 0.75, 0.2, face="triste", look=-1, pose="salue>attente", a=0.6, opacite=0.6)], cible="leo"),
    Plan("Même ses parents oublient son *anniversaire*.", "cuisine", cam="large", trans="coupe", texte_ecran="16 ANS",
         acteurs=[A("pere", 0.25, 0.45, face="neutre", look=1, pose="bras_croises"),
                  A("mere", 0.42, 0.5, face="neutre", look=-1, parle=True),
                  A("leo", 0.75, 0.2, pose="tend", face="triste", look=-1, opacite=0.55)]),
    Plan("Ce soir-là, son bras *disparaît*.", "cuisine", cam="gros", trans="flash", sfx="glitch", fx=["tremble", "clignote"],
         acteurs=[A("leo", 0.75, 0.2, pose="tend>choc", face="horreur", look=-1, opacite="0.55>0.4", a=0.3)]),
    Plan("Il cache sa manche vide. Personne ne remarque rien.", "cuisine", cam="moyen", trans="whip",
         acteurs=[A("pere", 0.25, 0.45, face="content", look=1, parle=True), A("mere", 0.42, 0.5, face="rire", look=-1),
                  A("leo", 0.7, 0.25, pose="bras_croises", face="gene", look=-1, opacite=0.4)], cible="leo"),
    Plan("Il ne reste qu'une personne qui pense encore à lui.", "mamie", cam="zoom", trans="noir", sfx="ding",
         acteurs=[A("mamie", 0.6, 0.45, face="heureux", look=-1, pose="salue"),
                  A("leo", 0.3, 0.3, face="soulage", opacite=0.5)], cible="mamie"),
    Plan("Mamie Rose.", "mamie", cam="gros", fx=["poussiere"],
         acteurs=[A("mamie", 0.6, 0.45, face="rire", look=-1, pose="joie")]),
    Plan("Chaque dimanche, elle lui garde du *gâteau*.", "mamie", cam="moyen", fx=["coeurs"],
         acteurs=[A("mamie", 0.6, 0.45, face="heureux", look=-1, pose="donne"),
                  A("leo", 0.38, 0.4, face="heureux", pose="tend", opacite=0.7)]),
    Plan("Mais ce dimanche-là, Mamie le regarde longtemps.", "mamie", cam="reaction", sfx="battement",
         acteurs=[A("mamie", 0.6, 0.45, face="vide", look=-1), A("leo", 0.38, 0.4, face="content", opacite=0.6)],
         cible="mamie"),
    Plan("Et demande : qui êtes-vous, jeune homme ?", "mamie", cam="gros", trans="zoom", sfx="boum", fx=["noir_blanc"],
         acteurs=[A("mamie", 0.6, 0.45, face="vide", look=-1, parle=True),
                  A("leo", 0.38, 0.4, face="horreur", opacite=0.5)], cible="leo"),
    Plan("Léo *s'efface*. Ses jambes. Son ventre. Son cœur.", "lumiere", cam="recul", sfx="battement",
         fx=["rouge", "tremble"], acteurs=[A("leo", 0.5, 0.3, pose="effondre", face="pleure", opacite="0.45>0.15")]),
    Plan("Il court sous la pluie. Personne ne le voit.", "rue_nuit", cam="travelling", trans="whip", sfx="whoosh",
         fx=["pluie"], acteurs=[A("leo", 0.2, 0.3, court=True, vers=(0.8, 0.35), face="pleure", opacite=0.2)]),
    Plan("Il crie. Mais aucun son ne sort de sa bouche.", "rue_nuit", cam="tres_gros", sfx="glitch", fx=["pluie", "rouge"],
         acteurs=[A("leo", 0.5, 0.3, pose="mains_tete", face="horreur", opacite=0.2, tremble=0.6)]),
    Plan("Puis, sur un banc, il aperçoit un garçon...", "parc_nuit", cam="zoom", trans="noir",
         fx=["pluie"], acteurs=[A("leo", 0.25, 0.25, face="choc", opacite=0.2, look=1),
                               A("sam", 0.6, 0.38, pose="assis", face="triste", look=-1, opacite=0.15)], cible="sam"),
    Plan("presque *invisible*, comme lui.", "parc_nuit", cam="gros", sfx="ding", fx=["pluie"],
         acteurs=[A("sam", 0.6, 0.38, pose="assis", face="pleure", look=-1, opacite="0.15>0.25")]),
    Plan("C'est Sam. Assis derrière lui en classe...", "parc_nuit", cam="moyen", fx=["pluie"],
         acteurs=[A("leo", 0.38, 0.3, face="choc", opacite=0.2), A("sam", 0.6, 0.38, pose="assis", face="triste",
                                                                    look=-1, opacite=0.25)]),
    Plan("depuis un an. Et Léo ne l'a *jamais* remarqué.", "parc_nuit", cam="tres_gros", sfx="boum", fx=["pluie"],
         acteurs=[A("leo", 0.38, 0.3, face="horreur", opacite=0.25, tremble=0.5)]),
    Plan("Alors Léo pense à lui. De toutes ses forces.", "parc_nuit", cam="reaction", fx=["pluie", "lumiere"],
         acteurs=[A("leo", 0.38, 0.3, face="determine", pose="tend", opacite="0.25>0.6", aura=(255, 220, 140))]),
    Plan("Son rire. Son prénom. Sa voix au fond de la classe.", "parc_nuit", cam="moyen", fx=["pluie", "lumiere"],
         acteurs=[A("leo", 0.38, 0.3, face="determine", pose="tend", opacite="0.6>0.7", aura=(255, 220, 140)),
                  A("sam", 0.6, 0.38, pose="assis", face="choc", look=-1, opacite="0.25>0.45")], cible="sam"),
    Plan("Sam *réapparaît*. Et Léo aussi.", "parc_nuit", cam="large", trans="flash", sfx="ding", fx=["confettis"],
         acteurs=[A("leo", 0.38, 0.3, face="rire", pose="joie", opacite="0.6>1", aura=(255, 220, 140), saut=True),
                  A("sam", 0.62, 0.38, face="heureux", pose="assis>joie", a=0.3, opacite="0.25>1",
                    aura=(180, 220, 255))]),
    Plan("Dans ce monde, pour exister, il suffit de *voir* quelqu'un.", "lumiere", cam="zoom",
         fx=["poussiere"], acteurs=[A("leo", 0.4, 0.3, face="fier", pose="debout"),
                                    A("sam", 0.62, 0.32, face="content", pose="salue", look=-1)]),
    Plan("Et toi, qui devient *transparent* autour de toi ?", "lumiere", cam="gros", texte_ecran="ET TOI ?",
         texte_pos="haut", couleur_texte=(255, 214, 64), sfx="pop",
         acteurs=[A("leo", 0.5, 0.25, face="mefiant", pose="montre", look=1, regard=(0.6, 0))]),
]

META = {
    "title": "Dans ce monde #1 : Transparent",
    "file": "DansCeMonde-001-Transparent.mp4",
    "rev": 1,
    "voice": "Orus",
    "musique": "triste",
    "tiktok_title": "Dans ce monde, on devient transparent 👻",
    "caption": ("Dans ce monde, quand plus personne ne pense à toi, tu deviens transparent… "
                "Et toi, qui est en train de disparaître autour de toi ? 👀 Dis-le en commentaire. "
                "#danscemonde #histoire #animation #stickman #storytime #fyp"),
}
