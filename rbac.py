ROLE_ACCESS = {
    "hr": [
        "hr",
        "general"
    ],

    "finance": [
        "finance",
        "general"
    ],

    "marketing": [
        "marketing",
        "general"
    ],

    "employee": [
        "general"
    ],

    "c_level": [
        "hr",
        "finance",
        "marketing",
        "general"
    ]
}


def can_access(role, department):

    allowed_departments = ROLE_ACCESS.get(role, [])

    return department in allowed_departments