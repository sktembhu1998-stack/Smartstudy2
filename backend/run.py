from app import create_app
from app.seed import seed_database

app = create_app()


@app.cli.command("seed")
def seed_cmd():
    seed_database()
    print("Database seeded successfully.")


if __name__ == "__main__":
    with app.app_context():
        seed_database()
    app.run(host="0.0.0.0", port=5000, debug=True)
