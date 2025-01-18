# AutoImport – PreVet onboarding

PreVet är en SaaS-tjänst som hjälper stall, hovslagare, veterinärer, kennlar och djurhärbärgen att samla och dela information om djuren. Säljprocessen är följande:
- Vi får kontakt med en ny kund och tar samtal med kunden och demo
- Vi skickar offert / kontrakt via Scrive
- Kunden signerar och vi får ett bekräftelsemail
- Vi skickar kund till onboarding och ber kunden att fylla i information om organisationen, platser, djur, användargrupper, användare, roller och kopplingar.
- I dagsläget kommer denna information på väldigt olika format (Excel, Word, PDF, text, etc) och det tar lång tid att manuellt mata in denna i systemet (via vårt webbgränssnitt).
- När användare har skapats skickas de ett mail med sina uppgifter och en uppmaning att byta lösenord.
- När onboardingen är avslutad ska kund, sälj och ekonomi meddelas.

Detta projekt (AutoImport) är att bygga ett system som kan ta emot denna information, extrahera den, låta PreVets onboardingpersonal validera och korrigera den och sedan automatiskt skapa de nya objekten i systemet.

## Flöde

1. Kund skickar in ett mail, en fil eller text med informationen till PreVet onboarding.
2. PreVet onboardingpersonen laddar upp filen till AutoImport.
3. AutoImport läser in filen och extraherar informationen.
4. PreVets onboardingpersonal gör ev korrigeraringar av informationen och godkänner.
5. Systemet skapar de nya objekten i systemet.
6. När användare har skapats skickas de ett mail med sina uppgifter och en uppmaning att byta lösenord.
7. När onboardingen är avslutad ska kund, sälj och ekonomi meddelas.

Följande information ska skapas:
- Kundens organisation (namn, adress, telefon, email, orgnr)
- Ev platser (olika delar av ett stall, t ex "Lilla stallet", "Storstallet")
- Djur
- Ev användargrupper
- Användare
- Roller (admin, hovslagare mm) och kopplingar (vilka djur kan de se)

## Detaljer

Allmänt om UX
- Skärmen ska vara delad i två lika stora, fasta delar (50/50):
    - En del där onboardingpersonen kan se vad som ska importeras ("Inputdelen")
    - En del där onboardingpersonen kan göra korrigeringar och godkänna ("Outputdelen")
- Alla kategorier (organisation, användare, rättigheter, djur) ska visas samtidigt i outputdelen

Teknikval
- AI-modell: gpt-4o (från OpenAI)
    - API-nyckel ska lagras i .env-fil
- Språk: Python
- Webbserver: Flask
- Databas: Ingen, all data ska lagras i frontend under importprocessen. Efter att onboardingpersonen har godkänt så ska data skickas till systemet och behövs inte längre i frontend.

### 1. Input från kund

Exempel på input från kund finns i mappen 'exempel'.

### 2. Uppladdning till AutoImport

När kunden har skickat in sin information så ska denna laddas upp till AutoImport.
Det ska vara en webbsida där onboardingpersonen ska kunna:
- Ladda upp flera filer samtidigt
- Klippa in text från filer / mail
- Format som ska stödjas:
    - Excel
    - Word
    - PDF
    - Text
- Sätt samman innehållet i filerna till en enda text ("importtexten") och visa denna så onboardingpersonen kan se vad som ska importeras.

### 3. Extrahering av information

För att extrahera informationen ska en AI-modell användas. "importtexten" ska skickas till modellen och denna ska returnera en strukturerad text med informationen genom att använda tool-calls. Ett tool-call ska användas för varje kategori (se nedan för kategorierna). För varje tool-call ska en prompt skickas till modellen som beskriver vad som ska göras. Det ska vara en prompt för varje kategori. Det ska dessutom finnas en "för-prompt" som beskriver för modellen vad som ska göras på hög nivå.

### 4. Validering av information

Informationen som skickas till systemet via tool-calls ska sedan visas för onboardingpersonen. Följande validering ska implementeras:
- Telefonnummer ska valideras mot E.164-standarden och korrigeras om det inte är korrekt formaterat
- Email-adresser ska valideras mot standardformat och korrigeras om det inte är korrekt formaterat
- Varning ska visas för eventuella dubbletter av email-adresser (används som användarnamn)
- Validering av format för namn, titlar etc enligt specifikation under "Kategorierna"

### 5. Skapande av objekt i systemet

När onboardingpersonen har validerat och korrigerat informationen så ska denna skickas till systemet.

### 6. Skicka email till användare

När onboardingen är avslutad ska alla nya användare få ett mail med sina uppgifter och en uppmaning att byta lösenord.

### 7. Meddela kund, sälj och ekonomi

När onboardingen är avslutad ska kund, sälj och ekonomi meddelas.


## Kategorierna

### ORGANISATION

Namn: <sträng>
ID: <O-heltal> [Importera inte från inputdata, generera löpnr istället: O1, O2, ...]

### ANVÄNDARE

Förnamn: <sträng> [Versal första bokstav, gemena övriga]
Efternamn: <sträng> [Versal första bokstav, gemena övriga]
Email: <sträng>
Telefonnr: <sträng> [Använd standarden E.164 för formatering, eg +46708108070]
Titel: <sträng> [Versal första bokstav, gemena övriga]
Kommentar: <sträng> [Övrig info gällande användaren som inte passar in i övriga kategorier]
ID: <A-heltal> [Importera inte från inputdata, generera löpnr istället: A1, A2, ...]
ID-Org: <O-heltal> [Referera till de nyss listade organisationerna med deras löpnr]

### RÄTTIGHETER

ID: <A-heltal> [Referera till de nyss listade användarna med deras löpnr]
Rättighet: <sträng>

### DJUR

ID: <D-heltal> [Importera inte från inputdata, generera löpnr istället: D1, D2, ...]
Namn: <sträng>

### DJURKOPPLING

ID-Djur: <D-heltal> [Referera till de nyss listade djuren med deras löpnr]
ID: <A-heltal> [Referera till de nyss listade användarna med deras löpnr]

## Implementationsplan (fas 1)

### Fas 1.1: Grundläggande projektstruktur
1. Sätt upp grundläggande Flask-projekt
2. Implementera filuppladdning och textinmatning
3. Skapa grundläggande UI med 50/50 delad skärm
4. Implementera .env-hantering för API-nyckel

### Fas 1.2: AI-integration
1. Implementera OpenAI API-integration
2. Skapa prompts för varje kategori
3. Implementera tool-calls för dataextraktion
4. Testa och finjustera prompts med exempeldata

### Fas 1.3: Datahantering och validering
1. Implementera datastruktur för extraherad information
2. Skapa valideringslogik för:
   - Telefonnummer (E.164)
   - Email-adresser
   - Namn- och titelformatering
   - Dubblettkontroll
3. Implementera felmeddelanden och varningar
4. Skapa redigeringsmöjligheter i outputdelen

### Fas 1.4: Testning och kvalitetssäkring
1. Testa med alla exempelfiler
2. Implementera felhantering
3. Optimera användargränssnittet
4. Dokumentera koden