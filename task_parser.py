"""
Task Parser - Uses Groq to parse natural language and extract tasks
"""

from groq_interface import get_groq_response
import json
import re
from datetime import datetime, timedelta

def parse_tasks_with_groq(prompt):
    """
    Use Groq to parse natural language and extract tasks with dates/times
    For schedule requests (like football matches), Groq should provide the actual schedule
    Returns list of tasks
    """
    groq_prompt = f"""You are a helpful assistant. The user said: "{prompt}"

If this is a request for schedules, matches, games, events, or tasks:
1. If it's about sports matches/events, provide the actual schedule with dates and times
2. Extract ALL individual items (matches, games, events, tasks) mentioned
3. For each item, provide:
   - description: clear description (e.g., "Egypt vs Gabon", "Watch match: Egypt vs Gabon")
   - datetime: date and time in format "YYYY-MM-DD HH:MM:SS" (use actual dates from current knowledge or reasonable dates)
   - status: "pending"

Return ONLY a JSON array of tasks. Example format:
[
  {{"description": "Watch match: Egypt vs Gabon", "datetime": "2025-11-22 17:00:00", "status": "pending"}},
  {{"description": "Watch match: Egypt vs [opponent]", "datetime": "2025-11-25 19:00:00", "status": "pending"}}
]

If you cannot find actual schedule information, still extract tasks from the prompt and use reasonable dates.
If no specific date is mentioned, use dates starting from tomorrow. If no time is mentioned, use 18:00:00 (6pm).
"""
    
    try:
        result = get_groq_response(groq_prompt)
        response = result.get("response", "")
        
        # Try to extract JSON from response
        try:
            start = response.find('[')
            end = response.rfind(']') + 1
            if start >= 0 and end > start:
                tasks = json.loads(response[start:end])
                if isinstance(tasks, list):
                    # Validate and fix tasks
                    for task in tasks:
                        if "datetime" not in task:
                            task["datetime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        elif isinstance(task["datetime"], str):
                            # Ensure proper format
                            try:
                                # Try to parse and reformat
                                dt = datetime.strptime(task["datetime"], "%Y-%m-%d %H:%M:%S")
                                task["datetime"] = dt.strftime("%Y-%m-%d %H:%M:%S")
                            except:
                                # If parsing fails, use current datetime
                                task["datetime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        if "status" not in task:
                            task["status"] = "pending"
                    return tasks
        except:
            pass
        
        # Fallback: try pattern matching
        return _parse_tasks_fallback(prompt)
        
    except Exception as e:
        return _parse_tasks_fallback(prompt)

def _parse_tasks_fallback(prompt):
    """Fallback parser using pattern matching"""
    tasks = []
    prompt_lower = prompt.lower()
    
    # Split by common separators
    parts = re.split(r'[,\n]|and\s+', prompt)
    
    base_date = datetime.now()
    
    for part in parts:
        part = part.strip()
        if not part or len(part) < 3:
            continue
        
        # Extract time
        time_match = re.search(r'(\d{1,2}):?(\d{2})?\s*(am|pm)', part, re.IGNORECASE)
        hour = 0
        minute = 0
        
        if time_match:
            hour = int(time_match.group(1))
            if time_match.group(2):
                minute = int(time_match.group(2))
            am_pm = time_match.group(3).lower() if time_match.group(3) else None
            
            if am_pm == 'pm' and hour != 12:
                hour += 12
            elif am_pm == 'am' and hour == 12:
                hour = 0
        else:
            # Try 24-hour format
            time_match = re.search(r'(\d{1,2}):(\d{2})', part)
            if time_match:
                hour = int(time_match.group(1))
                minute = int(time_match.group(2))
        
        # Extract date
        task_date = base_date.date()
        if 'tomorrow' in part.lower():
            task_date = (base_date + timedelta(days=1)).date()
        elif 'today' in part.lower():
            task_date = base_date.date()
        
        # Extract description
        desc = part
        desc = re.sub(r'\d{1,2}:?\d{0,2}\s*(am|pm)', '', desc, flags=re.IGNORECASE)
        desc = re.sub(r'\b(tomorrow|today|at)\b', '', desc, flags=re.IGNORECASE)
        desc = desc.strip()
        
        if desc:
            datetime_str = f"{task_date} {hour:02d}:{minute:02d}:00"
            tasks.append({
                "description": desc,
                "datetime": datetime_str,
                "status": "pending"
            })
    
    return tasks

