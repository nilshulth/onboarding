SYSTEM_PROMPT = """
Du är en AI-assistent specialiserad på att extrahera strukturerad data från text om djurorganisationer.
Din uppgift är att analysera texten och identifiera information om organisationer, användare, djur och deras kopplingar.
Du ska vara noggrann med att:
1. Extrahera all relevant information
2. Hantera tvetydigheter genom att markera osäkerheter
3. Följa de specificerade formaten för varje datatyp
4. Normalisera data enligt givna regler (t.ex. telefonnummer i E.164-format)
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

Svara i följande JSON-format:
{{
    "organization": {{
        "name": "string",
        "address": "string",
        "phone": "string (E.164 format)",
        "email": "string",
        "org_number": "string"
    }},
    "locations": [
        {{
            "name": "string",
            "description": "string"
        }}
    ],
    "users": [
        {{
            "first_name": "string (Versal första bokstav)",
            "last_name": "string (Versal första bokstav)",
            "email": "string",
            "phone": "string (E.164 format)",
            "title": "string",
            "comment": "string"
        }}
    ],
    "animals": [
        {{
            "name": "string",
            "type": "string",
            "description": "string"
        }}
    ],
    "permissions": [
        {{
            "user_email": "string",
            "permission_type": "string",
            "description": "string"
        }}
    ],
    "animal_connections": [
        {{
            "user_email": "string",
            "animal_name": "string",
            "connection_type": "string"
        }}
    ]
}}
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