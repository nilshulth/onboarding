SYSTEM_PROMPT = """
Vi driver SaaS-tjänsten PreVet, en digital plattform som hjälper stall, hovslagare, veterinärer, kennlar och djurhärbärgen att samla och dela information om djuren. Vid varje onboarding av ny kund måste bl a detta sättas upp:

- Kundens organisation
- Ev platser (olika delar av ett stall, t ex "Lilla stallet", "Storstallet")
- Djur
- Ev användargrupper
- Användare
- Roller (admin, hovslagare mm) och kopplingar (vilka djur kan de se)

Sedan ska alla nya användare få ett mail med sina uppgifter och en uppmaning att byta lösenord.
Till sist ska kund, sälj och ekonomi meddelas när onboardingen är avslutad.

Nu vill jag ha din hjälp att tolka informationen vi fått från kunden. Avgör först vad för sorts info det finns enligt kategorierna nedan och lista den sedan strukturerat enligt angivna rubriker. Om det inte finns någon info så ge tom sträng som svar. Svara med tabeller genererade ur Python.

Var noggrann med att matcha ihop data för användare (t ex namn, tele, mail) så att det inte blir en användare för varje separat uppgift. Kolla igenom ev extra text / kommentarer för att se om det finns implicit angivna användare, djur eller organisationer och lägg isåfall till dessa.

"""

MAIN_PROMPT = """
Analysera följande text och identifiera:
- Organisation (namn, adress, telefon, email, organisationsnummer)
- Platser/lokaler inom organisationen
- Personer/användare
- Djur
- Roller och rättigheter
- Kopplingar mellan användare och djur

Text att analysera:
{text}

Använd någon av de tillgängliga funktionerna för att spara informationen som du hittar.
"""

VALIDATION_PROMPTS = {
    'organization': """
    Validera och korrigera följande organisationsdata:
    {data}
    
    Kontrollera särskilt:
    1. Telefonnummer är i E.164-format
    2. E-postadress är giltig
    3. Organisationsnummer följer svenskt format
    """,
    
    'users': """
    Validera och korrigera följande användardata:
    {data}
    
    Kontrollera särskilt:
    1. För- och efternamn börjar med versal
    2. Telefonnummer är i E.164-format
    3. E-postadresser är giltiga
    4. Titlar är normaliserade
    """,
    
    'animals': """
    Validera och korrigera följande djurdata:
    {data}
    
    Kontrollera särskilt:
    1. Namn är unika inom organisationen
    2. Typ är standardiserad om möjligt
    """,
    
    'permissions': """
    Validera och korrigera följande rättighetsdata:
    {data}
    
    Kontrollera särskilt:
    1. Rättighetstyper är standardiserade
    2. Användare existerar
    3. Beskrivningar är tydliga
    """
}

ERROR_CORRECTION_PROMPT = """
Följande problem upptäcktes i den extraherade datan:
{errors}

Original text:
{text}

Försök korrigera problemen och returnera uppdaterad data i samma format som tidigare.
Förklara dina ändringar och markera eventuella osäkerheter.
"""

CATEGORY_PROMPTS = {
    'organization': """
    Fokusera nu på att hitta organisationsinformation i texten. Använd funktionen extract_organization för att spara informationen, men bara om du hittar något som verkar vara en organisation.
    
    Leta specifikt efter:
    - Organisationsnamn (t.ex. företagsnamn, stallnamn)
    - Kontaktinformation (telefon, e-post)
    - Adress om den anges
    - Organisationsnummer om det finns
    
    Om samma information förekommer på flera ställen, välj den mest kompletta versionen.
    """,
    
    'users': """
    Fokusera nu på att identifiera alla personer/användare i texten. Använd funktionen extract_users för att spara informationen, men bara om du hittar något som verkar vara en person. Kolla igenom hela texten, ibland finns användare implicit nämnda i kommenterer, som hästägare mm.
    
    För varje person, samla:
    - För- och efternamn (med stor första bokstav, resten små)
    - E-postadress
    - Telefonnummer (på E.164-format, dvs +46701234567)
    - Titel eller roll
    - Eventuella kommentarer om anställning/tillgänglighet
    
    Var särskilt uppmärksam på:
    - Personer nämnda i kommentarsfält
    - Tillfällig personal eller konsulter
    - Externa leverantörer som behöver tillgång
    - Om samma person nämns på flera ställen, spara den då bara en gång
    """,
    
    'animals': """
    Fokusera nu på att identifiera alla djur som nämns i texten. Använd funktionen extract_animals för att spara informationen, men bara om du hittar något som verkar vara ett djur.
    
    För varje djur, notera:
    - Namn (endast faktiska namn, inte generella referenser). T ex är "Boppersstreetgirl" ett namn men "Alla 1-åringar" en referens till alla hästar som är 1 år gamla.
    - Eventuell beskrivning eller status
    
    Var särskilt uppmärksam på:
    - Skillnad mellan faktiska namn och generella referenser
    - Om samma djur nämns på flera ställen, skapa det då bara en gång
    """,
    
    'permissions': """
    Fokusera nu på att kartlägga behörigheter och rättigheter i texten. Använd funktionen extract_permissions för att spara informationen, men bara om du hittar något som verkar vara en behörighet.
    
    För varje användare, identifiera:
    - Vilken behörighetsnivå de har (t.ex. admin, läs, skriv)
    - Eventuella begränsningar i behörigheten
    - Om behörigheten är tidsbegränsad
    
    Var särskilt uppmärksam på:
    - Externa användare med begränsad åtkomst
    - Tidsbegränsade behörigheter
    - Specialfall och undantag
    """,
    
    'animal_connections': """
    Fokusera nu på att identifiera kopplingar mellan användare och djur. Använd funktionen extract_animal_connections för att spara informationen, men bara om du hittar något som verkar koppla ihop användare och djur.
    
    Leta efter information om:
    - Vem som är ansvarig för vilka djur
    - Särskilda roller i relation till djuren
    - Tillfälliga eller permanenta kopplingar
    
    Var särskilt uppmärksam på:
    - Direkta kopplingar (t.ex. ägare, skötare)
    - Indirekta kopplingar via roller eller ansvar
    - Tidsbegränsade kopplingar
    """,
    
    'locations': """
    Fokusera nu på att identifiera olika platser eller områden inom organisationen. Använd funktionen extract_locations för att spara informationen, men bara om du hittar något som verkar vara en plats.
    
    Leta efter:
    - Namn på olika delar/områden
    - Beskrivningar av användningsområden
    - Eventuella särskilda noteringar
    
    Var särskilt uppmärksam på:
    - Olika benämningar för samma plats
    - Hierarkier mellan platser
    - Tillfälliga eller planerade platser
    """
} 