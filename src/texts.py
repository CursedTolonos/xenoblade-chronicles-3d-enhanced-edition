"""The mod's own texts in the five languages of the European game, with the words the game itself uses. @ or a new line = new line.
The folders of the languages are called en, fr, de, it and sp. The American game has en, fr and sp, with the same texts."""
LANGS = ("en", "fr", "de", "it", "sp")
# hints beside the buttons (MNU_kyeassign): track a quest, sprint, choose a look, best equipment. The line at the bottom of the
# equipment screens has 320 pixels, so some of the game's own hints there get shorter: another character, and by their rows
# 55 = choose, 58 = look at the character, 59 = details
TRACK  = dict(en="Track",     fr="Suivre",    de="Verfolgen",  it="Segui",      sp="Seguir")
SPRINT = dict(en="Sprint",    fr="Sprinter",  de="Sprinten",   it="Scatta",     sp="Esprintar")
LOOK   = dict(en="Look",      fr="Tenue",     de="Look",       it="Look",       sp="Aspecto")
BEST   = dict(en="Best Gear", fr="Optimiser", de="Optimieren", it="Ottimizza",  sp="Optimizar")
CHARACTER = dict(en="Character", fr="Perso", de="Figur", it="Membro", sp="Personaje")
SHORTER = {55: dict(sp="Elegir"), 58: dict(en="View", de="Ansehen", it="Mostra", sp="Mostrar"), 59: dict(fr="Infos")}
# Options menu (MNU_main, rows 124 to 129): name, explanation
OPTIONS = dict(
    en=(("Difficulty", ""), ("Casual Mode", "Set whether battles are easier. The party deals@more damage and takes less."),
        ("Expert Mode", "Set whether EXP from quests, landmarks and@achievements is held back. Use it to choose levels."),
        ("Levels", "EXP held back: %d@EXP to the next level: %d"),
        ("Music", ""), ("Keep Battle Music", "Set whether the battle music keeps playing@during visions.")),
    fr=(("Difficulté", ""), ("Mode facile", "Faciliter les combats. Le groupe inflige plus de dégâts@et en subit moins."),
        ("Mode expert", "Mettre en réserve l'EXP des quêtes, repères et trophées@pour choisir vous-même les niveaux."),
        ("Niveaux", "EXP en réserve : %d@EXP avant le niveau suivant : %d"),
        ("Musique", ""), ("Musique continue", "Conserver la musique de combat pendant les visions.")),
    de=(("Schwierigkeit", ""), ("Einfacher Modus", "Stelle ein, ob Kämpfe leichter sind. Die Gruppe richtet@mehr Schaden an und erleidet weniger."),
        ("Expertenmodus", "Stelle ein, ob EP aus Missionen, Reisepunkten und Trophäen@zurückgehalten werden, um die Level selbst zu wählen."),
        ("Level", "Zurückgehaltene EP: %d@EP bis zum nächsten Level: %d"),
        ("Musik", ""), ("Kampfmusik behalten", "Stelle ein, ob die Kampfmusik während einer Vision@weiterlaufen soll.")),
    it=(("Difficoltà", ""), ("Modalità facile", "Rende più facili le battaglie. Il gruppo infligge@più danni e ne subisce meno."),
        ("Modalità esperto", "Mette da parte i PE di missioni, PdR e imprese@per scegliere da te i livelli."),
        ("Livelli", "PE messi da parte: %d@PE al prossimo livello: %d"),
        ("Musica", ""), ("Musica continua", "Mantiene la musica di battaglia durante le Visioni.")),
    sp=(("Dificultad", ""), ("Modo fácil", "Facilita los combates. El grupo causa más daño@y recibe menos."),
        ("Modo experto", "Reserva la experiencia de misiones, marcadores y logros@para que elijas tú los niveles."),
        ("Niveles", "Experiencia reservada: %d@Experiencia para el siguiente nivel: %d"),
        ("Música", ""), ("Música continua", "Mantiene la música de combate durante las visiones.")))
# new rows of MNU_shop from 40 on, for the program (src/texts.c)
ROWS = (
    # 40 to 42: before something is sold (sell_warning.c)
    dict(en="You still need this for a quest.@Do you want to sell it anyway?", fr="Cet objet est encore requis pour une quête.@Voulez-vous vraiment le vendre ?",
         de="Du brauchst dieses Item für eine Mission.@Willst du es trotzdem verkaufen?", it="Questo oggetto ti serve per una missione.@Vuoi venderlo davvero?",
         sp="Aún necesitas este objeto para una misión.@¿Quieres venderlo?"),
    dict(en="This is missing from your Collectopaedia.@Do you want to sell it anyway?", fr="Cet objet manque à votre encyclopédie.@Voulez-vous vraiment le vendre ?",
         de="Dieses Item fehlt in deinem Kollektikon.@Willst du es trotzdem verkaufen?", it="Questo oggetto manca nella tua Collezione.@Vuoi venderlo davvero?",
         sp="Este objeto falta en tu Colecciopedia.@¿Quieres venderlo?"),
    dict(en="You still need this to rebuild Colony 6.@Do you want to sell it anyway?", fr="Requis pour reconstruire la colonie 6.@Voulez-vous vraiment le vendre ?",
         de="Kolonie 6 benötigt dieses Item noch.@Willst du es trotzdem verkaufen?", it="Serve ancora per ricostruire la Colonia 6.@Vuoi venderlo davvero?",
         sp="Aún lo necesitas para reconstruir Colonia 6.@¿Quieres venderlo?"),
    # 43 to 46: heart-to-hearts on the area map (area_map.c); %s = "Night" or "Anytime"
    dict(en="Later in the story", fr="Plus tard dans l'histoire", de="Später in der Geschichte", it="Più avanti nella storia", sp="Más adelante en la historia"),
    dict(en="%s: Affinity too low", fr="Entente insuffisante (%s)", de="%s: Harmonie zu gering", it="Intesa insufficiente (%s)", sp="%s: Afinidad insuficiente"),
    dict(en="%s: Affinity high enough", fr="Entente suffisante (%s)", de="%s: Harmonie ausreichend", it="Intesa sufficiente (%s)", sp="%s: Afinidad suficiente"),
    dict(en="Already seen", fr="Déjà vu", de="Bereits gesehen", it="Già visto", sp="Ya vista"),
    # 47: behind the landmarks found, short (landmarks.c)
    dict(en="  Secret %d/%d", fr="  Secrets %d/%d", de="  Geheim %d/%d", it=" Segreti %d/%d", sp="  Secretas %d/%d"),
    # 48: arts_manuals.c
    dict(en="%d Arts Manuals have been studied.", fr="%d grimoires ont été utilisés.", de="%d Technikbücher wurden gelesen.", it="%d Manuali sono stati studiati.", sp="Se han estudiado %d tratados de artes."),
    # 49 to 54: rebuilding Colony 6 (colony_tracker.c), what is built and its level. 49 must have a colon after the level, too
    dict(en="%s LV %d: ready", fr="%s Nv %d : prêt", de="%s St. %d: bereit", it="%s Liv. %d: pronto", sp="%s Niv. %d: listo"),
    dict(en="%s LV %d: %d/%d", fr="%s Nv %d : %d/%d", de="%s St. %d: %d/%d", it="%s Liv. %d: %d/%d", sp="%s Niv. %d: %d/%d"),
    dict(en="\n   %s, once Special is LV %d", fr="\n   %s, avec Infrastructures Nv %d", de="\n   %s, wenn Speziell St. %d hat", it="\n   %s, con Speciali Liv. %d", sp="\n   %s, con Instalaciones Niv. %d"),
    dict(en=", in rain", fr=", s'il pleut", de=", bei Regen", it=", se piove", sp=", con lluvia"),
    dict(en=", at night", fr=", la nuit", de=", nachts", it=", di notte", sp=", de noche"),
    dict(en=", by day", fr=", le jour", de=", tagsüber", it=", di giorno", sp=", de día"))
# added to "Return to ..." in the Quest Log for people who are only around at certain hours
HOURS = dict(en="@(From {:02d}:00 to {:02d}:00.)", fr="@(De {} h à {} h.)", de="@(Von {} bis {} Uhr.)", it="@(Dalle {}:00 alle {}:00.)", sp="@(De {}:00 a {}:00.)")
# the Collection has no tokens any more. These texts are inside the program: address, length and checksum of the game's text, how much
# of its beginning stays, and what follows; it must fit in
COLLECTION = (
    (0x4B00B9, 105, 0x9ac19583, 0, "In this mode, you can view character\nmodels and listen to music tracks\nfrom the game."),
    (0x4B15F4, 94, 0x592f345e, 0, "Ici, vous pouvez admirer les\npersonnages et écouter les\nmusiques du jeu."),
    (0x4B0E34, 109, 0x6574f41c, 0, "Hier kannst du dir Charaktermodelle\nansehen und Musikstücke\naus dem Spiel anhören."),
    (0x4B0499, 90, 0x872bc99c, 0, "Qui potrai ascoltare i brani\ne ammirare i modellini\ndei personaggi del gioco."),
    (0x4B1374, 80, 0xecfb0ee6, 0, "Aquí podrás ver personajes\ny escuchar temas musicales\ndel juego."),
    (0x4B0F1F, 87, 0x7cebe505, 0, "More models and tracks become\navailable as you progress through\nthe story."),
    (0x4AFD49, 108, 0xfa243faf, 0, "D'autres personnages et musiques\nseront disponibles au fil\nde l'histoire."),
    (0x4B0CDA, 92, 0xb29c9add, 0, "Im Laufe der Geschichte werden\nweitere Modelle und Musikstücke\nverfügbar."),
    (0x4B03ED, 101, 0x51836a48, 0, "Altri modellini e brani saranno\ndisponibili nel corso\ndella storia."),
    (0x4AFAB5, 113, 0xc1975863, 0, "Habrá más personajes y temas\nmusicales a medida que avances\nen la historia."),
    (0x4AC67D, 55, 0x96de9734, 0, "Everything available so far is\nalready unlocked. Enjoy!"),
    (0x4AC556, 43, 0x3b1cc8bf, 0, "Tout ce qui est disponible\nest débloqué !"),
    (0x4ACACB, 49, 0x8aa60c28, 0, "Alles bisher Verfügbare\nist freigeschaltet!"),
    (0x4AC7E2, 57, 0x6564f94a, 0, "Tutto ciò che è disponibile\nè già sbloccato!"),
    (0x4AC61C, 51, 0x98543fcf, 0, "¡Todo lo disponible\nestá desbloqueado!"),
    (0x4B1F62, 99, 0xc758969b, 39, "\nAll models and tracks are now available."),
    (0x4B193D, 120, 0x269e773f, 43, "\nTous les personnages et toutes\nles musiques sont disponibles."),
    (0x4B037A, 114, 0xa3459a99, 37, "\nOra sono disponibili tutti\ni modellini e i brani musicali."),
    (0x4B17B9, 89, 0x4679af78, 34, "\nYa están disponibles todos\nlos personajes y temas."),
    (0x4AC98A, 62, 0xcc44b6d1, 0, "Enjoy the complete collection!"),
    (0x4AC534, 33, 0x58ac3623, 0, "Profitez de la collection !"),
    (0x4AC85C, 54, 0x7be64a2f, 0, "Viel Freude mit der\nvollständigen Sammlung!"),
    (0x4AC6D1, 64, 0xfc023541, 0, "Buon divertimento con\nla collezione completa!"),
    (0x4AC8B2, 58, 0x1e424474, 0, "¡Disfruta de la colección completa!"),
    (0x4B20EB, 76, 0xdba9ac7a, 37, ""),
    (0x4B1653, 88, 0x02fc086c, 48, ""),
    (0x4B0B8A, 78, 0x91de6447, 40, ""),
    (0x4AC712, 120, 0x81a2a53f, 41, ""),
    (0x4B13C5, 79, 0xeba65586, 39, ""))
