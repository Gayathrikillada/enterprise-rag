def is_question_in_scope(question):
    """
    Basic rule-based check to determine
    whether a question is related to the company.
    """

    company_keywords = [
        "company",
        "novatech",
        "employee",
        "employees",
        "hr",
        "leave",
        "salary",
        "payroll",
        "finance",
        "financial",
        "expense",
        "expenses",
        "marketing",
        "manager",
        "policy",
        "policies",
        "department",
        "report",
        "reports",
        "employee",
        "benefits",
        "portal"
    ]

    question = question.lower()

    for keyword in company_keywords:

        if keyword in question:
            return True

    return False