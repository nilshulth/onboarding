from dataclasses import dataclass
from typing import Optional, List

@dataclass
class Organization:
    """Representerar en organisation."""
    id: str  # O1, O2, etc.
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    org_number: Optional[str] = None

@dataclass
class User:
    """Representerar en användare."""
    id: str  # A1, A2, etc.
    first_name: str
    last_name: str
    email: str
    org_id: str
    phone: Optional[str] = None
    title: Optional[str] = None
    comment: Optional[str] = None

@dataclass
class Animal:
    """Representerar ett djur."""
    id: str  # D1, D2, etc.
    name: str
    type: Optional[str] = None
    description: Optional[str] = None

@dataclass
class Permission:
    """Representerar en användares rättighet."""
    user_id: str
    permission_type: str
    description: Optional[str] = None

@dataclass
class AnimalConnection:
    """Representerar en koppling mellan användare och djur."""
    animal_id: str
    user_id: str
    connection_type: Optional[str] = None

@dataclass
class Location:
    """Representerar en plats (t.ex. del av ett stall)."""
    name: str
    org_id: str
    description: Optional[str] = None

@dataclass
class ExtractedData:
    """Container för all extraherad data."""
    organization: Organization
    users: List[User]
    animals: List[Animal]
    permissions: List[Permission]
    animal_connections: List[AnimalConnection]
    locations: List[Location]
    
    def to_dict(self):
        """Konverterar data till ett dictionary-format."""
        return {
            'organization': vars(self.organization),
            'users': [vars(user) for user in self.users],
            'animals': [vars(animal) for animal in self.animals],
            'permissions': [vars(perm) for perm in self.permissions],
            'animal_connections': [vars(conn) for conn in self.animal_connections],
            'locations': [vars(loc) for loc in self.locations]
        } 