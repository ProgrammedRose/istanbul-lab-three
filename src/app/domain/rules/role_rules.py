def check_admin_role(role: str):
    if role != "admin":
        raise PermissionError("Only administrators can perform this action")

def check_user_or_admin_role(role: str):
    if role not in ["user", "admin"]:
        raise PermissionError("Only authorized users can perform this action")