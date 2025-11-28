"""
Task Manager - Parse prompts and manage tasks
"""

import json
import os
from datetime import datetime, timedelta
import re

TASKS_FILE = "tasks.json"

def load_tasks():
    """Load tasks from file"""
    try:
        if os.path.exists(TASKS_FILE):
            with open(TASKS_FILE, "r") as f:
                return json.load(f)
        return {"tasks": []}
    except:
        return {"tasks": []}

def save_tasks(tasks_data):
    """Save tasks to file"""
    try:
        with open(TASKS_FILE, "w") as f:
            json.dump(tasks_data, f, indent=2)
        return True
    except:
        return False

def parse_tasks_from_prompt(prompt, groq_response=None):
    """
    Parse tasks from a prompt using Groq response or pattern matching
    Returns list of task dictionaries
    """
    tasks = []
    
    # If Groq response is provided, try to extract structured data
    if groq_response:
        # Look for JSON in response
        try:
            import json
            start = groq_response.find('{')
            end = groq_response.rfind('}') + 1
            if start >= 0 and end > start:
                data = json.loads(groq_response[start:end])
                if isinstance(data, dict) and "tasks" in data:
                    return data["tasks"]
        except:
            pass
    
    # Pattern matching for common task formats
    prompt_lower = prompt.lower()
    
    # Look for time patterns
    time_patterns = [
        r'(\d{1,2}):(\d{2})\s*(am|pm)',
        r'(\d{1,2})\s*(am|pm)',
        r'at\s+(\d{1,2}):?(\d{2})?\s*(am|pm)?',
        r'(\d{1,2})\s*(o\'?clock|oclock)',
    ]
    
    # Look for date patterns
    date_keywords = {
        'today': 0,
        'tomorrow': 1,
        'day after tomorrow': 2,
        'next week': 7,
        'monday': None, 'tuesday': None, 'wednesday': None,
        'thursday': None, 'friday': None, 'saturday': None, 'sunday': None
    }
    
    # Split by common separators
    sentences = re.split(r'[,\n]|and\s+', prompt)
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence or len(sentence) < 5:
            continue
        
        # Try to extract time
        task_time = None
        task_date = None
        
        # Extract time
        for pattern in time_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                hour = int(match.group(1))
                minute = int(match.group(2)) if len(match.groups()) > 1 and match.group(2) else 0
                am_pm = match.group(3).lower() if len(match.groups()) > 2 and match.group(3) else None
                
                if am_pm == 'pm' and hour != 12:
                    hour += 12
                elif am_pm == 'am' and hour == 12:
                    hour = 0
                
                task_time = f"{hour:02d}:{minute:02d}"
                break
        
        # Extract date
        base_date = datetime.now()
        for keyword, days in date_keywords.items():
            if keyword in sentence.lower():
                if days is not None:
                    task_date = (base_date + timedelta(days=days)).date()
                else:
                    # Day of week - find next occurrence
                    day_idx = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'].index(keyword)
                    current_day = base_date.weekday()
                    days_ahead = (day_idx - current_day) % 7
                    if days_ahead == 0:
                        days_ahead = 7
                    task_date = (base_date + timedelta(days=days_ahead)).date()
                break
        
        if not task_date:
            task_date = base_date.date()
        
        # Extract task description (remove time/date words)
        task_desc = sentence
        task_desc = re.sub(r'\d{1,2}:\d{2}\s*(am|pm)', '', task_desc, flags=re.IGNORECASE)
        task_desc = re.sub(r'\d{1,2}\s*(am|pm)', '', task_desc, flags=re.IGNORECASE)
        task_desc = re.sub(r'at\s+\d{1,2}', '', task_desc, flags=re.IGNORECASE)
        task_desc = re.sub(r'\b(today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b', '', task_desc, flags=re.IGNORECASE)
        task_desc = re.sub(r'\b(and|will|play|study|do)\b', '', task_desc, flags=re.IGNORECASE)
        task_desc = task_desc.strip()
        
        if task_desc:
            # Combine date and time
            if task_time:
                datetime_str = f"{task_date} {task_time}:00"
            else:
                datetime_str = f"{task_date} 00:00:00"
            
            tasks.append({
                "id": len(tasks) + 1,
                "description": task_desc,
                "datetime": datetime_str,
                "status": "pending",
                "created": datetime.now().isoformat()
            })
    
    return tasks

def add_tasks_from_prompt(prompt, groq_response=None):
    """Add tasks parsed from prompt to the task list"""
    tasks_data = load_tasks()
    new_tasks = parse_tasks_from_prompt(prompt, groq_response)
    
    # Add new tasks
    for task in new_tasks:
        # Generate unique ID
        existing_ids = [t.get("id", 0) for t in tasks_data.get("tasks", [])]
        task["id"] = max(existing_ids, default=0) + len(tasks_data.get("tasks", [])) + 1
        tasks_data["tasks"].append(task)
    
    # Sort by datetime
    tasks_data["tasks"].sort(key=lambda x: x.get("datetime", ""))
    
    save_tasks(tasks_data)
    return new_tasks

def update_task(task_id, updates):
    """Update a task"""
    tasks_data = load_tasks()
    for task in tasks_data.get("tasks", []):
        if task.get("id") == task_id:
            task.update(updates)
            save_tasks(tasks_data)
            return True
    return False

def delete_task(task_id):
    """Delete a task"""
    tasks_data = load_tasks()
    tasks_data["tasks"] = [t for t in tasks_data.get("tasks", []) if t.get("id") != task_id]
    save_tasks(tasks_data)
    return True

