"""Definitioner av tool schemas för AI-extraktion."""

EXTRACTION_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "extract_organization",
            "description": "Extrahera organisationsinformation från texten",
            "parameters": {
                "type": "object",
                "properties": {
                    "organization": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "address": {"type": "string", "nullable": True},
                            "phone": {"type": "string", "nullable": True},
                            "email": {"type": "string", "nullable": True},
                            "org_number": {"type": "string", "nullable": True}
                        },
                        "required": ["name"],
                        "additionalProperties": False
                    }
                },
                "required": ["organization"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "extract_users",
            "description": "Extrahera användarinformation från texten. Namn ska anges med stor första bokstav, resten små.",
            "parameters": {
                "type": "object",
                "properties": {
                    "users": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "first_name": {"type": "string"},
                                "last_name": {"type": "string"},
                                "email": {"type": "string"},
                                "phone": {"type": "string", "nullable": True},
                                "title": {"type": "string", "nullable": True},
                                "comment": {"type": "string", "nullable": True}
                            },
                            "required": ["first_name", "last_name", "email"],
                            "additionalProperties": False
                        }
                    }
                },
                "required": ["users"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "extract_animals",
            "description": "Spara information om djur som finns i texten. Anropa bara om det finns djur listade i texten.",
            "parameters": {
                "type": "object",
                "properties": {
                    "animals": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "type": {"type": "string", "nullable": True},
                                "description": {"type": "string", "nullable": True}
                            },
                            "required": ["name"],
                            "additionalProperties": False
                        }
                    }
                },
                "required": ["animals"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "extract_permissions",
            "description": "Extrahera behörighetsinformation från texten",
            "parameters": {
                "type": "object",
                "properties": {
                    "permissions": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "user_email": {"type": "string"},
                                "permission_type": {"type": "string"},
                                "description": {"type": "string", "nullable": True}
                            },
                            "required": ["user_email", "permission_type"],
                            "additionalProperties": False
                        }
                    }
                },
                "required": ["permissions"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "extract_animal_connections",
            "description": "Extrahera kopplingar mellan användare och djur från texten",
            "parameters": {
                "type": "object",
                "properties": {
                    "connections": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "user_email": {"type": "string"},
                                "animal_name": {"type": "string"},
                                "connection_type": {"type": "string"}
                            },
                            "required": ["user_email", "animal_name", "connection_type"],
                            "additionalProperties": False
                        }
                    }
                },
                "required": ["connections"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "extract_locations",
            "description": "Extrahera platsinformation från texten",
            "parameters": {
                "type": "object",
                "properties": {
                    "locations": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "description": {"type": "string", "nullable": True}
                            },
                            "required": ["name"],
                            "additionalProperties": False
                        }
                    }
                },
                "required": ["locations"],
                "additionalProperties": False
            }
        }
    }
] 