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
- Skärmen ska vara fast delad i två delar (50/50):
    - En del där onboardingpersonen kan se vad som ska importeras ("Inputdelen")
    - En del där onboardingpersonen kan göra korrigeringar och godkänna ("Outputdelen")

Teknikval
- AI-modell: 'gpt-4o' (från OpenAI 2025-01-18). Inga begränsningar på antal tokens.
- Språk: Python
- Webbserver: Flask
- Databas: Ingen, all data ska lagras i frontend under importprocessen. Efter att onboardingpersonen har godkänt så ska data skickas till systemet och behövs inte längre i frontend.
- venv: Använd venv för att hantera beroenden.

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

Informationen som skickas till systemet via tool-calls ska sedan visas för onboardingpersonen.

### 5. Skapande av objekt i systemet

När onboardingpersonen har validerat och korrigerat informationen så ska denna skickas till systemet via befintligt API.

### 6. Skicka email till användare

När onboardingen är avslutad ska alla nya användare få ett mail med sina uppgifter och en uppmaning att byta lösenord. E-posttjänsten som ska användas är 'SendGrid'. Sätt upp mallar.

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

## Implementationsplan

### Fas 1: Grundläggande Projektstruktur (1-2 dagar)
- Sätt upp Flask-projekt med grundläggande mappstruktur
- Implementera grundläggande routing och felhantering
- Skapa bas-templates med Bootstrap för responsiv design
- Implementera den delade skärmlayouten (50/50)

### Fas 2: Filhantering och Textextraktion (2-3 dagar)
- Implementera filuppladdning med stöd för flera filer
- Skapa parsers för olika filformat (Excel, Word, PDF, Text)
- Implementera text-area för manuell inmatning
- Utveckla logik för att sammanställa all input till en "importtext"
- Implementera förhandsgranskning av uppladdade filer

### Fas 3: AI-Integration och Dataextraktion (3-4 dagar)
- Sätt upp OpenAI API-integration
- Utveckla prompts för varje datakategori
- Implementera tool-calls systemet
- Skapa datamodeller för strukturerad information
- Implementera validering av extraherad data
- Utveckla felhantering för AI-responses

### Fas 4: Användargränssnitt för Validering (2-3 dagar)
- Skapa interaktiva formulär för validering av extraherad data
- Implementera realtidsvalidering
- Utveckla redigeringsmöjligheter för all data
- Implementera automatisk ID-generering (O1, A1, D1, etc.)
- Skapa översiktsvyer för alla datakategorier

### Fas 5: API-Integration och E-post (2-3 dagar)
- Implementera integration mot befintligt PreVet API
- Sätt upp SendGrid integration
- Skapa e-postmallar
- Implementera notifieringssystem för kund/sälj/ekonomi
- Utveckla felhantering och återförsök för API-anrop

### Fas 6: Testing och Kvalitetssäkring (2-3 dagar)
- Utveckla enhetstester
- Implementera integrationstester
- Utför användbarhetstester
- Optimera prestanda
- Dokumentera systemet

### Tekniska Detaljer

#### Frontend
- Bootstrap för responsiv design
- JavaScript för dynamisk datahantering
- AJAX för asynkron kommunikation med backend

#### Backend
- Flask för API och webbserver
- OpenAI API för textanalys
- SendGrid för e-posthantering
- Pythons inbyggda bibliotek för filhantering
- pandas för Excel-hantering
- PyPDF2 för PDF-hantering

#### Säkerhet
- CSRF-skydd
- Input validering
- Säker filhantering
- API-nyckelhantering via miljövariabler

#### Dataflöde
1. Frontend → Filuppladdning/Textinmatning
2. Backend → Textextraktion och normalisering
3. AI → Strukturerad dataextraktion
4. Frontend → Validering och korrigering
5. Backend → API-integration och e-postutskick

Uppskattad total utvecklingstid: 12-18 arbetsdagar