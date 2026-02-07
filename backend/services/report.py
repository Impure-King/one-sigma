import os
import json
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class ReportGenerator:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir

    def generate_report(self, agent_logs: List[Dict], persona_name: str) -> str:
        """Generates a Markdown report from agent logs."""
        report_path = os.path.join(self.output_dir, f"report_{persona_name.replace(' ', '_')}.md")
        
        content = f"# UX Report: {persona_name}\n\n"
        content += "## Overview\n"
        content += f"This report logs the interaction session for persona **{persona_name}**.\n\n"
        
        content += "## Session Log\n\n"
        
        for i, log in enumerate(agent_logs):
            step = log.get("step", i + 1)
            action = log.get("action", "Unknown")
            reasoning = log.get("reasoning", "No reasoning provided.")
            screenshot = log.get("screenshot", "")
            
            content += f"### Step {step}\n"
            if screenshot:
                 # Relative path for markdown
                 rel_path = os.path.relpath(screenshot, self.output_dir)
                 content += f"![Screenshot]({rel_path})\n\n"
            
            content += f"**Action**: `{action}`\n\n"
            content += f"**Reasoning**: {reasoning}\n\n"
            content += "---\n\n"
            
        with open(report_path, "w") as f:
            f.write(content)
            
        logger.info(f"Report generated at {report_path}")
        return report_path
