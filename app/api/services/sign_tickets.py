from itertools import count

_counter = count(1001)


def create_ticket(dept, emergency=False):
    return {
        "id": f"NP-{next(_counter)}",
        "dept": dept,
        "priority": "قصوى" if emergency else "عادية",
    }