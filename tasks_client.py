"""
Google Tasks API client — create tasks for important emails.
"""


def create_task(service, email: dict, classification: dict):
    """
    Insert a task into the user's default task list.
    Returns the created task dict or None on failure.
    """
    try:
        task_body = {
            "title": email.get("subject", "(no subject)"),
            "notes": (
                f"From: {email.get('from', 'unknown')}\n"
                f"Summary: {classification.get('summary', '')}\n"
                f"Category: {classification.get('category', 'unknown')}\n"
                f"— Auto-created by Gmail Smart Cleaner"
            ),
        }

        created = (
            service.tasks()
            .insert(tasklist="@default", body=task_body)
            .execute()
        )
        return created

    except Exception:
        return None


def get_all_tasks(service, max_results=100):
    """
    Retrieve tasks from the default task list.
    Returns a list of task dicts with {title, notes, status, updated}.
    """
    try:
        result = (
            service.tasks()
            .list(
                tasklist="@default",
                maxResults=max_results,
                showCompleted=True,
                showHidden=False,
            )
            .execute()
        )

        tasks = []
        for item in result.get("items", []):
            tasks.append({
                "title": item.get("title", ""),
                "notes": item.get("notes", ""),
                "status": item.get("status", "needsAction"),
                "updated": item.get("updated", ""),
            })
        return tasks

    except Exception:
        return []
