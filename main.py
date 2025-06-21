import typer

app = typer.Typer()


@app.command()
def hello(name: str, name2:str):
    print(f"Hello {name} from {name2}")


@app.command()
def goodbye(name:str):
    print(f"Goodbye {name}")

if __name__ == "__main__":
    app()
