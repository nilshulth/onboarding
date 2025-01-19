import os
import json
import logging
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional
from openai import AsyncOpenAI
from dotenv import load_dotenv
from .models import (
    Organization, User, Animal, Permission,
    AnimalConnection, Location, ExtractedData
)
from .schemas import EXTRACTION_TOOLS
from .prompts import SYSTEM_PROMPT, MAIN_PROMPT, CATEGORY_PROMPTS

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
        
        data = {}
        
        # Steg 1: Extrahera grundläggande entiteter
        logger.info("Extraherar grundläggande entiteter")
        base_tools = [
            tool for tool in EXTRACTION_TOOLS 
            if tool["function"]["name"] in [
                "extract_organization", 
                "extract_users",
                "extract_animals",
                "extract_locations"
            ]
        ]
        
        # Kör grundläggande extraktioner parallellt
        extraction_tasks = []
        for tool in base_tools:
            task = self._extract_with_tool(text, tool)
            extraction_tasks.append(task)
        
        base_results = await asyncio.gather(*extraction_tasks)
        for result in base_results:
            if isinstance(result, dict):
                data.update(result)
        
        # Steg 2: Extrahera relationer med kontext
        logger.info("Extraherar relationer med kontext från grunddata")
        context = {
            "users": [
                {"email": user.get("email"), "name": f"{user.get('first_name')} {user.get('last_name')}"} 
                for user in data.get("users", [])
            ],
            "animals": [
                {"name": animal.get("name"), "type": animal.get("type")} 
                for animal in data.get("animals", [])
            ]
        }
        
        relation_tools = [
            tool for tool in EXTRACTION_TOOLS 
            if tool["function"]["name"] in [
                "extract_permissions",
                "extract_animal_connections"
            ]
        ]
        
        # Uppdatera system prompt med kontext för relationerna
        context_prompt = f"""Du är en AI-assistent specialiserad på att extrahera strukturerad data från text.
Använd följande kontext för att matcha relationer:

Tillgängliga användare:
{json.dumps(context['users'], indent=2, ensure_ascii=False)}

Tillgängliga djur:
{json.dumps(context['animals'], indent=2, ensure_ascii=False)}

Använd ENDAST e-postadresser och namn som finns i listan ovan när du skapar kopplingar."""
        
        # Extrahera relationer sekventiellt för att undvika konflikter
        for tool in relation_tools:
            result = await self._extract_with_tool(text, tool, context_prompt)
            if isinstance(result, dict):
                data.update(result)
        
        # Konvertera till dataklasser
        logger.info("Konverterar till dataklasser")
        result = self._convert_to_models(data)
        logger.info(f"Dataextraktion klar. Hittade: {len(result.users)} användare, {len(result.animals)} djur")
        
        return result
    
    async def _extract_with_tool(self, text: str, tool: Dict[str, Any], system_prompt: str = None) -> Dict[str, Any]:
        """Extraherar data med ett specifikt tool."""
        try:
            tool_name = tool["function"]["name"]
            logger.info(f"Extraherar data med {tool_name}")
            ai_logger.info(f"\n=== EXTRAKTION MED {tool_name.upper()} ===")
            
            # Hämta kategorispecifik prompt
            category = tool_name.replace('extract_', '')
            category_prompt = CATEGORY_PROMPTS.get(category, '')
            
            # Kombinera prompts
            if system_prompt is None:
                system_prompt = SYSTEM_PROMPT
            
            combined_prompt = f"{system_prompt}\n\n{MAIN_PROMPT.format(text=text)}\n\n{category_prompt}"
            
            messages = [
                {"role": "system", "content": combined_prompt},
                {"role": "user", "content": text}
            ]
            
            ai_logger.info("Skickar följande meddelanden till OpenAI:")
            for msg in messages:
                ai_logger.info(f"\n[{msg['role'].upper()}]:\n{msg['content']}")
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=[tool],
                tool_choice={"type": "function", "function": {"name": tool_name}},
                temperature=0.1
            )
            
            # Extrahera resultat från tool call
            tool_call = response.choices[0].message.tool_calls[0]
            result = json.loads(tool_call.function.arguments)
            
            ai_logger.info(f"\n[TOOL CALL RESULTAT]:\n{json.dumps(result, indent=2, ensure_ascii=False)}\n")
            
            return result
            
        except Exception as e:
            error_msg = f"Fel vid extraktion med {tool_name}: {str(e)}"
            logger.error(error_msg)
            ai_logger.error(f"\n[ERROR]: {error_msg}")
            return {}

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
        for conn_data in data.get('connections', []):  # Notera: 'connections' istället för 'animal_connections'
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