import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from openai import AsyncOpenAI
from dotenv import load_dotenv
from .models import (
    Organization, User, Animal, Permission,
    AnimalConnection, Location, ExtractedData
)
from .prompts import (
    SYSTEM_PROMPT, MAIN_PROMPT,
    VALIDATION_PROMPTS, ERROR_CORRECTION_PROMPT
)

# Konfigurera loggning för applikation
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Konfigurera separat loggning för AI-konversationer
ai_logger = logging.getLogger('ai_conversations')
ai_logger.setLevel(logging.DEBUG)
log_dir = 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
fh = logging.FileHandler(os.path.join(log_dir, f'ai_conversations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'))
fh.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(message)s')
fh.setFormatter(formatter)
ai_logger.addHandler(fh)

# Ladda miljövariabler från .env
load_dotenv()

class AIService:
    """Hanterar kommunikation med OpenAI och dataextraktion."""
    
    def __init__(self):
        """Initierar AI-servicen."""
        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY måste vara satt i miljövariablerna")
            
        logger.info("Initierar OpenAI-klient")
        self.client = AsyncOpenAI(
            api_key=api_key
        )
        self.model = "gpt-4"
    
    async def extract_data(self, text: str) -> ExtractedData:
        """
        Extraherar strukturerad data från text.
        
        Args:
            text (str): Text att analysera
        
        Returns:
            ExtractedData: Extraherad och validerad data
        """
        logger.info("Startar dataextraktion")
        logger.info(f"Textlängd att analysera: {len(text)} tecken")
        ai_logger.info("\n=== STARTAR NY DATAEXTRAKTION ===\n")
        ai_logger.info(f"Input text:\n{text}\n")
        
        # Första extraktionen
        logger.info("Påbörjar initial extraktion")
        raw_data = await self._extract_raw_data(text)
        logger.info("Initial extraktion klar")
        
        # Validera och korrigera data
        logger.info("Påbörjar datavalidering")
        validated_data = await self._validate_data(raw_data, text)
        logger.info("Datavalidering klar")
        
        # Konvertera till dataklasser
        logger.info("Konverterar till dataklasser")
        result = self._convert_to_models(validated_data)
        logger.info(f"Dataextraktion klar. Hittade: {len(result.users)} användare, {len(result.animals)} djur")
        
        return result
    
    async def _extract_raw_data(self, text: str) -> Dict[str, Any]:
        """Gör den initiala dataextraktionen."""
        try:
            logger.info("Skickar förfrågan till OpenAI")
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": MAIN_PROMPT.format(text=text)}
            ]
            
            ai_logger.info("\n=== INITIAL EXTRAKTION ===")
            ai_logger.info("Skickar följande meddelanden till OpenAI:")
            for msg in messages:
                ai_logger.info(f"\n[{msg['role'].upper()}]:\n{msg['content']}")
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.1
            )
            
            # Extrahera JSON från svaret
            content = response.choices[0].message.content
            ai_logger.info(f"\n[ASSISTANT SVAR]:\n{content}\n")
            
            logger.info("Försöker parsa JSON-svar")
            data = json.loads(content)
            logger.info("JSON-parsning lyckades")
            
            # Logga strukturerad data
            ai_logger.info("\nParsad data:")
            ai_logger.info(json.dumps(data, indent=2, ensure_ascii=False))
            
            return data
            
        except Exception as e:
            error_msg = f"Fel vid dataextraktion: {str(e)}"
            logger.error(error_msg)
            ai_logger.error(f"\n[ERROR]: {error_msg}")
            raise AIExtractionError(error_msg)
    
    async def _validate_data(self, data: Dict[str, Any], original_text: str) -> Dict[str, Any]:
        """Validerar och korrigerar extraherad data."""
        errors = []
        ai_logger.info("\n=== VALIDERING ===")
        
        # Validera varje datakategori
        for category, prompt in VALIDATION_PROMPTS.items():
            if category in data:
                try:
                    logger.info(f"Validerar {category}")
                    ai_logger.info(f"\n--- Validerar {category} ---")
                    
                    messages = [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt.format(data=json.dumps(data[category], indent=2))}
                    ]
                    
                    for msg in messages:
                        ai_logger.info(f"\n[{msg['role'].upper()}]:\n{msg['content']}")
                    
                    response = await self.client.chat.completions.create(
                        model=self.model,
                        messages=messages,
                        temperature=0.1
                    )
                    
                    validated_content = response.choices[0].message.content
                    ai_logger.info(f"\n[ASSISTANT SVAR]:\n{validated_content}\n")
                    
                    try:
                        data[category] = json.loads(validated_content)
                        ai_logger.info(f"Validerad {category} data:")
                        ai_logger.info(json.dumps(data[category], indent=2, ensure_ascii=False))
                    except json.JSONDecodeError:
                        error_msg = f"Kunde inte validera {category}"
                        errors.append(error_msg)
                        ai_logger.error(f"\n[ERROR]: {error_msg}")
                        
                except Exception as e:
                    error_msg = f"Valideringsfel för {category}: {str(e)}"
                    errors.append(error_msg)
                    ai_logger.error(f"\n[ERROR]: {error_msg}")
        
        # Om det finns fel, försök korrigera
        if errors:
            try:
                logger.info("Försöker korrigera fel")
                ai_logger.info("\n=== FELKORRIGERING ===")
                
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": ERROR_CORRECTION_PROMPT.format(
                        errors="\n".join(errors),
                        text=original_text
                    )}
                ]
                
                for msg in messages:
                    ai_logger.info(f"\n[{msg['role'].upper()}]:\n{msg['content']}")
                
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.1
                )
                
                corrected_content = response.choices[0].message.content
                ai_logger.info(f"\n[ASSISTANT SVAR]:\n{corrected_content}\n")
                
                try:
                    corrected_data = json.loads(corrected_content)
                    ai_logger.info("Korrigerad data:")
                    ai_logger.info(json.dumps(corrected_data, indent=2, ensure_ascii=False))
                    return corrected_data
                except json.JSONDecodeError:
                    ai_logger.error("\n[ERROR]: Kunde inte parsa korrigerad data")
                    return data
                    
            except Exception as e:
                ai_logger.error(f"\n[ERROR]: Fel vid felkorrigering: {str(e)}")
                return data
        
        return data

    def _convert_to_models(self, data: Dict[str, Any]) -> ExtractedData:
        """Konverterar rådata till dataklasser."""
        logger.info("Konverterar data till modeller")
        ai_logger.info("\n=== KONVERTERING TILL MODELLER ===")
        
        # Generera ID:n
        org_id = "O1"
        
        # Skapa organization
        org_data = data.get('organization', {})
        organization = Organization(
            id=org_id,
            name=org_data.get('name', ''),
            address=org_data.get('address'),
            phone=org_data.get('phone'),
            email=org_data.get('email'),
            org_number=org_data.get('org_number')
        )
        
        # Skapa användare med genererade ID:n
        users = []
        for i, user_data in enumerate(data.get('users', []), 1):
            users.append(User(
                id=f"A{i}",
                first_name=user_data.get('first_name', ''),
                last_name=user_data.get('last_name', ''),
                email=user_data.get('email', ''),
                org_id=org_id,
                phone=user_data.get('phone'),
                title=user_data.get('title'),
                comment=user_data.get('comment')
            ))
        
        # Skapa djur med genererade ID:n
        animals = []
        for i, animal_data in enumerate(data.get('animals', []), 1):
            animals.append(Animal(
                id=f"D{i}",
                name=animal_data.get('name', ''),
                type=animal_data.get('type'),
                description=animal_data.get('description')
            ))
        
        # Skapa rättigheter
        permissions = []
        user_email_to_id = {user.email: user.id for user in users}
        for perm_data in data.get('permissions', []):
            user_email = perm_data.get('user_email')
            if user_email in user_email_to_id:
                permissions.append(Permission(
                    user_id=user_email_to_id[user_email],
                    permission_type=perm_data.get('permission_type', ''),
                    description=perm_data.get('description')
                ))
        
        # Skapa djurkopplingar
        animal_connections = []
        animal_name_to_id = {animal.name: animal.id for animal in animals}
        for conn_data in data.get('animal_connections', []):
            user_email = conn_data.get('user_email')
            animal_name = conn_data.get('animal_name')
            if user_email in user_email_to_id and animal_name in animal_name_to_id:
                animal_connections.append(AnimalConnection(
                    animal_id=animal_name_to_id[animal_name],
                    user_id=user_email_to_id[user_email],
                    connection_type=conn_data.get('connection_type')
                ))
        
        # Skapa platser
        locations = []
        for loc_data in data.get('locations', []):
            locations.append(Location(
                name=loc_data.get('name', ''),
                org_id=org_id,
                description=loc_data.get('description')
            ))
        
        result = ExtractedData(
            organization=organization,
            users=users,
            animals=animals,
            permissions=permissions,
            animal_connections=animal_connections,
            locations=locations
        )
        
        ai_logger.info("\nSlutgiltig konverterad data:")
        ai_logger.info(f"Organisation: {organization}")
        ai_logger.info(f"Användare: {len(users)}")
        ai_logger.info(f"Djur: {len(animals)}")
        ai_logger.info(f"Rättigheter: {len(permissions)}")
        ai_logger.info(f"Djurkopplingar: {len(animal_connections)}")
        ai_logger.info(f"Platser: {len(locations)}")
        
        return result


class AIExtractionError(Exception):
    """Fel som uppstår vid AI-extraktion."""
    pass 