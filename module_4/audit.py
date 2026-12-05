def audit(variables, titre):
    with open("audit_report.txt", "a", encoding="utf-8") as f:
        f.write(f"---- {titre} ----\n")
        for key, value in variables.items():
            if not key.startswith("__"):
                f.write(f"{key:20} {type(value).__name__}\n")
    return
