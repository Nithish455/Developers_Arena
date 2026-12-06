from pathlib import Path
from src.menu import FinanceApp


def main():
    project_folder = Path(__file__).resolve().parent
    app = FinanceApp(project_folder)
    app.run()


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print('\nExiting safely.')
