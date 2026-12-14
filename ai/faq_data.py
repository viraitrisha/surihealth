"""FAQ-inhoud voor de SuriHealth-bot.
Houd dit gelijk aan faqData in je frontend (faq.tsx)."""

CATEGORY_LABELS = {
    "algemeen": "Algemene Vragen",
    "account": "Account & Profiel",
    "recepten": "Recepten & Functionaliteit",
    "gezondheid": "Gezondheid & Dieet",
    "technisch": "Technische Vragen",
    "support": "Support & Contact",
}

FAQ_DATA = {
    "algemeen": [
        ("Wat is SuriHealth precies?",
         "SuriHealth is een persoonlijke maaltijdplanner speciaal voor Surinaamse recepten. We helpen je recepten te vinden die passen bij jouw medische condities, allergieën en voorkeuren zodat je zorgeloos kunt genieten van authentiek Surinaams eten."),
        ("Is SuriHealth gratis?",
         "Ja, je kunt een gratis account aanmaken en toegang krijgen tot een groot deel van onze recepten en functionaliteiten. We bieden ook een premium abonnement aan met extra functies zoals onbeperkte weekmenu's en geavanceerde filters."),
        ("Voor wie is SuriHealth bedoeld?",
         "Voor iedereen die van Surinaams eten houdt maar rekening moet houden met hun gezondheid. Denk aan mensen met diabetes, hart- en vaatziekten, voedselallergieën, lactose-intolerantie, of andere dieetbeperkingen."),
    ],
    "account": [
        ("Hoe maak ik een account aan?",
         "Klik op 'REGISTREER NU' op de homepage, vul je e-mailadres in, kies een wachtwoord en beantwoord enkele vragen over je gezondheid en voorkeuren. Dit duurt ongeveer 5 minuten."),
        ("Kan ik mijn gezondheidsinformatie later aanpassen?",
         "Ja, je kunt altijd teruggaan naar je profiel en je medische condities, allergieën of voorkeuren aanpassen. De receptensuggesties worden automatisch bijgewerkt."),
        ("Is mijn gezondheidsinformatie veilig?",
         "Absoluut. We slaan je gezondheidsgegevens versleuteld op en delen deze nooit met derden zonder je uitdrukkelijke toestemming. Lees ons privacybeleid voor meer informatie."),
    ],
    "recepten": [
        ("Zijn jullie recepten aangepast of gezonder gemaakt?",
         "Nee, wij gebruiken authentieke Surinaamse recepten en filteren alleen welke recepten geschikt zijn voor jouw profiel. De gerechten blijven zoals je ze kent, maar zijn wel veilig voor jou."),
        ("Hoe werkt de automatische receptenselectie?",
         "Na het invullen van je profiel bepaalt het systeem automatisch welke recepten bij jou passen. Je kunt kiezen voor een volledig automatisch weekmenu of zelf handmatig recepten selecteren uit de gefilterde lijst."),
        ("Kan ik ook handmatig recepten zoeken?",
         "Ja, je kunt zoeken op ingrediënt, bereidingstijd, calorieën, type gerecht (ontbijt, lunch, diner) en nog veel meer."),
    ],
    "gezondheid": [
        ("Zijn jullie recepten medisch goedgekeurd?",
         "SuriHealth is een studentenproject en biedt geen medisch advies. Raadpleeg altijd je arts of diëtist voor persoonlijk medisch advies."),
        ("Ik heb meerdere medische condities. Kan SuriHealth daarmee omgaan?",
         "Ja, je kunt meerdere aandoeningen en allergieën selecteren. Het systeem houdt rekening met alle combinaties."),
        ("Wordt rekening gehouden met religieuze dieetwensen?",
         "Ja, je kunt aangeven of je halal, vegetarisch, veganistisch of andere dieetvoorkeuren hebt. Deze worden meegenomen in de filtering."),
        ("Kunnen jullie helpen bij gewichtsverlies?",
         "We tonen voedingswaarden en calorieën per recept, maar een persoonlijk dieetplan voor gewichtsverlies moet je met een diëtist bespreken."),
    ],
    "technisch": [
        ("Op welke apparaten werkt SuriHealth?",
         "SuriHealth werkt op alle moderne browsers en is geoptimaliseerd voor desktop, tablet en smartphone."),
        ("Werkt SuriHealth offline?",
         "Je kunt opgeslagen recepten en boodschappenlijstjes offline bekijken, maar een actieve internetverbinding is nodig om nieuwe data op te halen."),
        ("Hoe vaak wordt de receptendatabase bijgewerkt?",
         "We voegen maandelijks nieuwe recepten toe en controleren bestaande recepten op actualiteit."),
    ],
    "support": [
        ("Hoe kan ik contact opnemen?",
         "Via het contactformulier op de contactpagina of door een e-mail te sturen naar support@surihealth.nl."),
        ("Kunnen jullie helpen met medische vragen?",
         "Voor medische vragen verwijzen wij je altijd naar je behandelend arts of een gekwalificeerde zorgverlener."),
        ("Accepteren jullie feedback?",
         "Zeker! Jouw feedback helpt ons SuriHealth verder te verbeteren. Gebruik het contactformulier om suggesties door te geven."),
    ],
}