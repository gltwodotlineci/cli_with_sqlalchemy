import typer

def validate_role(value:str) -> str:
    if value not in ['admin', 'trader', 'manager', 'client']:
        msg0 = "Invalid role. "
        msg1 = "Please choose from 'admin', 'trader', 'manager', 'client'."
        msg = f"{msg0}{msg1}"
        raise typer.BadParameter(msg)
    return value