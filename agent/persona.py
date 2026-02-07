import json
import logging
from dataclasses import dataclass, field
from typing import List, Optional

logger = logging.getLogger(__name__)

@dataclass
class Persona:
    name: str
    image_url: Optional[str] = None
    traits: List[str] = field(default_factory=list)
    system_prompt_additions: str = ""
    
    # Behavioral parameters
    patience: int = 5  # 1-10
    technical_level: int = 5 # 1-10

    def to_system_prompt(self) -> str:
        """Generates the system prompt segment for this persona."""
        prompt = f"You are acting as a user named {self.name}.\n"
        if self.traits:
            prompt += f"Your traits are: {', '.join(self.traits)}.\n"
        
        prompt += f"Your technical proficiency level is {self.technical_level}/10.\n"
        prompt += f"Your patience level is {self.patience}/10.\n"
        
        prompt += "\nGOAL: Explore the application and ensure critical paths are functional.\n"
        
        prompt += "\nRESPONSE FORMAT:\n"
        prompt += "You must return a JSON object with the following fields:\n"
        prompt += "- action: 'click', 'type', 'scroll', or 'wait'\n"
        prompt += "- target: [x, y] coordinates for click, or text to type\n"
        prompt += "- reasoning: Brief explanation of why you chose this action based on your persona.\n"
        
        if self.name == "Power User":
            prompt += "\nBEHAVIOR: You prefer shortcuts, advanced settings, and are quick to judge UI latency.\n"
        elif self.name == "Senior User":
            prompt += "\nBEHAVIOR: You typically look for large text, clear contrast, and get confused by hidden menus.\n"
        
        if self.system_prompt_additions:
            prompt += f"\nAdditional Instructions:\n{self.system_prompt_additions}\n"
            
        return prompt

DEFAULT_PERSONAS = {
    "default": Persona(
        name="Average User",
        traits=["Functionality-focused", "Standard pace"],
        technical_level=5,
        patience=5,
        system_prompt_additions="Focus on completing the core task efficiently."
    ),
    "power_user": Persona(
        name="Power User",
        traits=["Explorer", "Fast-paced", "Detail-oriented"],
        technical_level=9,
        patience=8,
        system_prompt_additions="Try to find advanced settings and explore edge cases."
    ),
    "senior": Persona(
        name="Senior User",
        traits=["Cautious", "Slow-paced", "Accessibility-conscious"],
        technical_level=2,
        patience=3,
        system_prompt_additions="If text is small or confusing, express frustration. Prefer simple workflows."
    )
}

def load_persona(name_or_path: str) -> Persona:
    """Loads a persona by name (if default) or from a JSON file path."""
    if name_or_path in DEFAULT_PERSONAS:
        logger.info(f"Loaded default persona: {name_or_path}")
        return DEFAULT_PERSONAS[name_or_path]
    
    try:
        with open(name_or_path, 'r') as f:
            data = json.load(f)
            # Basic validation/mapping
            return Persona(
                name=data.get("name", "Unknown"),
                traits=data.get("traits", []),
                technical_level=data.get("technical_level", 5),
                patience=data.get("patience", 5),
                system_prompt_additions=data.get("system_prompt_additions", "")
            )
    except Exception as e:
        logger.error(f"Failed to load persona from {name_or_path}: {e}")
        logger.warning("Falling back to default persona.")
        return DEFAULT_PERSONAS["default"]
