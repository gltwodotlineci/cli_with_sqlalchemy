from controller import login_usr
import typer

app = typer.Typer()


@app.command()
def login(email:str, mdp:str):
    user = login_usr(email=email, password=mdp)
    if user is None:
        print("Incorrect Password or email. Please try again!")
    else:
        print(f"Hello {user.name}")
        


@app.command()
def goodbye(name:str):
    print(f"Goodbye {name}")

if __name__ == "__main__":
    app()
